# Journal des versions

## 0.1.0, développement

- FT-01 : entrée unique configurée depuis l’interface, textes FR et EN, chargement, déchargement et rechargement.
- FT-02 : base SQLite propre à Family Tracker, schéma 1, écritures sérialisées hors de la boucle événementielle, refus explicite des bases inconnues ou endommagées.
- FT-03 : création, liste, renommage et archivage des profils. Identifiants UUID et statuts conservés au redémarrage.
- Tests synthétiques et CI Linux fixés sur HA 2026.10.4 et Python 3.14.2.
- Aucun événement médical, capteur, tableau de bord, export, migration ni déploiement. FT-04 et suivants restent hors portée.
