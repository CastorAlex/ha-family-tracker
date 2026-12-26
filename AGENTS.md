# Consignes de développement

- Lire README.md et docs/ avant chaque changement. Travailler par ticket, dans une branche dédiée, avec demande de fusion. Aucune modification de la production.
- Placer le code dans custom_components/family_tracker et les tests dans tests. Respecter les conventions Home Assistant de la version ciblée. Préférer ses API publiques. Fournir les traductions françaises et anglaises et les descriptions des actions dans l’éditeur visuel.
- Ne jamais modifier Recorder. Isoler la persistance et exécuter les accès disque hors de la boucle événementielle. Paramétrer les requêtes. Sérialiser les écritures et libérer les ressources au déchargement.
- Utiliser uniquement des données synthétiques. Ne jamais inclure dans Git, les journaux, les diagnostics ou la CI de données de santé, identifiants personnels, sauvegardes, secrets ou jetons. Ne pas exporter de mesures vers des services tiers.
- Tester les erreurs et les redémarrages. Ajouter un test de non-régression pour chaque correction. Exécuter pytest et les contrôles de style configurés. Indiquer ce qui a été exécuté, ignoré ou bloqué et les versions testées. Mettre à jour la documentation.
- Avant une migration, sauvegarder et tester la restauration. Refuser un schéma plus récent que le code. Ne jamais recréer silencieusement une base endommagée. Conserver les données lors du retrait de l’intégration.
- Ne jamais générer d’avis médical ou d’alerte de diagnostic. Utiliser des libellés simples en français québécois. Éviter tout tiret cadratin.
