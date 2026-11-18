# restore.sh

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Restauration des donnees.
**Emplacement** : `restore.sh`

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
