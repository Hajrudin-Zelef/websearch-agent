// ─── Corpus : collections ───

async function corpusLoadCollections() {
    const body = document.getElementById('corpus-collections-body');
    if (!body) return;
    try {
        const data = await corpusApi('/admin/api/corpus/collections');
        const collections = data.collections || [];
        window.CorpusState.collections = collections;
        corpusFillSelects(collections);
        if (!collections.length) {
            body.innerHTML = `<tr><td colspan="5">${corpusEmpty('Aucune collection indexée.')}</td></tr>`;
            return;
        }
        body.innerHTML = collections.map((c) => `
            <tr data-collection="${corpusAttr(c.corpus)}" onclick="corpusShowCollection(this.dataset.collection)">
                <td>
                    <strong>${escapeHtml(c.corpus)}</strong>
                    <div class="corpus-hint">${escapeHtml(c.title || '')}</div>
                </td>
                <td class="mono">${formatNumber(c.chunks)}</td>
                <td>${escapeHtml(c.relationship || '—')}${c.delta_of ? ' <span class="corpus-hint">→ ' + escapeHtml(c.delta_of) + '</span>' : ''}</td>
                <td>${corpusBadge(c.layer || 'base', c.layer === 'mixed' ? 'badge-warning' : 'badge-neutral')}</td>
                <td class="corpus-hint">${c.updated_at ? timeAgo(c.updated_at * 1000) : '—'}</td>
            </tr>`).join('');
        corpusInitIcons();
    } catch (error) {
        body.innerHTML = `<tr><td colspan="5">${corpusEmpty('Erreur : ' + error.message)}</td></tr>`;
    }
}

async function corpusOpenCollection(name) {
    if (window.CorpusState.tab !== 'collections') corpusSwitchTab('collections');
    await corpusShowCollection(name);
}

async function corpusShowCollection(name) {
    const panel = document.getElementById('corpus-collection-detail');
    if (!panel) return;
    panel.innerHTML = '<div class="corpus-empty">Chargement…</div>';
    try {
        const c = await corpusApi('/admin/api/corpus/collections/' + encodeURIComponent(name));
        const domains = (c.by_domain || []).slice(0, 8);
        const roles = (c.by_role || []).slice(0, 8);
        panel.innerHTML = `
            <div class="corpus-reader-head">
                <div style="min-width:0">
                    <div class="corpus-reader-title">${escapeHtml(c.corpus)}</div>
                    <div class="corpus-hint">${escapeHtml(c.title || '—')}</div>
                </div>
                ${corpusBadge(c.layer || 'base', c.layer === 'mixed' ? 'badge-warning' : 'badge-neutral')}
            </div>
            ${c.description ? `<p class="corpus-hint" style="margin-bottom:var(--sp-3)">${escapeHtml(c.description)}</p>` : ''}
            <dl class="corpus-kv">
                <dt>Chunks</dt><dd class="mono">${formatNumber(c.chunks)}</dd>
                <dt>Manifeste</dt><dd class="mono">${formatNumber(c.chunk_count)}</dd>
                <dt>Relation</dt><dd>${escapeHtml(c.relationship || '—')}${c.delta_of ? ' → ' + escapeHtml(c.delta_of) : ''}</dd>
                <dt>Version</dt><dd>${escapeHtml(c.version || '—')}</dd>
                <dt>Source</dt><dd class="mono">${escapeHtml(c.source || '—')}</dd>
                <dt>Tags</dt><dd>${escapeHtml(c.tags || '—')}</dd>
            </dl>
            <div class="corpus-label" style="margin-bottom:6px">Répartition par domaine</div>
            ${corpusRenderDistribution(domains, 'domain')}
            <div class="corpus-label" style="margin:var(--sp-3) 0 6px">Répartition par rôle</div>
            ${corpusRenderDistribution(roles, 'role')}
            <div class="corpus-reader-actions" style="margin-top:var(--sp-4)">
                <button class="btn btn-primary btn-sm" onclick="corpusExploreCollection(this.dataset.collection)" data-collection="${corpusAttr(c.corpus)}">
                    <i data-lucide="table-2"></i> Explorer
                </button>
                <button class="btn btn-secondary btn-sm" onclick="corpusCopyText(this.dataset.value)" data-value="${corpusAttr(c.corpus)}">
                    <i data-lucide="copy"></i> Copier le nom
                </button>
            </div>`;
        corpusInitIcons();
    } catch (error) {
        panel.innerHTML = corpusEmpty('Erreur : ' + error.message);
    }
}

function corpusRenderDistribution(items, key) {
    if (!items || !items.length) return '<div class="corpus-hint">—</div>';
    const total = items.reduce((sum, item) => sum + (item.n || 0), 0) || 1;
    return items.map((item) => `
        <div style="margin-bottom:6px">
            <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--text-secondary)">
                <span>${escapeHtml(item[key] || '(vide)')}</span>
                <span class="mono">${formatNumber(item.n)}</span>
            </div>
            <div style="height:5px;background:var(--bg-elevated);border-radius:9999px;overflow:hidden">
                <div style="height:100%;width:${Math.round((item.n / total) * 100)}%;background:var(--primary)"></div>
            </div>
        </div>`).join('');
}

function corpusExploreCollection(name) {
    const select = document.getElementById('cx-collection');
    if (select) select.value = name;
    window.CorpusState.explorer.page = 1;
    corpusSwitchTab('explorer');
}

function corpusCopyText(value) {
    navigator.clipboard?.writeText(value).then(() => corpusToast('Copié.', 'success'));
}
