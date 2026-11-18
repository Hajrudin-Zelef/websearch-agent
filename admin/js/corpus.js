// ─── Corpus : orchestrateur (navigation, réindexation, raccourcis) ───

let _corpusListenersBound = false;

async function loadCorpus() {
    if (!_corpusListenersBound) {
        _corpusListenersBound = true;
        const filter = document.getElementById('cx-q');
        if (filter) {
            filter.addEventListener('keydown', (event) => {
                if (event.key === 'Enter') {
                    event.preventDefault();
                    corpusExplorerLoad(1);
                }
            });
            filter.addEventListener('input', corpusDebounce(() => corpusExplorerLoad(1), 450));
        }
        const query = document.getElementById('cs-q');
        if (query) {
            query.addEventListener('keydown', (event) => {
                if (event.key === 'Enter') {
                    event.preventDefault();
                    searchCorpus();
                } else if (event.key === 'Escape') {
                    query.value = '';
                    query.focus();
                }
            });
        }
    }

    corpusSwitchTab(window.CorpusState.tab || 'overview');
    await corpusLoadOverview();
    corpusRenderCalibration();
    corpusRenderSearchHistory();
    corpusInitIcons();
}

async function rebuildCorpus() {
    const button = document.getElementById('btn-corpus-rebuild');
    const status = document.getElementById('corpus-rebuild-status');
    const force = Boolean(document.getElementById('corpus-force')?.checked);
    if (!confirm(force
        ? 'Réindexer en relisant TOUS les chunks ? (environ 30 s sur le corpus complet)'
        : 'Réindexer le corpus (incrémental) ?')) return;
    if (button) button.disabled = true;
    if (status) status.textContent = 'Réindexation en cours…';
    try {
        const result = await corpusApi(`/admin/api/corpus/reindex?force=${force ? 'true' : 'false'}`, { method: 'POST' });
        if (result.ok) {
            if (status) {
                status.textContent =
                    `OK — ${formatNumber(result.chunks)} chunks (+${result.added}, ~${result.updated}, -${result.removed}) en ${result.seconds} s`;
            }
            corpusToast('Index reconstruit.', 'success');
            await corpusLoadOverview();
            if (window.CorpusState.tab === 'explorer') corpusExplorerLoad(window.CorpusState.explorer.page);
            if (window.CorpusState.tab === 'collections') corpusLoadCollections();
        } else if (status) {
            status.textContent = 'Échec : ' + (result.error || 'inconnu');
        }
    } catch (error) {
        if (status) status.textContent = 'Erreur : ' + error.message;
        corpusToast('Réindexation impossible : ' + error.message, 'error');
    } finally {
        if (button) button.disabled = false;
    }
}
