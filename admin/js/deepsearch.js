// ─── Deepsearch : etat, formulaire, resultats, modeles, usage ───
const DS_HISTORY_KEY = 'deepsearch_history_v1';
const DS_TIER_BADGE = { free: 'badge-neutral', eco: 'badge-success', standard: 'badge-warning', high: 'badge-danger' };
let _dsCatalog = [];
let _dsLastResult = null;
let _dsAbort = null;

function dsSwitchTab(name) {
    $$('.ds-tab').forEach(t => t.classList.toggle('active', t.dataset.dsTab === name));
    $$('.ds-panel').forEach(p => p.classList.toggle('active', p.dataset.dsPanel === name));
    if (name === 'models') dsLoadModels();
    if (name === 'usage') dsLoadUsage();
    if (name === 'history') dsRenderHistory();
    if (name === 'help') dsRenderHelp();
}

function dsInit() {
    const q = $('#ds-question');
    if (q && !q.dataset.bound) {
        q.dataset.bound = '1';
        q.addEventListener('keydown', e => {
            if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) dsRun();
        });
    }
    dsLoadModels();
}

async function dsLoadModels(force) {
    try {
        const data = await api('/admin/api/models/catalog' + (force ? '?refresh=true' : ''));
        _dsCatalog = data.models || [];
        const select = $('#ds-model');
        if (select) {
            select.innerHTML = _dsCatalog
                .filter(m => m.available)
                .map(m => `<option value="${m.provider}:${m.id}">${escapeHtml(m.name)} · ${m.tier} · ${m.provider} · ${m.input_price}$/1M</option>`)
                .join('');
        }
        const summary = $('#ds-models-summary');
        if (summary) {
            const t = data.summary.tiers || {};
            summary.innerHTML = `Total ${data.summary.total} · disponibles ${data.summary.available} · free ${t.free} · eco ${t.eco} · standard ${t.standard} · high ${t.high}`;
        }
        const table = $('#ds-models-table');
        if (table) {
            table.innerHTML = `<table class="corpus-table"><thead><tr><th>Modele</th><th>Provider</th><th>Tier</th><th>Contexte</th><th>In/Out ($/1M)</th><th>Outils</th><th>Etat</th></tr></thead><tbody>`
                + _dsCatalog.map(m => `<tr>
                    <td class="mono">${escapeHtml(m.id)}</td>
                    <td>${escapeHtml(m.provider)}</td>
                    <td><span class="badge ${DS_TIER_BADGE[m.tier] || 'badge-neutral'}">${m.tier}</span></td>
                    <td>${m.context ? Math.round(m.context / 1000) + 'k' : '—'}</td>
                    <td>${m.input_price} / ${m.output_price}</td>
                    <td>${m.tools ? 'oui' : 'non'}</td>
                    <td>${m.available ? '<span class="badge badge-success">dispo</span>' : `<span class="badge badge-neutral" title="${escapeHtml(m.reason || '')}">indispo</span>`}</td>
                </tr>`).join('') + '</tbody></table>';
        }
    } catch (e) {
        console.error('[deepsearch] catalogue', e);
        toast('Catalogue indisponible : ' + e.message, 'error');
    }
}

function _dsPayload() {
    const model = ($('#ds-model') || {}).value || '';
    return {
        question: ($('#ds-question').value || '').trim(),
        mode: $('#ds-mode').value,
        use_corpus: $('#ds-use-corpus').checked,
        use_web: $('#ds-use-web').checked,
        include_answer: $('#ds-include-answer').checked,
        max_sources: Number($('#ds-max-sources').value) || 8,
        corpus_limit: Number($('#ds-corpus-limit').value) || 6,
        time_range: $('#ds-time-range').value || null,
        model: model || null,
    };
}

async function dsRun() {
    const payload = _dsPayload();
    const error = $('#ds-error');
    error.textContent = '';
    if (payload.question.length < 3) { error.textContent = 'Question trop courte (3 caracteres minimum).'; return; }
    const button = $('#ds-run');
    button.disabled = true;
    $('#ds-cancel').style.display = '';
    const started = Date.now();
    _dsAbort = new AbortController();
    try {
        const result = await api('/admin/api/deepsearch/run', {
            method: 'POST', body: JSON.stringify(payload), signal: _dsAbort.signal,
        });
        _dsLastResult = result;
        dsRenderResult(result, Date.now() - started);
        dsPushHistory(payload, result);
    } catch (e) {
        if (e.name !== 'AbortError') {
            console.error('[deepsearch] run', e);
            error.textContent = e.message || 'Erreur inconnue';
        }
    } finally {
        button.disabled = false;
        $('#ds-cancel').style.display = 'none';
        _dsAbort = null;
    }
}

function dsCancel() { if (_dsAbort) _dsAbort.abort(); }

function dsRenderResult(result, elapsed) {
    $('#ds-result-card').style.display = '';
    const usage = result.usage || {};
    $('#ds-meta').innerHTML = [
        `modele ${escapeHtml(result.model || '—')}`,
        `couverture ${Math.round((result.coverage || 0) * 100)}%`,
        `${result.sources.length} sources`,
        `cout ${Number(usage.cost_usd || 0).toFixed(6)} $`,
        `${elapsed} ms`,
        result.cached ? 'cache' : 'live',
        result.fallback ? '<span class="badge badge-warning">repli extractif</span>' : '',
    ].filter(Boolean).join(' · ');
    $('#ds-answer').innerHTML = result.answer
        ? marked.parse(escapeHtml(result.answer))
        : '<em>Aucune synthese (sources seules).</em>';
    $('#ds-sources').innerHTML = result.sources.map(s => `
        <div class="ds-source">
            <div style="min-width:34px"><span class="badge badge-neutral">[${s.id}]</span></div>
            <div style="flex:1;min-width:0">
                <div style="color:var(--text);font-weight:500">${escapeHtml(s.title || '')}</div>
                <div class="ds-meta" style="margin:4px 0">
                    <span class="ds-badge">${s.type}</span>
                    ${s.url ? `<a href="${escapeHtml(s.url)}" target="_blank" rel="noopener noreferrer">ouvrir</a>` : escapeHtml(s.path || '')}
                    ${s.corpus ? `<span>${escapeHtml(s.corpus)}</span>` : ''}
                </div>
                <div style="color:var(--text-muted);font-size:var(--text-sm)">${escapeHtml(s.snippet || '')}</div>
            </div>
        </div>`).join('') || '<div class="ds-meta">Aucune source.</div>';
}

function dsCopyAnswer() {
    if (!_dsLastResult || !_dsLastResult.answer) return;
    navigator.clipboard.writeText(_dsLastResult.answer)
        .then(() => toast('Reponse copiee', 'success'))
        .catch(e => { console.error('[deepsearch] copie', e); toast('Copie impossible', 'error'); });
}

function dsExport(kind) {
    if (!_dsLastResult) return;
    const blob = new Blob([kind === 'json' ? JSON.stringify(_dsLastResult, null, 2) : _dsAsMarkdown(_dsLastResult)],
        { type: kind === 'json' ? 'application/json' : 'text/markdown' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'deepsearch.' + (kind === 'json' ? 'json' : 'md');
    a.click();
    URL.revokeObjectURL(a.href);
}

function _dsAsMarkdown(result) {
    const lines = [`# ${result.question}`, '', result.answer || '', '', '## Sources'];
    result.sources.forEach(s => lines.push(`[${s.id}] (${s.type}) ${s.title} — ${s.url || s.path || ''}`));
    return lines.join('\n');
}

function dsHistory() {
    try { return JSON.parse(localStorage.getItem(DS_HISTORY_KEY) || '[]'); } catch (e) { console.error('[deepsearch] historique', e); return []; }
}

function dsPushHistory(payload, result) {
    const items = dsHistory();
    items.unshift({ at: Date.now(), payload, result: { answer: result.answer, sources: result.sources, model: result.model, usage: result.usage, coverage: result.coverage } });
    localStorage.setItem(DS_HISTORY_KEY, JSON.stringify(items.slice(0, 50)));
}

function dsRenderHistory() {
    const node = $('#ds-history');
    const items = dsHistory();
    if (!items.length) { node.innerHTML = '<div class="ds-meta">Aucune recherche pour le moment.</div>'; return; }
    node.innerHTML = items.map((item, i) => `
        <div class="ds-history-item" onclick="dsReplay(${i})">
            <div style="color:var(--text)">${escapeHtml(item.payload.question)}</div>
            <div class="ds-meta">${new Date(item.at).toLocaleString('fr-FR')} · ${escapeHtml(item.result.model || '—')} · ${(item.result.sources || []).length} sources</div>
        </div>`).join('');
}

function dsReplay(index) {
    const item = dsHistory()[index];
    if (!item) return;
    $('#ds-question').value = item.payload.question;
    _dsLastResult = { ...item.result, question: item.payload.question };
    dsSwitchTab('ask');
    dsRenderResult(_dsLastResult, 0);
}

function dsClearHistory() {
    localStorage.removeItem(DS_HISTORY_KEY);
    dsRenderHistory();
    toast('Historique efface', 'success');
}

async function dsLoadUsage() {
    try {
        const data = await api('/admin/api/deepsearch/usage');
        const b = data.budget || {};
        $('#ds-usage-budget').innerHTML = `Mois ${b.month} · depense ${b.spent_usd}$ / ${b.cap_usd}$ · reste ${b.remaining_usd}$ ${b.alert ? '<span class="badge badge-warning">alerte 80%</span>' : ''}`;
        $('#ds-usage-table').innerHTML = '<table class="corpus-table"><thead><tr><th>Date</th><th>Modele</th><th>Sources</th><th>Cout</th><th>Duree</th><th>Cache</th></tr></thead><tbody>'
            + (data.entries || []).slice().reverse().map(e => `<tr>
                <td>${new Date(e.ts * 1000).toLocaleString('fr-FR')}</td>
                <td class="mono">${escapeHtml(e.model || '—')}</td>
                <td>${e.sources}</td>
                <td>${Number(e.cost_usd || 0).toFixed(6)} $</td>
                <td>${e.duration_ms} ms</td>
                <td>${e.cache ? 'oui' : 'non'}</td>
            </tr>`).join('') + '</tbody></table>';
    } catch (e) {
        console.error('[deepsearch] usage', e);
        toast('Usage indisponible : ' + e.message, 'error');
    }
}

function dsRenderHelp() {
    const origin = window.location.origin;
    $('#ds-help-curl').textContent = `curl -X POST ${origin}/deepsearch \\
  -H "Authorization: Bearer VOTRE_CLE" \\
  -H "Content-Type: application/json" \\
  -d '{"question":"Comment configurer un VLAN sur FortiGate ?","mode":"fast","use_corpus":true,"use_web":true}'`;
}

document.addEventListener('DOMContentLoaded', dsInit);
