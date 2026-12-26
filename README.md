# Family Tracker

Journal familial local pour Home Assistant. Domaine `family_tracker`, dépôt privé `ha-family-tracker`. La version de développement 0.1.0 implémente uniquement FT-01 à FT-03 : configuration, stockage SQLite dédié et profils.

## Version 0.1.0

Cible de validation : Home Assistant **2026.10.4**, Python **3.14.2** et `pytest-homeassistant-custom-component` **0.13.375**. Cette cible stable correspond aux dépendances exactes de la suite de tests. La compatibilité avec les autres versions n’est pas présumée.

Consulter [le guide de développement, les tests et le retour arrière](docs/version-0.1.md) et [le journal des versions](CHANGELOG.md). Données fictives seulement. Aucun déploiement de production, aucune mesure de santé et aucun tableau de bord dans ce lot.

## Démarrage dans Codex

Lire [les consignes](AGENTS.md), [la conception](docs/specifications.md) et [le backlog](docs/backlog.md). Utiliser cette première tâche dans une branche de travail.

> Implémente uniquement FT-01 à FT-03 pour la version 0.1. Vérifie les API sur la version stable de Home Assistant utilisée pour les tests. Documente les versions Python et HA. Teste en environnement isolé avec des profils fictifs. Ouvre une demande de fusion avec les résultats, les limites et la procédure de retour arrière. Aucun déploiement.

## Livraison envisagée

Tester d’abord par copie du dossier custom_components/family_tracker dans une instance de développement. Vérifier séparément la compatibilité HACS avec le mode de distribution privé. Aucun besoin de publier le dépôt. Les données restent sur l’instance locale. Avant toute utilisation réelle, valider les autorisations, la sauvegarde hors appareil et la restauration.
