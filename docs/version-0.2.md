# Essayer Family Tracker 0.2.0

## Préparer une instance isolée

Utiliser une instance de développement avec une configuration neuve ou une copie fictive de la version 0.1.0. Ne jamais pointer vers la production. Arrêter l’instance, conserver une copie distincte du dossier de données et du composant 0.1.0. Copier uniquement le dossier `custom_components/family_tracker` de la branche de travail dans le répertoire des composants personnalisés de test. Redémarrer. Sur une installation neuve, ajouter Family Tracker dans Paramètres > Appareils et services.

La cible est Home Assistant 2026.10.4 avec Python 3.14.2. L’entrée HA reste en version 1. Le schéma SQLite passe à 2. Seul un administrateur actif identifié peut appeler les actions. Tester en français puis en anglais dans Outils de développement > Actions (Developer tools > Actions). Utiliser des noms fictifs. La réponse apparaît dans l’éditeur. Dans un script, fournir une variable de réponse et conserver un contexte administrateur.

## Essai manuel

Créer deux profils fictifs avec `family_tracker.create_profile` et le champ `label`. Utiliser `family_tracker.list_profiles` pour comparer les identifiants et les statuts avec ceux de la version précédente. Remplacer PROFIL_A et SESSION dans chaque exemple par les identifiants retournés. Exécuter les blocs séparément. Les dates fixes supposent des profils sans historique plus récent.

### Contractions

Démarrer une activité (Start an activity). Conserver la valeur de `session.id`.

```yaml
action: family_tracker.start_activity
data:
  profile_id: "PROFIL_A"
  kind: contraction
  request_id: "essai-c1-debut"
  at: "2025-01-01T10:00:00-05:00"
response_variable: debut
```

Terminer une activité (End an activity).

```yaml
action: family_tracker.stop_activity
data:
  profile_id: "PROFIL_A"
  session_id: "SESSION"
  request_id: "essai-c1-fin"
  at: "2025-01-01T10:00:45-05:00"
response_variable: fin
```

Consulter l’historique (Read activity history) après redémarrage.

```yaml
action: family_tracker.get_history
data:
  profile_id: "PROFIL_A"
  kind: contraction
  limit: 10
  offset: 0
response_variable: historique
```

Vérifier que `sessions[0].duration_seconds` reste à 45. À 10 h 05 le jour de l’exemple, `since_start_seconds` vaut 300. Il continue de progresser lors des lectures suivantes. Omettre `at` pour essayer en temps réel. Une séance en cours a un `end_utc` nul et sa durée progresse depuis le début enregistré.

Recommencer à 10 h 03 avec de nouvelles clés. L’intervalle vaut 180 secondes, calculé de début à début. Pour chaque contraction, `interval_seconds` est le dernier écart et `average_seconds` la moyenne d’au plus cinq écarts se terminant à cette contraction, même en dehors de la page demandée. Le champ `sample_size` donne leur nombre. Avant le deuxième début, les deux valeurs sont nulles et la taille vaut zéro.

### Mouvements

Réutiliser le premier bloc avec `kind: movements`, `request_id: "essai-m-debut"` et une heure de 11 h. Conserver le nouvel identifiant de séance. Ajouter un mouvement (Add a movement).

```yaml
action: family_tracker.add_movement
data:
  profile_id: "PROFIL_A"
  session_id: "SESSION"
  request_id: "essai-m1"
  at: "2025-01-01T11:00:10-05:00"
response_variable: mouvement
```

Répéter à 11 h 00 min 20 s puis à 11 h 00 min 30 s avec les clés essai-m2 et essai-m3. Relancer le dernier bloc à l’identique. Le nombre doit rester à trois. Annuler le dernier mouvement (Undo the last movement).

```yaml
action: family_tracker.undo_movement
data:
  profile_id: "PROFIL_A"
  session_id: "SESSION"
  request_id: "essai-annulation"
response_variable: annulation
```

Redémarrer avant la clôture. Refaire la consultation avec `kind: movements`. Vérifier que `count` vaut 2 et que `movements_utc` contient les heures 16 h 00 min 10 s et 16 h 00 min 20 s UTC. Terminer avec le bloc de clôture à 11 h 01, la clé essai-m-fin et l’identifiant de cette séance. Vérifier une durée de 60 secondes après rechargement. L’historique du deuxième profil doit rester vide.

### Règles et limites

- Une clé `request_id` distincte de 1 à 100 caractères est obligatoire par écriture d’activité, tous profils confondus. Une reprise identique renvoie la réponse initiale, qui peut être ancienne. Relire l’historique pour obtenir l’état courant. Une même clé avec des paramètres différents est refusée.
- Une seule séance ouverte par type et par profil. Une séance ouverte empêche l’archivage. Un profil archivé conserve son historique en lecture. Essayer une seconde ouverture, une clôture avec un autre profil et un ajout après clôture pour vérifier les refus.
- Les heures fournies exigent un décalage UTC explicite. Les résultats sont en UTC et les durées en secondes. Les saisies doivent suivre l’ordre chronologique. Les heures futures, mouvements au même instant et fins antérieures au dernier mouvement sont refusés. Les mouvements sont annulables uniquement avant la clôture.
- L’historique commence par la séance la plus récente. Utiliser `next_offset` comme prochain `offset` jusqu’à la valeur nulle. La limite est de 25 par défaut, de 1 à 100. La pagination peut se décaler si une nouvelle séance commence entre deux lectures.
- Les réponses des écritures sont conservées localement pour les reprises, y compris les anciens résultats avant annulation. La base peut grossir lors de longues séances. Les traces HA peuvent contenir les paramètres et les réponses. Aucune validation complète des accès indirects ou des sauvegardes hors appareil. Aucun tableau de bord, avis clinique ou déploiement.

## Migration et retour arrière

La base est `<configuration HA>/family_tracker/family_tracker.sqlite3`. Le stockage reste indépendant de Recorder. La migration verrouille les écritures, valide la structure 1, copie la base avec l’API SQLite et restaure la copie en mémoire. Elle contrôle l’intégrité, la version et toutes les lignes de profils avant les changements transactionnels. En cas d’échec, vérifier la base source avant de réessayer. Une copie interrompue peut exister. Ne pas la considérer comme valide sans vérification.

Le repère `family_tracker.initialized` et les copies v1 permettent de détecter un fichier manquant. Si le dossier entier disparaît, une installation neuve et une perte totale sont indiscernables. La copie locale ne protège pas contre une perte de disque.

1. Arrêter l’instance de test. Préserver séparément tout le dossier de données 0.2, avec ses fichiers auxiliaires. Les nouvelles séances ne sont pas lisibles par 0.1.
2. Dans une autre configuration isolée, copier la sauvegarde préalable `family_tracker.sqlite3.v1-*.bak` issue de la migration réussie sous le nom `family_tracker/family_tracker.sqlite3`. Utiliser un dossier vierge. Vérifier que `PRAGMA quick_check` retourne `ok` et que `PRAGMA user_version` retourne 1. Comparer les profils avec la référence avant migration.
3. Remettre le composant 0.1.0 du commit `613eff8` et redémarrer cette copie. Comparer les identifiants, noms et statuts dans la liste des profils. Une installation neuve 0.2 n’a aucune copie 0.1. Dans ce cas, décharger le composant et conserver la base 2 séparément.
4. Ne jamais abaisser manuellement la version de schéma. Le retrait de l’intégration ne supprime pas la base.

## Reproduire la validation

Sous Ubuntu 24.04 avec Python 3.14.2, dans un environnement virtuel neuf, utiliser les commandes du [guide 0.1](version-0.1.md#tests-reproductibles). La suite utilise pytest-homeassistant-custom-component 0.13.375 et Ruff 0.14.14. La fixture Bluetooth incompatible reste isolée comme en 0.1. Les essais utilisent uniquement des données synthétiques. Les 34 tests locaux de stockage et métadonnées ont réussi sous Windows avec SQLite 3.50.4. Les essais visuels dans l’interface restent manuels.
