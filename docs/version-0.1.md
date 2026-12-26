# Version 0.1.0 : développement isolé

## Portée et versions

FT-01, FT-02 et FT-03 seulement. Schéma SQLite 1 et version d’entrée HA 1. La suite communautaire `pytest-homeassistant-custom-component==0.13.375` exige `homeassistant==2026.10.4`. La CI utilise Ubuntu 24.04 et Python 3.14.2. Ruff est fixé à 0.14.14. Les dépendances directes de test sont dans `requirements-test.txt`.

Les API ont été vérifiées dans les sources HA de la cible : [configuration](https://github.com/home-assistant/core/blob/2026.10.4/homeassistant/components/shopping_list/config_flow.py), [actions et validation](https://github.com/home-assistant/core/blob/2026.10.4/homeassistant/helpers/service.py). La version cible utilise `probatio` pour les schémas. Aucun ajout de dépendance d’exécution externe : SQLite appartient à Python.

## Installation de développement seulement

1. Créer une instance HA de test indépendante, avec un répertoire de configuration neuf et sans accès aux données de production.
2. Copier uniquement `custom_components/family_tracker` dans son dossier `custom_components`, puis redémarrer cette instance de test.
3. Dans Paramètres > Appareils et services > Ajouter une intégration, choisir Family Tracker et confirmer. Une seconde entrée est refusée.
4. Dans Outils de développement > Actions, utiliser les quatre actions Family Tracker avec un compte administrateur actif. Choisir des noms fictifs. Les champs et descriptions suivent la langue FR ou EN de l’interface.

Les actions exigent une réponse HA : l’éditeur affiche le résultat; un script doit définir `response_variable`. `create_profile` et `rename_profile` prennent `label` (1 à 80 caractères après retrait des espaces aux extrémités). `rename_profile` et `archive_profile` prennent `profile_id`. `list_profiles` ne prend aucun champ et inclut les profils archivés.

Exemple dans l’éditeur YAML des actions, à exécuter manuellement avec un compte administrateur :

```yaml
action: family_tracker.create_profile
data:
  label: Profil fictif A
response_variable: resultat
```

La réponse est `{"profile": {"id": "…", "label": "Profil fictif A", "archived_at": null}}`. La liste retourne `{"profiles": [...]}`. L’archivage inscrit une date UTC, conserve l’identifiant et est idempotent. Un profil archivé ne peut pas être renommé dans cette version. Les noms identiques sont permis, les identifiants restent distincts.

## Persistance et erreurs

La base se trouve dans `<configuration HA>/family_tracker/family_tracker.sqlite3`, hors de `www`, du dépôt et de Recorder. Ce chemin est indépendant de l’identifiant d’entrée, donc retirer puis ajouter l’intégration retrouve les profils. Aucun fichier de production n’est modifié par le développement.

Chaque opération ouvre et ferme sa connexion dans un travail d’exécuteur. Un verrou sérialise les transactions et la fermeture. Le mode journal SQLite par défaut et les transactions explicites assurent le retour après validation de l’écriture. Aucun journal SQL ni contenu de profil n’est écrit par l’intégration dans les journaux HA.

Une erreur d’écriture annule la transaction et retourne une erreur traduite. Une base vide, endommagée, d’un schéma plus récent ou sans le schéma attendu est refusée. Une base supprimée après chargement n’est pas recréée pendant une action. Aucun mécanisme de migration ou de réparation automatique n’est présent. Après une initialisation interrompue, une base incomplète nécessite une intervention explicite dans l’instance de test.

Décharger ou retirer l’intégration conserve la base. Les connexions se ferment après chaque transaction; le déchargement et l’arrêt attendent les opérations déjà en cours et refusent les opérations tardives.

## Tests reproductibles

Sous Linux, dans un environnement virtuel dédié :

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m pip check
python -m ruff check .
python -m ruff format --check .
python -m pytest -q
```

Les fixtures utilisent un répertoire temporaire neuf et des profils fictifs. Les tests SQLite vérifient la réouverture, les erreurs de saisie et d’écriture, les requêtes paramétrées, le schéma inconnu, la corruption, les écritures concurrentes et la fermeture. Les tests HA vérifient les flux FR/EN, les actions traduites, les refus d’accès, le rechargement, l’arrêt et la conservation après retrait.

Compatibilité du banc de test : la suite 0.13.375 contient une fixture Bluetooth automatique visant `habluetooth.util.recover_adapter`, absent de sa dépendance installée. `tests/conftest.py` remplace uniquement cette fixture matérielle inutile par une fixture vide. Les tests vérifient que Bluetooth n’est pas chargé. Les API HA, la configuration, les traductions, les actions et SQLite sont exécutés réellement.

La suite de stockage seule peut fonctionner sous Windows sans charger HA : `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest tests/test_storage.py -q`. Dans PowerShell, définir cette variable avec `$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'`. Les avertissements sur les options asyncio sont attendus dans ce mode sans greffons. HA complet est validé séparément sous Linux dans la CI.

## Résultats

- Local : Python 3.14.2, SQLite 3.50.4, Windows, 19 tests SQLite et métadonnées réussis, avec deux avertissements asyncio attendus sans greffons.
- Suite HA locale : démarrage bloqué par l’absence du module Linux `fcntl` sous Windows. Les dépendances installées sont compatibles selon `uv pip check`.
- CI Ubuntu 24.04, Python 3.14.2 et HA 2026.10.4 : **30 tests réussis**, vérification des dépendances, analyse Ruff et formatage réussis. [Exécution de référence](https://github.com/CastorAlex/ha-family-tracker/actions/runs/51885084457), commit `b8140799283c17bb3e79a5402317489ad093e632`.
- Aucun essai sur la production. Aucun test visuel de navigateur ou de téléphone réalisé.

## Limites avant toute utilisation réelle

Cette version conserve uniquement des profils fictifs. Les actions refusent les comptes non administrateurs et les contextes anonymes, y compris les automatisations sans utilisateur. Cela ne constitue pas la validation complète des accès indirects de FT-11 : scripts, traces, sauvegardes et administrateurs HA doivent encore faire l’objet de cette validation. Les paramètres et réponses d’actions peuvent apparaître dans les traces HA. Aucune entité ni aucun diagnostic n’expose de profil dans cette version.

Le dossier est situé sous la configuration persistante HA, mais sa présence dans chaque type de sauvegarde HA doit encore être vérifiée. Sauvegarde hors appareil, restauration complète, export CSV, autorisations familiales, interface mobile et HACS privé ne sont pas livrés. Ne pas utiliser de données personnelles ou de santé avant ces validations.

## Retour arrière et conservation

1. Décharger l’intégration dans l’instance de développement, puis arrêter cette instance avant toute copie de base.
2. Copier le dossier `family_tracker` de la configuration vers une sauvegarde de test séparée. En l’absence de migration dans 0.1, le schéma reste 1. Ne jamais copier une base pendant une écriture.
3. Pour annuler l’installation, retirer `custom_components/family_tracker` de l’instance de test et redémarrer. Conserver la base sauvegardée et l’original; aucune suppression automatique n’est faite.
4. Pour revenir à 0.1.0 après un essai, remettre son code et uniquement une copie de base compatible de schéma 1, dans une instance isolée. Comparer la liste des identifiants, noms et dates d’archivage avec la copie de référence avant d’accepter la restauration.
5. Le dépôt avant 0.1 contenait seulement de la documentation : revenir à `main` avant fusion retire le composant, sans convertir la base. Aucune migration vers un ancien schéma n’est proposée.

La branche et la demande de fusion sont livrées pour revue. Ne pas fusionner ni déployer automatiquement.
