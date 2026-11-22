/* Dashboard — données api_calls via /admin/api/activity/overview */
const DASH = { range: '24h', timer: null };

function dashDonut(pct, color, label, sub) {
    const C = 2 * Math.PI * 38, p = Math.max(0, Math.min(100, Number(pct) || 0));
    return `<div class="dash-donut"><div class="dash-donut-ring">
        <svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="38" fill="none" stroke="var(--act-bd)" stroke-width="9"/>
        <circle cx="50" cy="50" r="38" fill="none" stroke="${color}" stroke-width="9" stroke-linecap="round"
            stroke-dasharray="${(C * p / 100).toFixed(1)} ${C.toFixed(1)}" transform="rotate(-90 50 50)"/></svg>
        <div class="dash-donut-c">${label}</div></div><div class="dash-donut-s">${sub}</div></div>`;
}

function dashSetRange(r) { DASH.range = r; loadDashboard(); }

async function loadDashboard() {
    const root = $('#dash-root');
    if (!root) return;
    const [h, t, o] = await Promise.allSettled([
        api('/health'), api('/threads'),
        api('/admin/api/activity/overview?range=' + DASH.range),
    ]);
    const health = h.status === 'fulfilled' ? h.value : null;
    const threads = t.status === 'fulfilled' && Array.isArray(t.value) ? t.value : [];
    const d = o.status === 'fulfilled' ? o.value : null;
    const isOnline = !!health && health.status === 'ok';

    const dot = $('#server-dot');
    if (dot) {
        dot.style.background = isOnline ? 'var(--success)' : 'var(--danger)';
        dot.style.boxShadow = `0 0 8px ${isOnline ? 'var(--success)' : 'var(--danger)'}`;
    }
    const stt = $('#server-status-text');
    if (stt) stt.textContent = !health ? 'Hors ligne' : (isOnline ? 'En ligne' : 'Erreur');

    const head = `<div class="dash-head">
        <select class="act-select" onchange="dashSetRange(this.value)">
            ${[['24h', '24 heures'], ['7d', '7 jours'], ['30d', '30 jours']].map(([v, l]) =>
                `<option value="${v}" ${DASH.range === v ? 'selected' : ''}>${l}</option>`).join('')}
        </select>
        <button class="act-select" onclick="loadDashboard()">Actualiser</button>
    </div>`;

    let body = '';
    let okRate = isOnline ? 100 : 0, cacheRate = 0;

    if (d) {
        const k = d.kpi, p = d.prev || {}, s = d.spark || {}, top = d.top || {};
        okRate = k.requests ? 100 - k.error_rate : (isOnline ? 100 : 0);
        cacheRate = k.cache_rate || 0;
        const kpis = [
            actKpi('Requêtes', actN(k.requests), actDelta(k.requests, p.requests), s.requests, '#3b82f6'),
            actKpi('Tokens', actN(k.tokens), actDelta(k.tokens, p.tokens), s.tokens, '#a855f7'),
            actKpi("Taux d'erreur", k.error_rate + '%', `<span class="act-delta">${k.errors} erreur(s)</span>`, s.errors, '#ef4444'),
            actKpi('Coût', actC(k.cost), actDelta(k.cost, p.cost), s.cost, '#f59e0b'),
            actKpi('Latence p50', actMs(k.p50), `<span class="act-delta">p95 ${actMs(k.p95)}</span>`, s.latency, '#14b8a6'),
            actKpi('Cache hit', k.cache_rate + '%', actDelta(k.cache_rate, p.cache_rate), [], '#64748b'),
        ].join('');

        const st = [
            { name: 'Succès', values: (d.by_status || {}).ok || [], color: '#22c55e' },
            { name: 'Erreurs', values: (d.by_status || {}).error || [], color: '#ef4444' },
        ];
        const ms = Object.entries(d.by_model || {}).map(([name, values], i) => ({
            name, values, color: (name === 'Autres' || name === 'Sans LLM') ? ACT_GRAY : ACT_COLORS[i % ACT_COLORS.length],
        }));
        const modelSeries = ms.length ? ms : st;
        const okCol = okRate >= 99 ? '#22c55e' : okRate >= 95 ? '#f59e0b' : '#ef4444';

        const errs = (d.errors || []).length ? d.errors.map(e => `
            <div class="act-toprow link" onclick="actOpen(${e.id})">
                <span class="act-toprow-n">${actPill(e.status)} ${actEsc(e.route)}</span>
                <span class="act-toprow-m">${actEsc(e.error || '')} · ${actEsc(e.app)} · ${actDate(e.ts)}</span>
            </div>`).join('') : '<div class="act-empty">Aucune erreur sur la période</div>';

        body = `
        <div class="act-kpis">${kpis}</div>
        <div class="dash-split">
            <div class="act-card"><div class="act-card-h">${ms.length ? 'Requêtes par modèle' : 'Requêtes'}</div>${actBars(d.buckets, d.bucket, modelSeries, actN)}</div>
            <div class="act-card"><div class="act-card-h">Qualité de service</div>
                <div class="dash-donuts">
                    ${dashDonut(okRate, okCol, okRate.toFixed(1) + '%', 'Taux de succès')}
                    ${dashDonut(cacheRate, '#3b82f6', cacheRate + '%', 'Cache hit')}
                </div>
            </div>
        </div>
        <div class="act-grid2">
            <div class="act-card"><div class="act-card-h">Tokens</div>${actBars(d.buckets, d.bucket, [{ name: 'Tokens', values: s.tokens || [], color: '#a855f7' }], actN)}</div>
            <div class="act-card"><div class="act-card-h">Coût</div>${actBars(d.buckets, d.bucket, [{ name: 'Coût', values: s.cost || [], color: '#f59e0b' }], actC)}</div>
        </div>
        <div class="act-grid2">
            ${actTopCard('Top applications', top.app || [], 'app')}
            ${actTopCard('Top modèles', top.model || [], 'model')}
        </div>`;
        var errsHtml = errs;
    } else {
        body = '<div class="act-card"><div class="act-empty">Données d\'activité indisponibles</div></div>';
        var errsHtml = '<div class="act-empty">Indisponible</div>';
    }

    const CIRC2 = 113;
    const mOffset = pct => CIRC2 - (CIRC2 * Math.min(100, pct) / 100);
    const mDonut = (pct, cls, icon, delay) => `
        <div class="mini-donut-wrap" style="--mdonut-delay:${delay}s">
            <svg width="44" height="44" viewBox="0 0 44 44">
                <circle class="mini-donut-track" cx="22" cy="22" r="18"/>
                <circle class="mini-donut-fill ${cls}" cx="22" cy="22" r="18" style="--mdonut-offset:${mOffset(pct)}"/>
            </svg>
            <div class="mini-donut-icon"><i data-lucide="${icon}" style="color:var(--${cls})"></i></div>
        </div>`;
    const item = (pct, cls, icon, label, value, delay) => `
        <div class="health-item premium">${mDonut(pct, cls, icon, delay)}
            <div class="health-info"><div class="health-label">${label}</div><div class="health-value">${value}</div></div>
        </div>`;
    const sys = `
        <div class="section-header"><div>
            <div class="section-title">Etat du systeme</div>
            <div class="section-subtitle">Sante et metriques en temps reel</div>
        </div></div>
        <div class="card-static mb-6"><div class="health-grid">
            ${item(isOnline ? 100 : 0, isOnline ? 'success' : 'danger', 'check-circle-2', 'Statut', isOnline ? 'En ligne' : 'Hors ligne', 0)}
            ${item(okRate, 'primary', 'shield-check', 'Disponibilité', okRate.toFixed(1) + '%', 0.08)}
            ${item(cacheRate, 'secondary', 'database', 'Cache hit', cacheRate + '%', 0.16)}
            ${item(Math.min(100, threads.length * 10), 'secondary', 'message-circle', 'Conversations', threads.length, 0.24)}
            ${item(100, 'primary', 'network', 'Port', '4500', 0.32)}
            ${item(100, 'warning', 'gauge', 'Rate Limit', '30/min par IP', 0.4)}
        </div></div>`;

    const recent = threads.length ? threads.slice(0, 6).map(x => `
        <div class="activity-item">
            <div class="activity-icon primary"><i data-lucide="message-circle"></i></div>
            <div class="activity-content">
                <div class="activity-title">${escapeHtml(x.title)}</div>
                <div class="activity-time">${timeAgo(x.updated_at)}</div>
            </div>
        </div>`).join('') : '<div class="act-empty">Aucune conversation récente</div>';

    root.innerHTML = head + body + sys + `
        <div class="act-grid2">
            <div class="act-card"><div class="act-card-h">Dernières erreurs</div>${errsHtml}</div>
            <div class="act-card"><div class="act-card-h">Dernières activités</div>${recent}</div>
        </div>`;
    initIcons();

    if (!DASH.timer) DASH.timer = setInterval(() => {
        const pg = $('#page-dashboard');
        if (pg && pg.classList.contains('active') && !document.hidden) loadDashboard();
    }, 30000);
}
