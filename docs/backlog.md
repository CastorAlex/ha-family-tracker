# Backlog et critères d’acceptation

| Version | Ticket | Livrable et test d’acceptation |
|---|---|---|
| 0.1 | FT-01 | Charger, décharger et recharger l’intégration depuis l’interface en français et en anglais. Refuser une seconde entrée. Vérifier en CI sur une version HA explicitement fixée. |
| 0.1 | FT-02 | Initialiser la base dédiée dans un répertoire temporaire de test. Rouvrir sans perte. Simuler une erreur d’écriture et un schéma inconnu sans écrasement. |
| 0.1 | FT-03 | Créer deux profils fictifs, renommer puis archiver le premier. Après redémarrage, leurs identifiants et statuts sont conservés. |
| 0.2 | FT-04 | Démarrer à 10 h, terminer à 10 h 00 min 45 s, redémarrer à 10 h 05 min. Afficher 45 s et 5 min. Deux démarrages concurrents produisent une seule séance ouverte. |
| 0.2 | FT-05 | Enregistrer trois mouvements, annuler le dernier et retrouver deux horodatages après redémarrage. |
| 0.3 | FT-06 | Enregistrer deux mesures de pression identiques à des heures distinctes, avec et sans pouls. Vérifier la séparation des profils. |
| 0.4 | FT-07 | Changer de côté pendant une tétée et terminer sur un second appareil. Compter un boire. Exclure le lait exprimé du total bu. |
| 0.5 | FT-08 | Une couche mixte crée une seule entrée. Une sieste de 23 h 30 à 0 h 30 ajoute 30 minutes à chaque jour hors changement d’heure. |
| 0.6 | FT-09 | Corriger puis supprimer un événement. Vérifier les agrégats et rejeter une correction concurrente périmée. Tester les deux changements d’heure. |
| 0.7 | FT-10 | Valider le tableau de bord sur deux téléphones, chronomètre après réouverture, panne réseau explicite et reprise sans doublon. |
| 1.0 | FT-11 | Contrôler les accès directs et indirects. Restaurer une sauvegarde sur une autre instance et comparer les données. Vérifier l’export et le retour à la version précédente avec sa base compatible. |
| 1.0.x | FT-12 | Choisir le français ou l’anglais sur la carte et vérifier les termes pédiatriques québécois sur mobile. |
| 1.0.x | FT-13 | Renommer, archiver, réactiver et supprimer définitivement un profil depuis la carte. |

Tous les essais utilisent des données fictives jusqu’à validation des accès et de la restauration. Reporter le déploiement si ces essais échouent.
