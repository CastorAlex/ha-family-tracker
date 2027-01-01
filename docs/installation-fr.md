# Family Tracker 1.0.0 | Installation privée sur Yellow

Cible de test Home Assistant Core 2026.10.4, Python 3.14.2, schéma SQLite 6. Commencer en laboratoire avec deux comptes et des profils fictifs. [Recette obligatoire avant décision](recette.md). Le dépôt et les artefacts restent privés.

## Installer ou mettre à jour

1. Sur un poste de confiance, choisir une exécution verte de Tests dans GitHub Actions sur le commit voulu de main. Télécharger l’artefact family-tracker-1.0.0 et décompresser l’enveloppe. Comparer `Get-FileHash .\family-tracker-1.0.0.zip` à l’empreinte SHA-256 du journal package et du fichier .sha256. Sous Linux, utiliser `sha256sum -c family-tracker-1.0.0.zip.sha256`. Une divergence interdit l’installation. Le contrôle suppose le dépôt et l’exécution fiables. Aucun jeton GitHub sur HA. Reconstruction depuis le dépôt avec `python build_release.py`.
2. Avant mise à jour, sauvegarder comme ci-dessous et tester la copie. Pour une ancienne version sans bouton, arrêter Core, conserver le répertoire de données intégral avec ses fichiers SQLite annexes et une copie du code et du JS. Tester la réouverture sur une copie isolée. Depuis 0.7, aucune migration. Les versions plus anciennes gardent leur sauvegarde avant migration. **Rupture avec 0.7**. Retirer les anciens appels de services des scripts, boutons, automatisations et outils de développement. La carte 1.0 utilise exclusivement une route POST privée. Ne pas utiliser une ancienne carte en parallèle.
3. Décompresser le ZIP vérifié hors HA. Sur un réseau privé, utiliser par exemple le partage Samba de configuration HA OS avec accès restreint. Remplacer uniquement le dossier de code `/config/custom_components/family_tracker` par son équivalent du ZIP. Ne jamais remplacer `/config/family_tracker` qui contient la base. Copier uniquement family-tracker.js sous `/config/www/family-tracker/family-tracker.js`. Le JS est public et ne contient aucune donnée. Ne jamais y déposer de fichier utilisateur. Désactiver le partage après transfert.
4. Redémarrer Core. Ajouter Family Tracker dans Paramètres > Appareils et services ou conserver l’entrée existante. Vérifier la version 1.0.0 dans le manifeste et le chargement sans erreur. Dans le menu Ressources des tableaux de bord en mode avancé, ajouter ou modifier l’unique module JavaScript `/local/family-tracker/family-tracker.js?v=1.0.0`. Fermer puis rouvrir les clients et vider le cache du frontend si nécessaire.
5. Créer un **nouveau** tableau vide Famille. Utiliser uniquement dans son éditeur brut la configuration ci-dessous. Garder la visibilité administrateur par défaut. Si des membres sont ajoutés, permettre l’affichage du tableau et limiter la visibilité de la vue aux comptes concernés. Cette visibilité ne donne aucun droit côté serveur.

```yaml
title: Famille
views:
  - title: Famille
    path: famille
    type: panel
    cards:
      - type: custom:family-tracker-card
```

## Droits et utilisation

## Gestion des profils

Dans la roue dentée à côté du sélecteur, un administrateur peut créer, renommer ou archiver un profil actif. Terminer d’abord les activités en cours. L’archivage masque le profil du tableau de bord pour tout le foyer. Ouvrir **Profils archivés** pour le réactiver sans perte, même si aucun profil actif ne reste. Sur un autre appareil, utiliser **Actualiser**.

Pour supprimer un profil archivé, vérifier son nom, la date d’archivage et le nombre d’activités. En cas de doute entre deux profils, réactiver le profil et vérifier son historique. Le téléchargement facultatif crée une sauvegarde vérifiée de **tous les profils** sur le serveur puis demande au navigateur de télécharger une copie non chiffrée. Utiliser un appareil chiffré sans synchronisation et vérifier le fichier avant de rouvrir la confirmation. Saisir le nom exact puis choisir **Supprimer définitivement**. Le profil, son historique, ses notes et ses réponses de reprise disparaissent de la base active. Aucun retour arrière dans la carte. Les copies et exports existants restent intacts. En cas de coupure, vérifier la liste avant de reprendre.

## Accès

Dans Configurer sur l’intégration, sélectionner uniquement les comptes actifs qui peuvent lire, saisir, corriger et supprimer les entrées de **tous les profils du foyer**, y compris l’historique archivé via API. Vide signifie administrateurs seuls. Aucun cloisonnement entre membres. Retirer un membre et vérifier le refus dès l’appel suivant. Les copies déjà vues et les requêtes en cours ne sont pas révocables. L’administration des profils, les sauvegardes et le CSV sont réservés aux administrateurs. Refuser l’usage si ces droits partagés sont trop larges.

Sélection explicite par client, séances partagées. En cas de réponse perdue, réessayer dans la même carte. Après fermeture, relire l’historique avant de ressaisir. Les heures saisies sont celles de l’appareil, régler le même fuseau que HA. Les heures locales manquantes ou répétées sont refusées. Les corrections d’une autre valeur conservent l’heure inchangée.

## Copie privée et restauration

- Administrateur, utiliser Sauvegarder la base au choix du profil ou dans Historique. Attendre « Copie vérifiée ». Chaque clic crée une copie complète distincte sous `/config/family_tracker/family_tracker.sqlite3.v6-*.bak`. Isoler la dernière par date. Si le résultat est incertain, recommencer et conserver seulement une copie confirmée. Les copies contiennent les réponses de reprise, même après suppression. Prévoir de l’espace et une rotation. Ne pas supposer l’inclusion dans une sauvegarde HA.
- Transférer la copie sur un disque amovible local chiffré et déverrouillé (par exemple BitLocker To Go), hors cloud et synchronisation. Comparer les empreintes SHA-256 source et destination, démonter et garder la clé de récupération séparément. La base et les .bak sur le Yellow restent en clair. Restreindre accès physique, extensions, partages et sauvegardes système.
- Depuis la racine du ZIP extrait sur un poste isolé avec Python 3.14, placer la copie sous le nom copie.bak à côté du dossier custom_components et exécuter la commande suivante. Elle exige un dossier cible inexistant, contrôle schéma, index, intégrité, relations et toutes les lignes. Une erreur interdit toute utilisation du résultat.

```sh
python -I custom_components/family_tracker/restore.py copie.bak restauration
```

- Sur une instance isolée arrêtée sans dossier de données, copier le nouveau dossier sous le nom family_tracker dans config. Démarrer et comparer profils, historiques, séances ouvertes et totaux au même instant. Ne jamais restaurer sur la base active. Pour revenir à 0.7 depuis 1.0, arrêter Core, conserver une copie vérifiée, remettre le code et le JS de 0.7 ainsi que son URL versionnée, garder la base compatible et restreindre le tableau aux administrateurs. La 0.7 réintroduit les services et leurs traces. Pour un ancien schéma, utiliser la copie et le code correspondants dans un emplacement vierge.

## Export

Dans Historique, choisir Exporter, début inclus et fin exclue selon le début de l’événement. Pour les archives, revenir au choix de profil puis exporter le profil archivé. Les filtres de page ne limitent pas le CSV. Tous les enfants des séances retenues sont inclus. UTC, heure locale avec décalage, unités dans les en-têtes, identifiants et révisions. Importer en UTF-8, virgule, champs texte sans conversion de formules. Les caractères de contrôle sont échappés et les préfixes à risque protégés. Utiliser un navigateur sur un poste chiffré sans synchronisation automatique des téléchargements. Vérifier la présence du fichier même après confirmation du lancement. Aucune sauvegarde de restauration ne peut être remplacée par cet export.
