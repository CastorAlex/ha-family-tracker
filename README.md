# Family Tracker 1.0.0

Journal familial local et bilingue pour Home Assistant. Le tableau de bord mobile Famille réunit les boires, couches, sommeil, contractions, mouvements, pression, corrections et statistiques. Aucun avis clinique.

- [Installation privée sur Yellow et retour arrière](docs/installation-fr.md)
- [Private install, backup and rollback](docs/installation-en.md)
- [Recette obligatoire sur matériel réel](docs/recette.md)
- [Audit des accès et limites](docs/audit-1.0.md)
- [Notes de version](CHANGELOG.md), [consignes](AGENTS.md), [spécifications](docs/specifications.md), [backlog](docs/backlog.md)

**Données fictives uniquement avant validation sur le matériel réel.** Les exemples d’actions des guides 0.1 à 0.7 concernent ces anciennes versions. La carte 1.0 remplace les appels de services par une route POST privée. Une installation 0.7 doit mettre à jour le composant et le JS ensemble.

## Gestion des profils

Les administrateurs ouvrent **Gérer les profils** avec la roue dentée du sélecteur. L’archivage masque un profil sur tous les appareils et conserve son historique. Seuls les profils archivés peuvent être supprimés définitivement. Voir les [précautions de sauvegarde](docs/installation-fr.md).

## Langue du tableau de bord

La carte suit la langue de Home Assistant, y compris le français canadien. Le bouton FR ou EN change la langue de la carte jusqu’au rechargement. Pour ouvrir la carte en français même si Home Assistant est en anglais, utilisez cette configuration dans le tableau de bord.

```yaml
type: custom:family-tracker-card
language: fr
```

Use `language: en` for English or omit `language` to follow Home Assistant. The FR or EN button switches languages until reload.

## Reproduire les contrôles

Sous Ubuntu 24.04 avec Python 3.14.2, installer requirements-test.txt dans un environnement vierge. Exécuter `python -m pip check`, `python -m ruff check .`, `python -m ruff format --check .` et `python -m pytest -q`. Dans un second environnement, installer playwright==1.56.0 puis `python -m playwright install --with-deps chromium` et `python tests/browser_check.py`. Construire le ZIP vérifié avec `python build_release.py`. La CI privée réalise ces étapes sur les demandes de fusion et sur main.
