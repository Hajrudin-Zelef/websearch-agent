// ─── Corpus : santé / qualité ───

async function corpusRunVerify() {
    const button = document.getElementById('btn-corpus-verify');
    if (button) button.disabled = true;
    corpusToast('Vérification en cours…');
    try {
        const report = await corpusApi('/admin/api/corpus/verify');
        window.CorpusState.health = report;
        corpusRenderHealth(report);
    } catch (error) {
        corpusToast('Vérification impossible : ' + error.message, 'error');
    } finally {
        if (button) button.disabled = false;
    }
}

async function corpusRunFix() {
    const button = document.getElementById('btn-corpus-fix');
    if (button) button.disabled = true;
    try {
        const report = await corpusApi('/admin/api/corpus/verify?fix=true', { method: 'POST', body: '{}' });
        window.CorpusState.health = report;
        corpusRenderHealth(report);
        corpusToast(`${report.fixed || 0} correction(s) appliquée(s).`, 'success');
        await corpusLoadOverview();
    } catch (error) {
        corpusToast('Correction impossible : ' + error.message, 'error');
    } finally {
        if (button) button.disabled = false;
    }
}

function corpusHealthFilter(kind) {
    window.CorpusState.healthFilter = kind;
    if (window.CorpusState.health) corpusRenderHealth(window.CorpusState.health);
}

function corpusRenderHealth(report) {
    const filter = window.CorpusState.healthFilter;
    const badges = document.getElementById('ch-badges');
    const issuesNode = document.getElementById('ch-issues');
    if (!badges || !issuesNode) return;
    const counts = report.counts || {};

    badges.innerHTML = [
        report.ok ? corpusBadge('sain', 'badge-success') : corpusBadge('erreurs', 'badge-danger'),
        corpusBadge((counts.error || 0) + ' erreurs', counts.error ? 'badge-danger' : 'badge-neutral'),
        corpusBadge((counts.warn || 0) + ' alertes', counts.warn ? 'badge-warning' : 'badge-neutral'),
        corpusBadge((counts.info || 0) + ' infos'),
        corpusBadge(formatNumber(report.checked || 0) + ' chunks vérifiés'),
    ].join('');

    const issues = (report.issues || []).filter((issue) => filter === 'all' || issue.severity === filter);
    if (!issues.length) {
        issuesNode.innerHTML = corpusEmpty(filter === 'all'
            ? 'Aucune anomalie détectée.'
            : 'Aucune anomalie pour ce filtre.');
        corpusInitIcons();
        return;
    }

    const ordered = issues.slice().sort((a, b) => {
        const rank = { error: 0, warn: 1, info: 2 };
        return (rank[a.severity] ?? 3) - (rank[b.severity] ?? 3);
    });
    issuesNode.innerHTML = ordered.slice(0, 400).map((issue) => `
        <div class="corpus-issue sev-${corpusAttr(issue.severity)}">
            <div style="min-width:0;flex:1">
                <div class="path">${escapeHtml(issue.path || '—')}</div>
                <div class="detail">${escapeHtml(issue.kind)}${issue.detail ? ' · ' + escapeHtml(issue.detail) : ''}</div>
            </div>
            ${corpusSeverityBadge(issue.severity)}
            ${issue.fixable ? corpusBadge('réparable', 'badge-neutral') : ''}
        </div>`).join('') + (ordered.length > 400
        ? `<div class="corpus-hint" style="margin-top:var(--sp-3)">Affichage limité à 400 anomalies sur ${formatNumber(ordered.length)}.</div>`
        : '');
    corpusInitIcons();
}

// ─── Doublons (lecture seule) ───

async function corpusRunDuplicates() {
    const button = document.getElementById('btn-corpus-duplicates');
    const node = document.getElementById('ch-duplicates');
    if (!node) return;
    if (button) button.disabled = true;
    node.innerHTML = corpusEmpty('Analyse en cours… (quelques secondes)');
    try {
        const report = await corpusApi('/admin/api/corpus/duplicates');
        corpusRenderDuplicates(report);
    } catch (error) {
        node.innerHTML = corpusEmpty('Erreur : ' + error.message);
    } finally {
        if (button) button.disabled = false;
        corpusInitIcons();
    }
}

function corpusRenderDuplicates(report) {
    const node = document.getElementById('ch-duplicates');
    if (!node) return;
    if (!report.ok) {
        node.innerHTML = corpusEmpty('Analyse impossible : ' + (report.error || 'inconnue'));
        return;
    }
    const exact = report.exact || { groups: 0, duplicate_chunks: 0, savings_bytes: 0, items: [] };
    const near = report.near || { groups: 0, duplicate_chunks: 0, savings_bytes: 0, items: [] };
    const badges = [
        corpusBadge(`${formatNumber(report.chunks)} fiches analysées`),
        corpusBadge(`${formatNumber(exact.groups)} groupes exacts`, exact.groups ? 'badge-warning' : 'badge-success'),
        corpusBadge(`${formatNumber(near.groups)} groupes proches`, near.groups ? 'badge-warning' : 'badge-success'),
        corpusBadge(`${formatBytes((exact.savings_bytes || 0) + (near.savings_bytes || 0))} récupérables`),
    ].join('');
    const section = (title, data, kind) => {
        if (!data.items || !data.items.length) {
            return `<div class="corpus-label" style="margin-top:var(--sp-3)">${title}</div>
                <div class="corpus-hint">Aucun groupe détecté.</div>`;
        }
        return `<div class="corpus-label" style="margin-top:var(--sp-3)">${title} — ${formatNumber(data.duplicate_chunks)} fiche(s) en trop</div>` +
            data.items.slice(0, 30).map((item) => `
                <div class="corpus-issue" style="border-left-color:var(--border)">
                    <div style="min-width:0;flex:1">
                        <div style="display:flex;gap:var(--sp-2);flex-wrap:wrap;align-items:center">
                            ${corpusBadge(item.size + ' exemplaires', kind === 'exact' ? 'badge-warning' : 'badge-neutral')}
                            ${(item.collections || []).slice(0, 4).map((name) => corpusBadge(name)).join('')}
                        </div>
                        <div class="detail mono" style="margin-top:4px">${(item.paths || []).slice(0, 3).map(escapeHtml).join('<br>')}${item.paths && item.paths.length > 3 ? '<br>…' : ''}</div>
                    </div>
                    <button class="btn btn-ghost btn-sm" title="Ouvrir le premier exemplaire"
                        data-path="${corpusAttr((item.paths || [''])[0])}" onclick="corpusOpenFromSearch(this.dataset.path)">
                        <i data-lucide="arrow-right"></i>
                    </button>
                </div>`).join('');
    };
    const applyButton = exact.remove_count
        ? `<button class="btn btn-danger btn-sm" data-token="${corpusAttr(exact.token || '')}" onclick="corpusApplyDedup(this.dataset.token)">
                <i data-lucide="trash-2"></i> Supprimer ${formatNumber(exact.remove_count)} doublons exacts
            </button>`
        : '';
    node.innerHTML = `
        <div style="display:flex;gap:var(--sp-2);flex-wrap:wrap;margin-bottom:var(--sp-2);align-items:center">${badges}${applyButton}</div>
        <div class="corpus-hint">Seuil de proximité : Hamming ≤ ${report.near_threshold} sur 32 bits. Les quasi-doublons restent en revue manuelle ; seuls les exacts sont supprimables (tombstones réversibles).</div>
        ${section('Doublons exacts', exact, 'exact')}
        ${section('Quasi-doublons', near, 'near')}`;
    corpusInitIcons();
}


async function corpusApplyDedup(token) {
    if (!token) return;
    if (!confirm('Supprimer les doublons exacts ?\nUn exemplaire par groupe est conservé ; chaque suppression est un tombstone réversible.')) {
        return;
    }
    try {
        const result = await corpusApi('/admin/api/corpus/dedup/apply', {
            method: 'POST',
            body: JSON.stringify({ token }),
        });
        corpusToast(`${result.removed} doublon(s) supprimé(s).`, result.failed && result.failed.length ? 'error' : 'success');
        await corpusLoadOverview();
        await corpusRunDuplicates();
        if (window.CorpusState.tab === 'explorer') corpusExplorerLoad(window.CorpusState.explorer.page);
    } catch (error) {
        corpusToast('Suppression impossible : ' + error.message, 'error');
    }
}
