/**
 * Apparence partagee (theme clair/sombre, taille, largeur, animations).
 *
 * Le dashboard applique deja ces reglages via settings.js ; le chat integre
 * (chat.html) charge ce fichier pour la meme source de verite.
 */

const APPEARANCE_FONT_SIZES = { small: '14px', medium: '16px', large: '18px' };

function normalizeAppearanceFontSize(value) {
    if (value === 'small' || value === 'medium' || value === 'large') return value;
    if (value === 14 || value === '14px') return 'small';
    if (value === 18 || value === '18px') return 'large';
    return 'medium';
}

function applyAppearancePrefs(appearance) {
    const root = document.documentElement;
    const theme = appearance?.theme || 'dark';
    if (theme === 'light') {
        root.style.setProperty('--bg', '#ffffff');
        root.style.setProperty('--bg-surface', '#f4f4f5');
        root.style.setProperty('--bg-elevated', '#e4e4e7');
        root.style.setProperty('--bg-hover', '#d4d4d8');
        root.style.setProperty('--bg-active', '#a1a1aa');
        root.style.setProperty('--bg-input', '#f4f4f5');
        root.style.setProperty('--bg-sidebar', '#fafafa');
        root.style.setProperty('--chat-bg', '#f4f4f7');
        root.style.setProperty('--border', 'rgba(0,0,0,0.08)');
        root.style.setProperty('--border-hover', 'rgba(0,0,0,0.14)');
        root.style.setProperty('--text', '#18181b');
        root.style.setProperty('--text-secondary', '#52525b');
        root.style.setProperty('--text-muted', '#71717a');
        root.style.setProperty('--text-faint', '#a1a1aa');
        root.dataset.theme = 'light';
    } else {
        for (const name of [
            '--bg', '--bg-surface', '--bg-elevated', '--bg-hover', '--bg-active',
            '--bg-input', '--bg-sidebar', '--chat-bg', '--border', '--border-hover',
            '--text', '--text-secondary', '--text-muted', '--text-faint',
        ]) {
            root.style.removeProperty(name);
        }
        root.dataset.theme = 'dark';
    }
    const size = normalizeAppearanceFontSize(appearance?.font_size);
    root.style.fontSize = APPEARANCE_FONT_SIZES[size];
    root.classList.toggle('wide-messages', appearance?.wide_messages === true);
    root.classList.toggle('no-animations', appearance?.animations === false);
}

async function initAppearancePrefs() {
    try {
        const data = await api('/admin/settings');
        applyAppearancePrefs(data.appearance || {});
    } catch (e) {
        console.debug('[appearance] reglages indisponibles', e);
    }
}

/** Affiche le modele de chat reellement configure dans l'entete du chat. */
async function initModelLabel() {
    const label = document.querySelector('.chat-header-model');
    if (!label) return;
    try {
        const data = await api('/admin/models');
        if (data.current) label.textContent = data.current;
    } catch (e) {
        console.debug('[appearance] modele indisponible', e);
    }
}
