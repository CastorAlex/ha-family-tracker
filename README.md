# Family Tracker

La version de développement 0.3.0 ajoute le suivi de la pression artérielle par profil (FT-06). Elle conserve les profils, les contractions et les séances de mouvements. Les actions sont disponibles en français et en anglais dans Outils de développement > Actions.

**Essais isolés avec données fictives uniquement.** Avant le premier chargement, consulter le [guide 0.3, ses exemples et la procédure de retour arrière](docs/version-0.3.md). La migration sauvegarde la base SQLite et vérifie sa restauration avant de changer le schéma.

- [Versions](CHANGELOG.md), [séances et mouvements](docs/version-0.2.md) et [profils](docs/version-0.1.md)
- [Consignes de développement](AGENTS.md), [spécifications](docs/specifications.md) et [backlog](docs/backlog.md)

## Livraison envisagée

Tester d’abord par copie du dossier custom_components/family_tracker dans une instance de développement. Vérifier séparément la compatibilité HACS avec le mode de distribution privé. Aucun besoin de publier le dépôt. Les données restent sur l’instance locale. Avant toute utilisation réelle, valider les autorisations, la sauvegarde hors appareil et la restauration.
