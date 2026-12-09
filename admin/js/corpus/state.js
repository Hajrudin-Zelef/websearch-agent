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

function corpusApi(path, opts = {}) {
    return api(path, opts);
}

function corpusToast(message, kind = '') {
    if (typeof toast === 'function') {
        toast(message, kind || 'info', 4500);
        return;
    }
    console.log('[corpus]', message);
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

function corpusDetailMotion() {
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return 'auto';
    return 'smooth';
}

// Mobile : le lecteur est sous la liste. Sur téléphone on l'ouvre dans un
// <dialog> natif (top layer) ; sur tablette on l'amène simplement à l'écran.
let _corpusModal = { panel: null, parent: null, next: null, pushed: false, fromHistory: false };

function corpusIsPhone() {
    return !!(window.matchMedia && window.matchMedia('(max-width: 700px)').matches);
}

function corpusModalTitle(panel) {
    const heading = panel && panel.querySelector ? panel.querySelector('.corpus-reader-title') : null;
    return heading && heading.textContent ? heading.textContent.trim() : 'Détail';
}

function corpusRevealDetail(panel) {
    if (!panel || !panel.closest) return;
    if (corpusIsPhone()) {
        corpusOpenDetailModal(panel);
        return;
    }
    panel.scrollTop = 0;
    if (window.matchMedia && window.matchMedia('(max-width: 1100px)').matches) {
        panel.scrollIntoView({ block: 'start', behavior: corpusDetailMotion() });
    }
}

function corpusOpenDetailModal(panel) {
    const modal = document.getElementById('corpus-modal');
    const body = document.getElementById('corpus-modal-body');
    const title = document.getElementById('corpus-modal-title');
    if (!modal || !body || !panel) return;
    if (title) title.textContent = corpusModalTitle(panel);
    if (_corpusModal.panel === panel) {
        if (!modal.open && typeof modal.showModal === 'function') modal.showModal();
        panel.scrollTop = 0;
        return;
    }
    if (!_corpusModal.panel) {
        _corpusModal = {
            panel,
            parent: panel.parentNode,
            next: panel.nextSibling,
            pushed: false,
            fromHistory: false,
        };
        body.appendChild(panel);
        document.body.classList.add('corpus-modal-open');
        if (typeof modal.showModal === 'function') modal.showModal();
        else modal.setAttribute('open', '');
        try {
            if (window.history && window.history.pushState) {
                window.history.pushState({ corpusModal: true }, '');
                _corpusModal.pushed = true;
            }
        } catch (error) { /* contexte sans history */ }
    }
    panel.scrollTop = 0;
    const close = modal.querySelector('.corpus-modal-x');
    if (close) close.focus();
    corpusInitIcons();
}

function corpusHasDirtyEditor() {
    const state = window.CorpusState && window.CorpusState.explorer;
    const editor = document.getElementById('cx-editor');
    return !!(state && state.mode === 'edit' && editor && editor.value !== state.content);
}

function corpusCloseDetail(fromHistory) {
    const modal = document.getElementById('corpus-modal');
    if (!modal || !modal.open) return;
    if (corpusHasDirtyEditor() && !window.confirm('Modifications non enregistrées. Fermer quand même ?')) return;
    _corpusModal.fromHistory = !!fromHistory;
    modal.close();
}

function corpusAfterModalClose() {
    const { panel, parent, next, pushed, fromHistory } = _corpusModal;
    if (panel && parent) {
        if (next && next.parentNode === parent) parent.insertBefore(panel, next);
        else parent.appendChild(panel);
    }
    document.body.classList.remove('corpus-modal-open');
    _corpusModal = { panel: null, parent: null, next: null, pushed: false, fromHistory: false };
    const row = document.querySelector('#page-corpus .corpus-split tr.selected');
    if (row) {
        if (!row.hasAttribute('tabindex')) row.setAttribute('tabindex', '-1');
        row.focus();
    }
    if (pushed && !fromHistory && window.history && window.history.back) {
        window.history.back();
    }
}

// Échap : <dialog> gère la fermeture ; on intercepte seulement l'édition sale.
function corpusModalCancel(event) {
    if (corpusHasDirtyEditor() && !window.confirm('Modifications non enregistrées. Fermer quand même ?')) {
        event.preventDefault();
    }
}

function corpusModalBack(event) {
    const modal = document.getElementById('corpus-modal');
    if (!modal || !modal.open) return;
    if (corpusHasDirtyEditor() && !window.confirm('Modifications non enregistrées. Fermer quand même ?')) {
        if (window.history && window.history.pushState) window.history.pushState({ corpusModal: true }, '');
        _corpusModal.pushed = true;
        return;
    }
    _corpusModal.fromHistory = true;
    modal.close();
}

function corpusModalBind() {
    const modal = document.getElementById('corpus-modal');
    if (!modal || modal.dataset.bound) return;
    modal.dataset.bound = '1';
    modal.addEventListener('cancel', corpusModalCancel);
    modal.addEventListener('close', corpusAfterModalClose);
    modal.addEventListener('click', (event) => {
        if (event.target === modal) corpusCloseDetail();
    });
    window.addEventListener('popstate', corpusModalBack);
    window.addEventListener('resize', () => {
        if (_corpusModal.panel && !corpusIsPhone()) corpusCloseDetail(true);
    });
}

corpusModalBind();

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
