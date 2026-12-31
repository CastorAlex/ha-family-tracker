# Family Tracker 0.6.0 | Historique et corrections

Utiliser une instance isolée et des profils fictifs. Arrêter l’instance et copier séparément son composant et son dossier de données avant de remplacer `custom_components/family_tracker`. Au redémarrage, le schéma 6 conserve les profils et les identifiants des entrées. L’entrée de configuration HA reste en version 1.

## Essai avec deux administrateurs

Dans Outils de développement > Actions (Developer tools > Actions), exécuter chaque exemple séparément. Remplacer A par un identifiant de profil actif obtenu avec `family_tracker.list_profiles`. Choisir des horaires libres et une nouvelle clé de requête pour chaque commande.

### 1. Saisir une séance passée

```yaml
action: family_tracker.add_session
data:
  profile_id: "A"
  request_id: "ft09-demo-1"
  kind: movements
  at: "2025-01-02T09:00:00-05:00"
  end_at: "2025-01-02T09:10:00-05:00"
  movements:
    - "2025-01-02T09:01:00-05:00"
    - "2025-01-02T09:06:00-05:00"
response_variable: seance
```

Pour une contraction, choisir `contraction` et omettre `movements`. Les heures doivent inclure leur décalage UTC. Les mouvements sont strictement croissants et compris dans la séance. Une entrée rétroactive ne doit pas chevaucher une séance du même type et du même profil. Pour les autres suivis, utiliser les [actions de pression](version-0.3.md) et les [actions de soins](version-0.5.md) avec `at` et, pour une séance terminée, `end_at`. Une tétée passée peut ensuite recevoir ses changements de côté dans l’ordre.

### 2. Consulter l’historique

```yaml
action: family_tracker.event_history
data:
  profile_id: "A"
  kind: movements
  from_at: "2025-01-02T00:00:00-05:00"
  until: "2025-01-03T00:00:00-05:00"
  limit: 10
response_variable: historique
```

Les résultats sont triés par heure décroissante, puis par identifiant. Le filtre porte sur le début, borne inférieure incluse et borne supérieure exclue. Omettre le type ou les bornes pour élargir la recherche. Les entrées incluent `at_utc` et `at_local`. La limite est de 1 à 100, 25 par défaut.

Renvoyer `next_cursor` dans `cursor` avec les mêmes filtres jusqu’à une valeur nulle. Les ajouts ultérieurs sont exclus de ce parcours. Une modification ou une suppression sur le profil impose de repartir de la première page. Les durées en cours sont calculées au moment de chaque lecture. Les anciennes actions de lecture restent disponibles avec leur pagination par décalage.

### 3. Corriger une entrée

Remplacer E par `events[0].id` et 3 par la révision réellement lue. La révision peut avancer de plusieurs unités lors d’une opération composée. Toujours reprendre la valeur retournée.

```yaml
action: family_tracker.update_event
data:
  profile_id: "A"
  event_id: "E"
  revision: 3
  request_id: "ft09-demo-2"
  changes:
    end_at: "2025-01-02T09:08:00-05:00"
response_variable: correction
```

Vérifier 480 secondes. Rejouer la même commande après rechargement doit rendre la même réponse. Avec une autre clé et l’ancienne révision, le second administrateur doit recevoir un refus. Relire la séance. Pour déplacer un mouvement, ajouter `child_id` avec son identifiant dans `event.movements`, et utiliser la révision actuelle de la séance.

```yaml
action: family_tracker.update_event
data:
  profile_id: "A"
  event_id: "E"
  child_id: "M"
  revision: 4
  request_id: "ft09-demo-3"
  changes:
    at: "2025-01-02T09:02:00-05:00"
response_variable: mouvement
```

Une correction ne change ni le profil ni le type. Fournir uniquement les champs à modifier. Toute incohérence annule la transaction.

| Type | Champs de changes |
|---|---|
| Tous | `at` pour l’heure de la mesure ou le début |
| Séances | `end_at` pour la fin ou `null` pour rouvrir si le créneau est libre |
| contraction, sleep | Début et fin |
| movements | `add_at` ajoute un mouvement. Avec `child_id`, `at` déplace ce mouvement |
| blood_pressure | `systolic`, `diastolic`, `pulse`, `note`. Utiliser `null` pour effacer le pouls ou la note |
| nursing | `side` pour le côté initial, `flip_sides: true` pour inverser toute la tétée, `add_at` avec `side` pour insérer un changement. Avec un identifiant de segment, modifier `at` ou `side` en conservant l’alternance |
| bottle | `milk_type` parmi breast, formula ou mixed, et `volume_ml` |
| pump | `volume_ml` obligatoire à la clôture. Remettre ce champ à `null` lors d’une réouverture |
| diaper | `contents` parmi urine, stool ou both |

Le premier segment commence avec la tétée. Modifier son début sur la séance. La fin de chaque segment est déterminée par le début du suivant ou la clôture de la tétée.

### 4. Supprimer avec confirmation

Relire l’entrée et vérifier le profil, l’identifiant et la révision. Ajouter `child_id` pour supprimer seulement un mouvement ou un segment. Sans ce champ, la suppression de la séance inclut tous ses éléments.

```yaml
action: family_tracker.delete_event
data:
  profile_id: "A"
  event_id: "E"
  revision: 5
  request_id: "ft09-demo-4"
  confirm: true
response_variable: suppression
```

Vérifier d’abord le refus avec `confirm: false`. Supprimer un changement de côté prolonge le segment précédent et fusionne les côtés identiques contigus. Supprimer le premier segment reporte le début au suivant. Pour une tétée à un seul segment, supprimer la séance entière.

Les commandes et leurs réponses initiales sont conservées dans SQLite pour garantir les reprises, même après suppression du journal. Une clé rejouée peut donc rendre une réponse ancienne sans recréer l’entrée. La suppression ne constitue pas un effacement des traces, des sauvegardes ni de cette mémoire de reprise.

### 5. Comparer les bilans avant et après correction

```yaml
action: family_tracker.event_stats
data:
  profile_id: "A"
  window: 7d
response_variable: bilan
```

Pour un essai dans cette fenêtre, remplacer les dates précédentes par celles d’hier. `today` commence à minuit dans le fuseau HA. Les périodes `24h`, `7d`, `14d` et `30d` sont glissantes, en multiples de 24 heures. La borne finale est exclue.

- `counts` compte les événements ponctuels et les débuts par type. `durations` donne les secondes réellement comprises dans la fenêtre, séances ouvertes comprises.
- `movement_count` et `movements` suivent les heures individuelles. `points` fournit les données chronologiques pour les graphiques. Distinguer `started_in_window` des secondes intersectées. Les segments bruts gardent leurs bornes originales.
- `totals` sépare les côtés, le volume bu au biberon et le volume exprimé. Les volumes sont rattachés au début du soin. Une couche mixte vaut une entrée et alimente les deux sous-totaux.
- Pour contrôler un jour local passé, utiliser aussi `care_summary` avec `day`. Vérifier une sieste de 23 h 30 à 0 h 30 et les deux changements d’heure. Refaire les essais sur le deuxième profil et vérifier le refus d’un compte sans droits administratifs.

## Retour arrière et validation

Avant de migrer, le composant sauvegarde la base sous `family_tracker.sqlite3.vN-*.bak` dans le dossier des données. Il teste la restauration en mémoire et compare les tables avant de créer l’index des événements et les identifiants des enfants dans une transaction. Les schémas 1 à 5 sont acceptés.

1. Arrêter l’instance d’essai. Conserver séparément le dossier complet de version 0.6, y compris les modifications postérieures à la migration.
2. Pour revenir à 0.5, restaurer la copie v5 vérifiée dans un dossier vierge sous `family_tracker/family_tracker.sqlite3`. Contrôler `PRAGMA quick_check` et `PRAGMA user_version` (ok et 5). Remettre le composant du commit `34eb84c`. Pour une autre version source, utiliser sa sauvegarde et le composant correspondant.
3. Redémarrer la copie isolée et comparer profils, historiques, mesures, séances ouvertes, mouvements et segments. Ne jamais abaisser le numéro de schéma à la main.

Les [commandes de validation](version-0.1.md#tests-reproductibles) ciblent Ubuntu 24.04, Home Assistant 2026.10.4, Python 3.14.2, pytest-homeassistant-custom-component 0.13.375 et Ruff 0.14.14. Les résultats Linux figurent dans la PR. Les profils archivés restent en lecture seule. L’accès est réservé aux administrateurs actifs identifiés. Les bilans rendent les points de la fenêtre en une réponse. Les essais de grande volumétrie, l’interface mobile et les validations de production restent à faire.
