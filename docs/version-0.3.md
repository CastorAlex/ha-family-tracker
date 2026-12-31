# Family Tracker 0.3.0 | Essai de FT-06

Utiliser une instance de développement isolée et des données fictives. La cible de test est Home Assistant 2026.10.4 avec Python 3.14.2. Le composant emploie SQLite et conserve les données hors de Recorder. Il ne fournit aucune interprétation clinique.

## Préparation

1. Arrêter l’instance de test. Garder une copie distincte de son dossier de données `family_tracker` et de la version précédente de `custom_components/family_tracker`.
2. Copier le composant 0.3.0 uniquement dans `custom_components/family_tracker` de cette instance. Redémarrer. Sur une installation neuve, ajouter Family Tracker dans Paramètres > Appareils et services.
3. Avec un administrateur actif, ouvrir Outils de développement > Actions. Vérifier les profils avec `family_tracker.list_profiles`. Créer deux profils fictifs au besoin avec `family_tracker.create_profile`. Remplacer PROFIL_A par le premier identifiant dans chaque bloc.

## Saisir deux mesures

Dans **Enregistrer la pression artérielle** (Record blood pressure), exécuter les blocs séparément. Les deux pressions sont des entiers positifs en mmHg. Le pouls est un entier positif en battements par minute. La note facultative accepte jusqu’à 500 caractères. Ces contrôles vérifient le format des données.

```yaml
action: family_tracker.add_blood_pressure
data:
  profile_id: "PROFIL_A"
  request_id: "ft06-a-1"
  at: "2025-01-01T09:00:00-05:00"
  systolic: 123
  diastolic: 78
response_variable: premiere
```

```yaml
action: family_tracker.add_blood_pressure
data:
  profile_id: "PROFIL_A"
  request_id: "ft06-a-2"
  at: "2025-01-01T09:15:00-05:00"
  systolic: 123
  diastolic: 78
  pulse: 84
  note: "Essai fictif B"
response_variable: seconde
```

Chaque réponse contient `reading.id`, `profile_id`, `at_utc`, `systolic`, `diastolic`, `pulse` et `note` sous la clé `reading`. Les deux identifiants doivent être distincts. Un champ facultatif absent retourne `null`. Omettre `at` pour utiliser l’heure courante. Une date explicite doit inclure son décalage UTC. Les saisies rétroactives sont acceptées et les heures futures sont refusées.

Choisir une nouvelle clé de requête de 1 à 100 caractères pour chaque écriture, tous profils et activités confondus. Répéter le deuxième bloc à l’identique doit retourner la même mesure. Une clé réutilisée avec des données modifiées produit une erreur. Une autre clé au même instant UTC pour le même profil est aussi refusée, même avec un décalage horaire différent.

## Vérifier l’historique et les séries

Après redémarrage, choisir **Consulter l’historique** (Read activity history).

```yaml
action: family_tracker.get_history
data:
  profile_id: "PROFIL_A"
  kind: blood_pressure
  limit: 25
  offset: 0
response_variable: historique
```

- Sur un profil neuf, `readings` doit contenir deux lignes de la plus récente à la plus ancienne. Seule la plus récente contient le pouls et la note.
- `series.systolic` et `series.diastolic` présentent chacune deux points `at_utc` et `value`, du plus ancien au plus récent, à 14 h et 14 h 15 UTC. Les deux séries portent sur la page demandée. Elles contiennent uniquement les heures et les pressions en mmHg.
- Avec `limit: 1`, utiliser `next_offset` comme prochain décalage jusqu’à la valeur nulle. La limite va de 1 à 100. Les nouvelles insertions peuvent décaler les pages.
- Vérifier que le deuxième profil ne voit aucune de ces lignes. Il peut enregistrer une mesure au même instant avec une nouvelle clé. Les profils archivés restent consultables et refusent les nouveaux ajouts.
- Vérifier le refus de lecture et d’écriture pour un compte sans droits administratifs. Refaire le parcours avec l’interface en anglais.

## Migration et retour arrière

La base reste dans `<configuration HA>/family_tracker/family_tracker.sqlite3`. L’entrée HA reste en version 1. Le premier chargement du schéma 1 ou 2 bloque les écritures, crée une sauvegarde SQLite locale et en vérifie la restauration en mémoire. Le contrôle compare chaque ligne des tables existantes, y compris les séances, mouvements et requêtes du schéma 2. La création de la table et le passage au schéma 3 se font dans une même transaction. En cas d’échec, conserver la source et vérifier les copies avant de les utiliser. Un fichier de sauvegarde incomplet peut subsister.

1. Arrêter l’instance d’essai. Conserver tout le dossier de données 0.3 séparément. Les mesures ajoutées après la migration ne figurent pas dans la sauvegarde préalable.
2. Pour revenir à 0.2.0, copier la sauvegarde vérifiée `family_tracker.sqlite3.v2-*.bak` dans un dossier vierge sous le nom `family_tracker/family_tracker.sqlite3`. Vérifier que `PRAGMA quick_check` retourne `ok` et que `PRAGMA user_version` retourne 2. Remettre le composant du commit `25012ac`.
3. Redémarrer cette copie isolée et comparer les profils, les séances ouvertes et les mouvements avec la référence. En cas de mise à niveau directe depuis 0.1, utiliser la copie v1 avec son composant 0.1.0. Une base neuve de version 3 n’a pas de sauvegarde antérieure. Ne jamais abaisser manuellement le numéro de schéma.

## Validation et limites

Reprendre les [commandes de test](version-0.1.md#tests-reproductibles) dans un environnement virtuel neuf sous Ubuntu 24.04. Les dépendances incluent pytest-homeassistant-custom-component 0.13.375 et Ruff 0.14.14. La suite locale de stockage sous Windows a réussi les 47 tests avec Python 3.14.2 et SQLite 3.50.4. La [CI Linux](https://github.com/CastorAlex/ha-family-tracker/actions/runs/51945007920) a réussi les 60 tests, y compris les essais Home Assistant, ainsi que les contrôles de dépendances et de style.

Les séries sont retournées par les actions. Cette version ne crée ni graphique Lovelace ni entité de mesure. Les commandes et réponses de reprise, y compris les notes, sont conservées dans la base locale. Les paramètres et résultats peuvent apparaître dans les traces de scripts HA. Les accès indirects et les sauvegardes hors appareil restent à valider. Aucun essai sur des données réelles.
