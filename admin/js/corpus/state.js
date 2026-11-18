// ─── Corpus : état partagé et utilitaires ───

window.CorpusState = {
    status: null,
    collections: [],
    tab: 'overview',
    explorer: { page: 1, size: 50, total: 0, selected: null, sha: null, mode: 'view' },
    healthFilter: 'all',
    health: null,
    calibration: { filter: 'all', results: null },
};

let _corpusToastTimer = null;

function corpusApi(path, opts = {}) {
    return api(path, opts);
}

function corpusToast(message, kind = '') {
    const node = document.getElementById('corpus-toast');
    if (!node) {
        console.log('[corpus]', message);
        return;
    }
    node.textContent = message;
    node.className = 'corpus-toast ' + (kind || '');
    clearTimeout(_corpusToastTimer);
    _corpusToastTimer = setTimeout(() => node.classList.add('hidden'), 4500);
}

function formatNumber(value) {
    return new Intl.NumberFormat('fr-FR').format(value || 0);
}

function formatBytes(bytes) {
    if (!bytes) return '0 o';
    const units = ['o', 'Ko', 'Mo', 'Go'];
    const index = Math.min(units.length - 1, Math.floor(Math.log(bytes) / Math.log(1024)));
    const value = bytes / 1024 ** index;
    return `${value.toFixed(index === 0 ? 0 : 1)} ${units[index]}`;
}

function corpusDecode(value) {
    try {
        return decodeURIComponent(value);
    } catch {
        return value;
    }
}

function corpusPathUrl(path) {
    return path.split('/').map(encodeURIComponent).join('/');
}

function corpusAttr(value) {
    return escapeHtml(String(value == null ? '' : value)).replace(/"/g, '&quot;');
}

function corpusBadge(text, kind) {
    return `<span class="badge ${kind || 'badge-neutral'}">${escapeHtml(String(text))}</span>`;
}

function corpusInitIcons() {
    if (typeof initIcons === 'function') initIcons();
}

function corpusDebounce(fn, delay) {
    let timer = null;
    return (...args) => {
        clearTimeout(timer);
        timer = setTimeout(() => fn(...args), delay);
    };
}

function corpusEmpty(message) {
    return `<div class="corpus-empty">${escapeHtml(message)}</div>`;
}

function corpusSeverityBadge(severity) {
    const map = { error: 'badge-danger', warn: 'badge-warning', info: 'badge-neutral' };
    return corpusBadge(severity, map[severity] || 'badge-neutral');
}

function corpusSplitBody(content) {
    const text = content || '';
    const match = text.match(/^---\s*\n[\s\S]*?\n---\s*\n/);
    return match ? text.slice(match[0].length) : text;
}

function corpusRenderMarkdown(markdown) {
    if (typeof marked === 'undefined') return `<pre>${escapeHtml(markdown || '')}</pre>`;
    return marked.parse(escapeHtml(markdown || ''));
}

function corpusFillSelects(collections) {
    const options = '<option value="">Toutes</option>' + collections
        .map((c) => `<option value="${corpusAttr(c.corpus)}">${escapeHtml(c.corpus)} (${formatNumber(c.chunks)})</option>`)
        .join('');
    for (const id of ['cx-collection', 'cs-collection']) {
        const select = document.getElementById(id);
        if (!select) continue;
        const current = select.value;
        select.innerHTML = options;
        select.value = current;
    }
}

function corpusSwitchTab(name) {
    window.CorpusState.tab = name;
    document.querySelectorAll('#page-corpus .corpus-tab').forEach((button) => {
        button.classList.toggle('active', button.dataset.corpusTab === name);
    });
    document.querySelectorAll('#page-corpus .corpus-panel').forEach((panel) => {
        panel.classList.toggle('active', panel.id === 'corpus-panel-' + name);
    });
    if (name === 'collections') corpusLoadCollections();
    if (name === 'explorer') corpusExplorerLoad(window.CorpusState.explorer.page || 1);
    if (name === 'health' && window.CorpusState.health) corpusRenderHealth(window.CorpusState.health);
    corpusInitIcons();
}
