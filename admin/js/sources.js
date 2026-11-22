async function loadSources() {
    try {
        const data = await api('/admin/sources');
        const count = $('#sources-count');
        if (count) count.textContent = data.length + ' sources disponibles';
        const ORDER = [['payant','Payant'],['gratuit','Gratuit'],['data','Data'],['autre','Autre']];
        const byGroup = {};
        data.forEach(function (s) { (byGroup[s.group] = byGroup[s.group] || []).push(s); });
        function renderSourceRow(s) {
            return `
            <div class="toggle-row">
                <div class="toggle-info">
                    <div class="toggle-name">
                        ${escapeHtml(s.name)}
                        ${s.requires_key
                            ? '<span class="badge badge-warning">Cle requise</span>'
                            : '<span class="badge badge-success">Gratuit</span>'}
                    </div>
                    <div class="toggle-desc">${escapeHtml(s.description)}</div>
                </div>
                <select class="input" title="Groupe de la source" onchange="setSourceGroup('${s.name}', this.value)">
                    <option value="payant"${s.group === 'payant' ? ' selected' : ''}>Payant</option>
                    <option value="gratuit"${s.group === 'gratuit' ? ' selected' : ''}>Gratuit</option>
                    <option value="data"${s.group === 'data' ? ' selected' : ''}>Data</option>
                    <option value="autre"${s.group === 'autre' ? ' selected' : ''}>Autre</option>
                </select>
                <div class="toggle ${s.enabled ? 'on' : ''}" onclick="toggleSource('${s.name}', this)" role="switch" aria-checked="${s.enabled}" tabindex="0"></div>
            </div>
        `;
        }
        $('#sources-list').innerHTML = ORDER.map(function (pair) {
            const list = byGroup[pair[0]] || [];
            if (!list.length) return '';
            return '<div class="source-group"><div class="source-group-title">' + pair[1] +
                ' <span class="badge badge-neutral">' + list.length + '</span></div>' +
                list.map(renderSourceRow).join('') + '</div>';
        }).join('');
        initIcons();
        loadSourceHealth();
    } catch (e) { console.error('[sources.js]', e); }
}

async function setSourceGroup(name, group) {
    try {
        const body = {};
        body[name.endsWith('_search') ? name : name + '_search'] = group;
        await api('/admin/settings', { method: 'POST', body: JSON.stringify({ source_groups: body }) });
        toast(name + ' \u2192 ' + group, 'success');
    } catch (e) {
        toast('Erreur groupe source', 'error');
    }
}

async function toggleSource(name, el) {
    const isOn = el.classList.contains('on');
    try {
        await api('/admin/sources/' + name, {
            method: 'POST',
            body: JSON.stringify({ enabled: !isOn })
        });
        el.classList.toggle('on');
        el.setAttribute('aria-checked', !isOn);
        toast(`${name} ${isOn ? 'desactive' : 'active'}`, 'success');
    } catch (e) {
        toast('Erreur de mise a jour', 'error');
    }
}

async function loadModels() {
    try {
        const data = await api('/admin/models');
        const select = $('#models-current');
        if (!select) return;
        const catalog = data.catalog || [];
        select.innerHTML = catalog.map(m => {
            const price = typeof m.output_price === 'number'
                ? ` — ${m.output_price.toFixed(2)} $/M sortie`
                : '';
            const reasoning = m.reasoning ? ' · raisonneur' : '';
            return `<option value="${escapeHtml(m.id)}">${escapeHtml(m.name)}${price}${reasoning}</option>`;
        }).join('');
        if (data.current && !catalog.some(m => m.id === data.current)) {
            select.insertAdjacentHTML(
                'afterbegin',
                `<option value="${escapeHtml(data.current)}">${escapeHtml(data.current)} (hors catalogue)</option>`
            );
        }
        if (data.current) select.value = data.current;
        const hint = $('#models-current-hint');
        if (hint) {
            hint.textContent = catalog.length
                ? `${catalog.length} modeles disponibles dans le catalogue.`
                : 'Catalogue indisponible : le modele actuel est conserve.';
        }
        const last = data.last_served;
        if ($('#models-last-served')) {
            $('#models-last-served').textContent = last && last.model
                ? `Dernier modele servi : ${last.model}${last.ts ? ' — ' + timeAgo(Date.parse(last.ts)) : ''}`
                : 'Aucun appel modele enregistre pour le moment.';
        }
        const s = data.settings || {};
        if ($('#set-max-tokens-tool')) $('#set-max-tokens-tool').value = s.max_tokens_tool_selection ?? 300;
        if ($('#set-max-tokens-synthesis')) $('#set-max-tokens-synthesis').value = s.max_tokens_synthesis ?? 500;
        if ($('#set-reasoning-headroom')) $('#set-reasoning-headroom').value = s.reasoning_headroom ?? 1200;
        if ($('#set-tool-timeout')) $('#set-tool-timeout').value = s.tool_timeout ?? 5;
        if ($('#set-synthesis-timeout')) $('#set-synthesis-timeout').value = s.synthesis_timeout ?? 6;
    } catch (e) { console.error('[sources.js]', e); }
}

async function saveModelConfig() {
    try {
        await api('/admin/models', {
            method: 'POST',
            body: JSON.stringify({
                model: $('#models-current')?.value || undefined,
                settings: {
                    max_tokens_tool_selection: Number($('#set-max-tokens-tool')?.value || 0) || undefined,
                    max_tokens_synthesis: Number($('#set-max-tokens-synthesis')?.value || 0) || undefined,
                    reasoning_headroom: Number($('#set-reasoning-headroom')?.value ?? 0),
                    tool_timeout: Number($('#set-tool-timeout')?.value || 0) || undefined,
                    synthesis_timeout: Number($('#set-synthesis-timeout')?.value || 0) || undefined,
                },
            }),
        });
        toast('Configuration des modeles sauvegardee', 'success');
        loadModels();
    } catch (e) { toast(e.message || 'Erreur', 'error'); }
}


const SOURCE_STATE_BADGE = {
    ok: 'badge-success',
    degraded: 'badge-warning',
    down: 'badge-danger',
    unknown: 'badge-neutral',
};

async function loadSourceHealth() {
    const node = $('#sources-health');
    if (!node) return;
    try {
        const data = await api('/admin/api/sources/health');
        const rows = data.sources.map(s => {
            const quota = s.quota === null || s.quota === undefined
                ? ''
                : ` · quota ${s.quota_remaining}/${s.quota}`;
            const detail = s.last_error
                ? escapeHtml(s.last_error)
                : `${s.cost}${quota}`;
            return `
                <div class="toggle-row">
                    <div class="toggle-info">
                        <div class="toggle-name">
                            ${escapeHtml(s.tool)}
                            <span class="badge ${SOURCE_STATE_BADGE[s.state] || 'badge-neutral'}">${escapeHtml(s.state)}</span>
                            <span class="badge ${s.cost === 'paid' ? 'badge-warning' : 'badge-success'}">${escapeHtml(s.cost)}</span>
                        </div>
                        <div class="toggle-desc">${detail}</div>
                    </div>
                    <div class="toggle-desc">${s.latency}</div>
                </div>`;
        }).join('');
        node.innerHTML = rows || '<div class="corpus-empty">Aucune donnee.</div>';
        initIcons();
    } catch (e) {
        console.error('[sources.js] sante', e);
        node.innerHTML = '<div class="corpus-empty">Sante indisponible.</div>';
    }
}
