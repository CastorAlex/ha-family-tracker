# Journal des versions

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
