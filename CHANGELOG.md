# Journal des versions

## 1.0.0 | FT-11

- Installation privée par ZIP déterministe et contrôle SHA-256. Schéma 6 inchangé depuis 0.7.
- Rupture de compatibilité avec les services HA. Carte 1.0 requise, route POST authentifiée, membres du foyer facultatifs et révocables.
- Sauvegarde vérifiée, restauration hors ligne dans un nouveau dossier et CSV privé protégés. Les heures locales ambiguës sont refusées à la saisie.
- [Guide](docs/installation-fr.md) et [recette physique](docs/recette.md). La validation sur Yellow et téléphones reste obligatoire.

## 0.7.0, développement

- FT-10 ajoute une carte Lovelace bilingue avec saisie rapide, chronomètres, historique modifiable et statistiques sur 7, 14 ou 30 jours.
- L’action dashboard fournit un instantané par profil aux administrateurs. La création de profil accepte request_id et les actions de séance acceptent une révision pour détecter les conflits.
- Aucune migration depuis 0.6.0. Voir le [guide Famille](docs/version-0.7.md) pour installer la ressource et tester la reprise réseau.

## 0.6.0, développement

- FT-09 unifie les huit types de suivi dans un historique filtré par profil, type et période avec curseur de pagination.
- Les corrections et les suppressions confirmées utilisent la révision de la séance ou de l’entrée. Les mouvements et segments gardent leurs propres identifiants.
- Les bilans distinguent les débuts des durées dans le jour civil ou les dernières 24 heures, 7, 14 ou 30 journées de 24 heures.
- Le schéma 6 indexe les entrées existantes après vérification de la restauration. [Guide et retour arrière](docs/version-0.6.md).

## 0.5.0, développement

- FT-08 ajoute les couches et le sommeil persistant. Une couche mixte compte une fois et alimente les deux sous-totaux.
- Les durées tiennent compte de minuit et des changements d’heure. Les séances terminées peuvent être saisies dans un créneau antérieur libre.
- Le schéma 5 indexe le journal par profil et date. La mise à niveau depuis les schémas 1 à 4 vérifie la restauration avant migration.

## 0.4.0, développement

- FT-07 ajoute la tétée avec segments par sein, les biberons et le tire-lait. Les volumes bus au biberon et exprimés sont séparés.
- Le journal et le bilan par profil distinguent le jour civil local des dernières 24 heures. Les changements de côté et les fins de séance vérifient la révision.
- Le schéma 4 ajoute les soins et les segments après sauvegarde et restauration vérifiée des schémas 1 à 3.

## 0.3.0, développement

- FT-06 ajoute la saisie des pressions systolique et diastolique avec pouls et note facultatifs.
- L’historique paginé retourne les mesures du profil et deux séries temporelles alignées en mmHg.
- Passage des schémas 1 et 2 au schéma SQLite 3 avec copie et restauration vérifiée. Voir le [guide d’essai](docs/version-0.3.md).

## 0.2.0, développement

- FT-04 ajoute le début, la fin, la durée et les intervalles des contractions, avec moyenne et taille de l’échantillon.
- FT-05 ajoute les séances de mouvements, les horodatages individuels et l’annulation du dernier mouvement.
- Les cinq actions bilingues comprennent un historique paginé par profil et type. Les écritures des séances acceptent les reprises identiques.
- Le schéma SQLite 2 conserve les profils. La migration vérifie une restauration avant de modifier la base. Voir le [guide](docs/version-0.2.md).

## 0.1.0, développement

- FT-01 : entrée unique configurée depuis l’interface, textes FR et EN, chargement, déchargement et rechargement.
- FT-02 : base SQLite propre à Family Tracker, schéma 1, écritures sérialisées hors de la boucle événementielle, refus explicite des bases inconnues ou endommagées.
- FT-03 : création, liste, renommage et archivage des profils. Identifiants UUID et statuts conservés au redémarrage.
- Tests synthétiques et CI Linux fixés sur HA 2026.10.4 et Python 3.14.2.
- Aucun événement médical, capteur, tableau de bord, export, migration ni déploiement. FT-04 et suivants restent hors portée.
