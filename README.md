# Family Tracker

La version de développement 0.2.0 ajoute les contractions et les séances de mouvements (FT-04 et FT-05) aux profils de la version 0.1. Les actions se trouvent dans Outils de développement > Actions de Home Assistant, en français et en anglais.

**Essais isolés avec des profils fictifs uniquement.** Le premier chargement migre la base locale après sauvegarde et vérification de la restauration. Lire le [guide d’essai et de retour arrière](docs/version-0.2.md) avant de commencer.

- [Versions](CHANGELOG.md) et [guide précédent](docs/version-0.1.md)
- [Consignes de développement](AGENTS.md), [spécifications](docs/specifications.md) et [backlog](docs/backlog.md)

## Livraison envisagée

Tester d’abord par copie du dossier custom_components/family_tracker dans une instance de développement. Vérifier séparément la compatibilité HACS avec le mode de distribution privé. Aucun besoin de publier le dépôt. Les données restent sur l’instance locale. Avant toute utilisation réelle, valider les autorisations, la sauvegarde hors appareil et la restauration.
