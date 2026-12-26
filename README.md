# Family Tracker

Projet de journal familial local pour Home Assistant. Domaine proposé `family_tracker`, dépôt privé `ha-family-tracker`. Ce lot de conception ne contient aucun composant installable.

## Démarrage dans Codex

Lire [les consignes](AGENTS.md), [la conception](docs/specifications.md) et [le backlog](docs/backlog.md). Utiliser cette première tâche dans une branche de travail.

> Implémente uniquement FT-01 à FT-03 pour la version 0.1. Vérifie les API sur la version stable de Home Assistant utilisée pour les tests. Documente les versions Python et HA. Teste en environnement isolé avec des profils fictifs. Ouvre une demande de fusion avec les résultats, les limites et la procédure de retour arrière. Aucun déploiement.

## Livraison envisagée

Tester d’abord par copie du dossier custom_components/family_tracker dans une instance de développement. Vérifier séparément la compatibilité HACS avec le mode de distribution privé. Aucun besoin de publier le dépôt. Les données restent sur l’instance locale. Avant toute utilisation réelle, valider les autorisations, la sauvegarde hors appareil et la restauration.
