# docker-compose.override.yml

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Surcharge locale (bind-mount du code, corpus, overlay).
**Emplacement** : `docker-compose.override.yml`

## API publique

- Sans objet (fichier d'exploitation).

## Dépendances

- Docker / systemd / shell selon le fichier.

## Données et effets de bord

- Modifie le deploiement ou les donnees de l'hote.

## Événements loggés

- Les operations applicatives sont journalisees par l'agent.

## Tests associés

- Verifie par les tests d'integration (`tests/test_integration.py`).

## Points de vigilance

- Appliquer sur une copie avant production.
