# FT-11 | Recette Yellow et deux téléphones / Acceptance

**NO-GO pour les données réelles tant que chaque case n’est pas validée. No live use until every check passes.** Noter versions, modèle, système, fuseau, date et résultat, sans contenu utilisateur. En cas d’échec arrêter les essais et appliquer le retour arrière du guide.

- [ ] Yellow de test, ZIP privé vérifié, démarrage à froid, rechargement, mise à jour 0.7 et retrait sans perte. Verify cold start, upgrade and removal with retained data.
- [ ] Compte administrateur A, membre B, compte refusé C. Tester accès direct, refus C, révocation de B sans reconnexion puis réactivation. Vérifier que B ne peut ni exporter ni sauvegarder. Verify roles, direct access and immediate revocation.
- [ ] Deux téléphones réels avec Companion, français clair et anglais sombre, petit écran, zoom, clavier et usage à une main. Check focus, contrast and touch targets on both phones.
- [ ] Deux profils fictifs, une tétée commencée sur A, changement de côté et fin sur B. Reprendre le sommeil après redémarrage. Check profile isolation and shared sessions after restart.
- [ ] Doubles appuis, panne après envoi, reprise sans doublon et correction périmée refusée. Check offline retry, duplicate prevention and stale edits.
- [ ] Minuit et changements d’heure, huit suivis, pagination, correction, suppression et bilans. Check midnight, clock changes, all eight tracks, edits, deletion and totals.
- [ ] Vérifier absence de marqueur fictif dans états, Recorder, traces, diagnostics, journaux HA et proxy, cache, URL et www. Inspect these channels for synthetic markers. Disable payload logging and external telemetry.
- [ ] Export sur poste chiffré, bornes, notes, enfants, volumes et formules. Verify private CSV download and spreadsheet import.
- [ ] Copie chiffrée hors Yellow, restauration sur seconde instance vide, comparaison intégrale, révisions, séances et totaux. Restore off-device copy independently and compare all records.
- [ ] Tester retour arrière, espace disque et rotation des copies. Test rollback, disk capacity and retention.

GO uniquement après résultats conformes, consentement au partage intégral du foyer et validation des limites. Approve only after all checks pass and household-wide sharing is accepted.

## FT-13 | Profils fictifs seulement

1. Sur deux appareils, ouvrir le même profil. Renommer sur A, actualiser sur B et vérifier le nom et les activités. Vérifier le refus d’archiver pendant une activité.
2. Archiver le dernier profil, ouvrir la liste repliée et le réactiver. Vérifier l’historique après redémarrage.
3. Sur une instance jetable, tester le téléchargement avant suppression et la restauration hors ligne dans un dossier isolé. Vérifier le refus d’un nom différent et d’une confirmation périmée après réactivation et nouvel archivage sur B.
4. Supprimer le profil fictif, redémarrer et vérifier sa disparition et la conservation des autres profils. Vérifier le refus des commandes administratives avec un compte membre.
