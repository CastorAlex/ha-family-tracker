# Family Tracker 1.0.0

Journal familial local et bilingue pour Home Assistant. Le tableau de bord mobile Famille réunit les boires, couches, sommeil, contractions, mouvements, pression, corrections et statistiques. Aucun avis clinique.

- [Installation privée sur Yellow et retour arrière](docs/installation-fr.md)
- [Private install, backup and rollback](docs/installation-en.md)
- [Recette obligatoire sur matériel réel](docs/recette.md)
- [Audit des accès et limites](docs/audit-1.0.md)
- [Notes de version](CHANGELOG.md), [consignes](AGENTS.md), [spécifications](docs/specifications.md), [backlog](docs/backlog.md)

**Données fictives uniquement avant validation sur le matériel réel.** Les exemples d’actions des guides 0.1 à 0.7 concernent ces anciennes versions. La carte 1.0 remplace les appels de services par une route POST privée. Une installation 0.7 doit mettre à jour le composant et le JS ensemble.

## Reproduire les contrôles

Sous Ubuntu 24.04 avec Python 3.14.2, installer requirements-test.txt dans un environnement vierge. Exécuter `python -m pip check`, `python -m ruff check .`, `python -m ruff format --check .` et `python -m pytest -q`. Dans un second environnement, installer playwright==1.56.0 puis `python -m playwright install --with-deps chromium` et `python tests/browser_check.py`. Construire le ZIP vérifié avec `python build_release.py`. La CI privée réalise ces étapes sur les demandes de fusion et sur main.
