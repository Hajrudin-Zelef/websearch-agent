# Securite

## Authentification admin

- Session opaque en cookie `HttpOnly`, `SameSite=strict`, 24 h.
- Mot de passe Argon2id (`ADMIN_PASSWORD_HASH`), migration legacy automatique.
- 2FA TOTP optionnelle (`ADMIN_TOTP_SECRET`), verification avec fenetre.
- Rate limit des tentatives de connexion par IP.

## CSRF et mutations

Toute mutation `/admin/*` exige l'en-tete `X-CSRF-Token` lie a la session ; le jeton
tourne apres chaque mutation.

## Cloisonnement

- Chemins corpus : sandbox `resolve()` (interdit `..`, absolus, symlinks sortants).
- SSRF : resolution DNS + refus des plages privees (`core/ssrf.py`).
- `/rag/rebuild` n'est plus public ; la reconstruction est une action admin.

## Secrets

- `.env` ignore par git.
- Redaction des logs (motifs `ghp_`, `sk-`, `Bearer`, champs sensibles).
- Aucun contenu de message LLM ni requete utilisateur journalise par defaut
  (`LOG_QUERIES=true` pour opt-in).

## Journalisation d'audit

Les actions sensibles (commandes service, auth, mutations corpus) emettent
`admin.action` / `auth.*` dans `audit.jsonl` avec acteur, action, cible, IP.
