# Spécifications fonctionnelles et techniques

## Parcours mobile

Deux adultes autorisés partagent le même journal. L’écran présente le profil actif, les activités ouvertes, le dernier boire, le dernier changement de couche et les totaux des 24 dernières heures. Un adulte peut terminer ce que l’autre a commencé. Chaque bouton confirme l’écriture après validation en base. Si la connexion échoue, afficher un échec explicite et permettre la saisie rétroactive. Aucune promesse de fonctionnement hors connexion au serveur.

| Suivi | Saisie | Résultat |
|---|---|---|
| Contractions | Début et fin | Durée en secondes, intervalle de début à début, moyenne sur les cinq derniers intervalles disponibles avec taille de l’échantillon |
| Mouvements | Séance, ajout, annulation du dernier mouvement, fin | Heures individuelles, nombre et durée de séance |
| Pression | Systolique, diastolique en mmHg, pouls facultatif en battements/min et note | Une ligne par mesure et deux séries temporelles |
| Boires | Sein gauche ou droit, changement de côté, biberon avec type de lait et volume en ml | Durée par côté, nombre de séances, volume mesuré séparément |
| Tire-lait | Début, fin et volume en ml | Total exprimé distinct des quantités bues |
| Couches | Urine, selles ou les deux | Une couche mixte compte pour une couche et dans les deux sous-totaux |
| Sommeil | Endormi et réveillé | Temps dormi dans la fenêtre, période en cours comprise |

Historique filtrable par profil, période et activité. Autoriser l’ajout rétroactif, la correction et la suppression confirmée. Recalculer après correction. Distinguer jour civil local et période glissante. Compter les événements par heure de début et limiter les durées à leur intersection avec la période. Ne pas déduire un volume d’une durée de tétée.

## Architecture proposée

Une entrée de configuration par foyer, plusieurs profils indépendants des comptes HA. Conserver les mesures dans une base SQLite dédiée hors de www et du dépôt. Utiliser un chemin persistant résolu via la configuration HA. Vérifier explicitement la couverture des sauvegardes. Séparer stockage, logique métier, actions HA et présentation Lovelace.

- profiles(id, label, archived_at). Identifiant stable et opaque. Archiver sans supprimer l’historique.
- events(id, profile_id, kind, start_utc, end_utc, parent_id, payload, revision, request_id). Références contrôlées, index sur profil, type et date. Identifiant de requête unique pour les reprises. Données spécifiques validées par type. Les mouvements et segments de tétée référencent une séance.
- Distinguer par type les événements ponctuels des séances ouvertes. Une seule séance ouverte par profil et type. Transaction atomique pour changer de sein. Refuser la fin avant le début et les conflits de révision. Stocker en UTC, afficher dans le fuseau HA, calculer le temps écoulé depuis l’heure enregistrée.
- Actions proposées sous family_tracker.*. start_activity et add_event renvoient un identifiant. stop_activity cible une séance ouverte. update_event et delete_event vérifient la révision. get_history filtre et pagine. Exposer des erreurs traduites.
- Vérifier côté serveur qui peut lire, écrire et exporter les données. Tester un compte non autorisé, y compris les accès indirects par états, traces et scripts. Un onglet masqué ne garantit pas la confidentialité. Éviter toute note sensible dans les entités.
- Sauvegarde SQLite cohérente, copie chiffrée hors appareil, restauration en instance isolée et comparaison des enregistrements. Export CSV sur demande, protégé contre les formules de tableur. Aucune intégration Notion requise.
