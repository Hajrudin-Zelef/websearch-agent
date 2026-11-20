// ─── Corpus : vue d'ensemble ───

async function corpusLoadOverview() {
    try {
        const stats = await corpusApi('/admin/api/corpus/stats');
        window.CorpusState.status = stats;
        const layers = stats.layers || {};

        document.getElementById('cv-chunks').textContent = formatNumber(stats.chunks);
        document.getElementById('cv-collections').textContent = formatNumber(stats.collections || stats.corpora);
        document.getElementById('cv-version').textContent = stats.corpusVersion || '—';
        document.getElementById('cv-schema').textContent = stats.schemaVersion ? 'v' + stats.schemaVersion : '—';
        document.getElementById('cv-size').textContent = formatBytes(stats.indexSizeBytes || 0);
        document.getElementById('cv-overlay').textContent = stats.overlayDir ? 'overlay ' + stats.overlayDir : 'overlay —';
        document.getElementById('cv-lastbuild').textContent = stats.lastBuild ? timeAgo(stats.lastBuild * 1000) : '—';
        document.getElementById('cv-buildsec').textContent = stats.buildSeconds != null ? stats.buildSeconds : '—';

        document.getElementById('cv-layer-base').textContent = formatNumber(layers.base || 0);
        document.getElementById('cv-layer-add').textContent = formatNumber(layers.add || 0);
        document.getElementById('cv-layer-override').textContent = formatNumber(layers.override || 0);
        document.getElementById('cv-layer-tomb').textContent = formatNumber(layers.tombstones || 0);

        const data = await corpusApi('/admin/api/corpus/collections');
        window.CorpusState.collections = data.collections || [];
        corpusFillSelects(window.CorpusState.collections);
        corpusRenderOverviewCollections(window.CorpusState.collections);
    } catch (error) {
        corpusToast('Vue d\'ensemble : ' + error.message, 'error');
    }
}

function corpusRenderOverviewCollections(collections) {
    const container = document.getElementById('cv-collections-list');
    if (!container) return;
    if (!collections.length) {
        container.innerHTML = corpusEmpty('Aucune collection indexée.');
        return;
    }
    const total = collections.reduce((sum, c) => sum + (c.chunks || 0), 0) || 1;
    const sorted = [...collections].sort((a, b) => (b.chunks || 0) - (a.chunks || 0)).slice(0, 8);
    const max = sorted[0].chunks || 1;
    const pct = (n) => ((n / total) * 100).toLocaleString('fr-FR', { maximumFractionDigits: 1 }) + ' %';
    container.innerHTML = `
        <table class="corpus-table">
            <thead><tr><th>Collection</th><th>Chunks</th><th>Part du corpus</th><th>Relation</th><th>Couche</th></tr></thead>
            <tbody>
            ${sorted.map((c) => `
                <tr data-collection="${corpusAttr(c.corpus)}" onclick="corpusOpenCollection(this.dataset.collection)">
                    <td><strong>${escapeHtml(c.corpus)}</strong><div class="corpus-hint">${escapeHtml(c.title || '')}</div></td>
                    <td class="mono">${formatNumber(c.chunks)}</td>
                    <td>
                        <div class="cv-share">
                            <div class="cv-share-bar"><div class="cv-share-fill" style="width:${Math.max(2, Math.round(((c.chunks || 0) / max) * 100))}%"></div></div>
                            <span class="cv-share-pct">${pct(c.chunks || 0)}</span>
                        </div>
                    </td>
                    <td>${escapeHtml(c.relationship || '—')}</td>
                    <td>${corpusBadge(c.layer || 'base', c.layer === 'mixed' ? 'badge-warning' : 'badge-neutral')}</td>
                </tr>`).join('')}
            </tbody>
        </table>
        <div class="corpus-hint" style="margin-top:var(--sp-3)">Top ${sorted.length} sur ${collections.length} collections · ${formatNumber(total)} chunks au total</div>`;
}
