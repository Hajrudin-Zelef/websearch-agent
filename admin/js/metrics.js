// ─── Métriques : activité API (source de vérité : api_calls) ───
const METRICS_POLL_MS = 15000;
const METRICS_RANGES = { '24h': '24 dernières heures', '7d': '7 derniers jours', '30d': '30 derniers jours' };
let metricsInterval = null;
let metricsActive = false;
let metricsRange = '24h';

function metricsRangeLabel() {
    return METRICS_RANGES[metricsRange] || metricsRange;
}

function setMetricsLive(ok, label) {
    const dot = $('#metrics-live-badge');
    const text = $('#metrics-live-text');
    if (dot) dot.classList.toggle('connected', !!ok);
    if (text) text.textContent = label || (ok ? 'Live' : 'Hors ligne');
}

function metricsSetRange(value) {
    metricsRange = METRICS_RANGES[value] ? value : '24h';
    loadMetricsActivity();
}

function renderMetricsError(error) {
    const notice = $('#metrics-notice');
    if (!notice) return;
    notice.hidden = false;
    const title = notice.querySelector('.metrics-notice-title');
    const desc = $('#metrics-notice-desc');
    if (title) title.textContent = 'Activité indisponible';
    if (desc) {
        desc.textContent = "Impossible de charger l'activité API. "
            + (error && error.message ? error.message : 'Réessayez dans quelques secondes.');
    }
}

function renderMetricsNotice(data) {
    const notice = $('#metrics-notice');
    if (!notice) return;
    const empty = !(data.kpi && data.kpi.requests);
    notice.hidden = !empty;
    if (!empty) return;
    const title = notice.querySelector('.metrics-notice-title');
    const desc = $('#metrics-notice-desc');
    if (title) title.textContent = 'Aucune requête API';
    if (desc) {
        desc.textContent = `Aucune requête sur les ${metricsRangeLabel()}. `
            + 'Les scanners et le trafic externe sont inclus dans ce décompte.';
    }
}

function renderMetricsTop(container, items) {
    if (!container) return;
    if (!items.length) {
        container.innerHTML = '<div class="act-empty">Aucune donnée sur la période</div>';
        return;
    }
    const max = Math.max(...items.map((item) => item.calls || 0), 1);
    container.innerHTML = items.map((item) => {
        const width = Math.max(2, Math.round(((item.calls || 0) / max) * 100));
        return `<div class="act-toprow">
            <div class="act-toprow-bar" style="width:${width}%"></div>
            <span class="act-toprow-n">${escapeHtml(item.name)}</span>
            <span class="act-toprow-m">${item.errors ? `<b class="act-bad">${item.errors} err</b> · ` : ''}${actN(item.tokens || 0)} tok · ${actN(item.calls || 0)} appels</span>
        </div>`;
    }).join('');
}

function renderMetricsActivity(data) {
    const kpi = data.kpi || {};
    const prev = data.prev || {};
    const spark = data.spark || {};
    const top = data.top || {};
    const errors = kpi.err5xx ?? kpi.errors ?? 0;
    const prevErrors = prev.err5xx ?? prev.errors ?? 0;

    const kpis = $('#metrics-activity-kpis');
    if (kpis) {
        kpis.innerHTML = [
            actKpi('Requêtes', actN(kpi.requests), actDelta(kpi.requests, prev.requests), spark.requests, null),
            actKpi('Erreurs 5xx', actN(errors), actDelta(errors, prevErrors, true), spark.err5xx || [], errors > 0 ? 'var(--act-err)' : null),
            actKpi('Tokens', actN(kpi.tokens), actDelta(kpi.tokens, prev.tokens), spark.tokens, null),
            actKpi('Coût', actC(kpi.cost), actDelta(kpi.cost, prev.cost), spark.cost, null),
        ].join('');
    }

    const drawChart = (selector, values, color, label) => {
        const node = $(selector);
        if (!node) return;
        node.innerHTML = actBars(data.buckets || [], data.bucket,
            [{ name: label, values: values || [], color }], actN);
    };
    drawChart('#metrics-chart-requests', spark.requests, '#3b82f6', 'Requêtes');
    drawChart('#metrics-chart-errors', spark.err5xx, '#ef4444', 'Erreurs 5xx');

    renderMetricsTop($('#metrics-top-routes'), top.route || []);
    renderMetricsTop($('#metrics-top-apps'), top.app || []);
    if (typeof initIcons === 'function') initIcons();
}

async function loadMetricsActivity() {
    try {
        const data = await api('/admin/api/activity/overview?range=' + encodeURIComponent(metricsRange));
        setMetricsLive(true, 'Live');
        renderMetricsActivity(data);
        renderMetricsNotice(data);
    } catch (error) {
        setMetricsLive(false, 'Hors ligne');
        renderMetricsError(error);
        console.error('[metrics.js]', error);
    }
}

function startMetricsPolling() {
    if (metricsActive) return;
    metricsActive = true;
    setMetricsLive(false, 'En attente');
    loadMetricsActivity();
    metricsInterval = setInterval(loadMetricsActivity, METRICS_POLL_MS);
}

function stopMetricsPolling() {
    metricsActive = false;
    if (metricsInterval) { clearInterval(metricsInterval); metricsInterval = null; }
    setMetricsLive(false, 'En attente');
}
