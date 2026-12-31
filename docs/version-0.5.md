# Family Tracker 0.4 et 0.5 | Guide d’essai

Utiliser une instance isolée, deux comptes administrateurs actifs et des profils fictifs. Arrêter l’instance de test. Copier à part son dossier de données `family_tracker` et son ancien composant. Copier le nouveau dossier `custom_components/family_tracker` dans les composants personnalisés de cette instance. Redémarrer et, si nécessaire, ajouter Family Tracker dans Paramètres > Appareils et services.

Dans Outils de développement > Actions (Developer tools > Actions), créer deux profils avec `family_tracker.create_profile` et retrouver leurs identifiants avec `family_tracker.list_profiles`. Exécuter séparément chaque bloc ci-dessous. Remplacer A par le premier identifiant. Régler le fuseau de test sur America/Toronto pour les résultats indiqués.

## 0.4 | Tétée partagée

```yaml
action: family_tracker.start_nursing
data: {profile_id: "A", request_id: "n1", side: left, at: "2025-01-01T10:00:00-05:00"}
response_variable: debut
```

Copier la valeur de `event.id` à la place de N. Utiliser la valeur de `event.revision` de la dernière réponse.

```yaml
action: family_tracker.switch_side
data: {profile_id: "A", session_id: "N", revision: 1, request_id: "n2", side: right, at: "2025-01-01T10:05:00-05:00"}
response_variable: changement
```

Redémarrer la copie de test. Sur le deuxième appareil, consulter le bilan et retrouver `latest.nursing`. Essayer une fin avec la révision 1 et une clé distincte. La commande doit échouer. Terminer avec la révision 2.

```yaml
action: family_tracker.stop_nursing
data: {profile_id: "A", session_id: "N", revision: 2, request_id: "n3", at: "2025-01-01T10:08:00-05:00"}
response_variable: fin
```

Vérifier un seul boire, 300 secondes à gauche, 180 à droite et `last_side: right`. Chaque changement ferme le segment précédent à l’heure de début du suivant. Le volume reste nul au sens de `null`, donc inconnu.

## 0.4 | Biberon et tire-lait

```yaml
action: family_tracker.add_bottle
data: {profile_id: "A", request_id: "b1", milk_type: breast, volume_ml: 80, at: "2025-01-01T11:00:00-05:00"}
response_variable: biberon
```

Choisir `breast` pour le lait maternel, `formula` pour la préparation ou `mixed` pour un mélange. Les volumes sont des millilitres entiers positifs.

```yaml
action: family_tracker.start_pump
data: {profile_id: "A", request_id: "p1", at: "2025-01-01T12:00:00-05:00"}
response_variable: expression
```

Remplacer P par l’identifiant retourné.

```yaml
action: family_tracker.stop_pump
data: {profile_id: "A", session_id: "P", revision: 1, request_id: "p2", volume_ml: 55, at: "2025-01-01T12:10:00-05:00"}
response_variable: fin_expression
```

Le bilan du 1er janvier doit afficher deux boires, 80 ml au biberon, 55 ml exprimés et 600 secondes de tire-lait. La durée de la tétée ne produit aucune estimation de volume.

## 0.5 | Couches et sommeil

```yaml
action: family_tracker.add_diaper
data: {profile_id: "A", request_id: "d1", contents: both, at: "2025-01-01T17:00:00-05:00"}
response_variable: couche
```

Les choix sont `urine`, `stool` (selles) et `both`. Rejouer le bloc tel quel. Le total des couches et chacun des deux sous-totaux doivent rester à un.

```yaml
action: family_tracker.start_sleep
data: {profile_id: "A", request_id: "s1", at: "2025-01-01T23:30:00-05:00"}
response_variable: sommeil
```

Après rechargement, vérifier que `latest.sleep.end_utc` est nul et que `duration_seconds` progresse à chaque lecture. Remplacer S par l’identifiant de la séance.

```yaml
action: family_tracker.stop_sleep
data: {profile_id: "A", session_id: "S", revision: 1, request_id: "s2", at: "2025-01-02T00:30:00-05:00"}
response_variable: reveil
```

## Historique et bilan par profil

```yaml
action: family_tracker.care_history
data: {profile_id: "A", limit: 25, offset: 0}
response_variable: journal
```

Les événements sont classés par début décroissant. Filtrer avec `kind` parmi `nursing`, `bottle`, `pump`, `diaper` et `sleep`. Passer `next_offset` comme décalage suivant jusqu’à la valeur nulle. Taille de page de 1 à 100. Les insertions peuvent décaler les pages. Les suivis 0.2 et 0.3 restent accessibles par `get_history`.

```yaml
action: family_tracker.care_summary
data: {profile_id: "A", day: "2025-01-01"}
response_variable: bilan
```

Refaire avec le 2 janvier. Vérifier 1 800 secondes dans `local_day.sleep_seconds` chacun des deux jours. Omettre `day` pour aujourd’hui. Seul `local_day` dépend du jour choisi. Les champs `latest` par type et `last_feed` portent sur tout le profil. `last_24h` couvre les 24 heures précédant la lecture. Les comptes et volumes suivent le début du soin. Les durées suivent l’intersection avec la période, y compris pour les activités ouvertes. Les heures sont retournées en UTC. Le jour civil suit le fuseau HA et peut durer 23 ou 25 heures.

Vérifier que le deuxième profil reste vide et qu’un compte sans droits administratifs ne peut ni lire ni écrire. Répéter dans l’interface anglaise.

## Horaires, reprises et limites

Omettre `at` pour utiliser l’heure actuelle. Les dates explicites doivent inclure le décalage UTC. Les heures futures, les fins antérieures ou égales au dernier début et les chevauchements du même type sont refusés. Une séance ouverte empêche l’archivage. Une clé `request_id` distincte par commande permet de réessayer à l’identique et de récupérer la réponse initiale. Après une modification sur un autre appareil, relire la séance avant une nouvelle commande.

En 0.5, pour insérer une séance terminée dans un intervalle libre, fournir `at` et `end_at` dans l’action de démarrage. Inclure `volume_ml` pour le tire-lait. Une tétée saisie ainsi ne comporte qu’un côté. Pour plusieurs côtés, utiliser le parcours séquentiel avec les heures de chaque changement. La correction générale et le tableau de bord sont prévus pour 0.6 et 0.7. Les commandes et réponses sont conservées pour les reprises et peuvent figurer dans les traces HA. Les accès indirects restent à valider.

## Migration et retour arrière

Le composant 0.4 utilise le schéma 4. Le composant 0.5 utilise le schéma 5 et accepte directement les schémas 1 à 4. L’entrée HA reste en version 1. Les écritures sont verrouillées pendant la copie SQLite. La restauration en mémoire vérifie intégrité, version et contenu des tables avant la migration transactionnelle. Une base incompatible ou endommagée est refusée. Conserver une sauvegarde distincte du disque de test.

1. Arrêter l’instance isolée et préserver son dossier de données complet. Les ajouts postérieurs à la migration restent dans cette copie.
2. Restaurer la copie vérifiée `family_tracker.sqlite3.v3-*.bak` sous `family_tracker/family_tracker.sqlite3` dans un dossier vierge pour revenir au composant 0.3.0 du commit `6476cb4`. Depuis 0.4, utiliser la copie v4 avec le composant 0.4.0. Choisir toujours la version correspondant à la sauvegarde, jamais un simple changement manuel de numéro.
3. Vérifier que `PRAGMA quick_check` retourne `ok` et que `PRAGMA user_version` correspond. Redémarrer la copie isolée et comparer profils, séances, segments et mesures avec la référence. Une installation neuve ne possède pas de sauvegarde antérieure.

## Tests

Reprendre les [commandes de validation Linux](version-0.1.md#tests-reproductibles) sous Ubuntu 24.04 avec Python 3.14.2, HA 2026.10.4, pytest-homeassistant-custom-component 0.13.375 et Ruff 0.14.14. La [CI de la version 0.4](https://github.com/CastorAlex/ha-family-tracker/actions/runs/52950053427) a réussi 70 tests. Les 62 tests locaux de stockage de la version 0.5 passent sous Windows. Les résultats Linux finaux sont consignés dans la demande de fusion. Les essais visuels restent manuels.
