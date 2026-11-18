# Runbook — restauration d'une fiche

1. Ouvrir le chunk dans Corpus -> Explorateur.
2. **Restaurer** :
   - tombstone -> retire le marqueur ;
   - surcharge -> retour a la base ;
   - ajout supprime -> repli sur l'historique (`history_restored`).
3. Verifier l'historique (liste sous le lecteur) et l'index (`chunks`).
4. En cas de doute : `POST /admin/api/corpus/history/{id}/restore`.
