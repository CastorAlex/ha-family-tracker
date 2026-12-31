# Famille 0.7.0 | FT-10

## Installation sur une instance d’essai

Utiliser exclusivement des profils fictifs. Conserver une copie de l’intégration et de la base 0.6 hors ligne, instance arrêtée. Installer le dossier `custom_components/family_tracker` complet sous le répertoire de configuration, redémarrer et configurer Family Tracker si nécessaire. Conserver l’entrée existante lors d’une mise à jour.

1. Copier uniquement `custom_components/family_tracker/family-tracker.js` dans `www/family-tracker/family-tracker.js` sous le répertoire de configuration. Créer ces dossiers au besoin avant le redémarrage. Les fichiers sous www peuvent être lus sans authentification. Ne jamais y copier une base, des données ou une sauvegarde.
2. En mode avancé, ouvrir Paramètres > Tableaux de bord > menu > Ressources. Ajouter une seule fois le module JavaScript `/local/family-tracker/family-tracker.js?v=0.7.0`. Recharger l’application. Si les ressources sont gérées en YAML, enregistrer cette URL comme module dans la liste de ressources gérée par l’instance.
3. Créer un **nouveau** tableau de bord vide Famille, réservé aux administrateurs. Dans son éditeur de configuration brute uniquement, utiliser ce contenu.

```yaml
title: Famille
views:
  - title: Famille
    path: famille
    type: panel
    cards:
      - type: custom:family-tracker-card
```

Sur une vue vide, la configuration minimale d’une carte manuelle est `type: custom:family-tracker-card`. Le module utilise la langue et le thème du client. Le français est sélectionné pour les langues fr, l’anglais dans les autres cas.

## Essai manuel sur deux appareils

1. Connecter deux comptes administrateurs différents sur l’instance de test. Choisir le français et le thème clair sur A, l’anglais et le thème sombre sur B. Créer deux profils de démonstration avec +. Sélectionner un profil différent sur chaque appareil. Vérifier que les activités restent séparées. Les actions de la version 0.1 restent disponibles pour renommer et archiver.
2. Dans Bébé, démarrer une tétée à gauche, changer de côté puis sélectionner le même profil sur B. Attendre le rafraîchissement ou utiliser la flèche circulaire. Terminer sur B et vérifier un seul boire. Démarrer un sommeil, recharger, choisir à nouveau le profil et comparer le temps écoulé avant de terminer. Les durées partent des heures serveur et avancent entre deux lectures.
3. Ajouter un biberon en précisant le lait et les ml, une couche mixte et une séance de tire-lait. Vérifier les totaux sur 24 h, une seule couche et la séparation du lait exprimé et bu. Essayer une valeur invalide. Dans Santé, vérifier la pression, une contraction et une séance de mouvements avec annulation du dernier mouvement.
4. Ajouter une saisie passée. Dans Historique, filtrer par type et période puis parcourir plus de dix entrées. Ouvrir la même correction sur A et B, enregistrer sur A puis vérifier le refus sur B. Relire avant de corriger. Annuler une suppression, puis la confirmer et comparer les bilans sur 7, 14 et 30 jours. Les graphiques décrivent les saisies sans interprétation médicale.
5. Couper le réseau, vérifier l’avertissement puis rétablir la connexion. En cas de réponse perdue, réessayer dans la même carte pour réutiliser le même identifiant. Ne pas recharger pendant cette reprise. Après fermeture de la carte, consulter l’historique avant toute nouvelle saisie.
6. Vérifier les libellés, le focus au clavier et la saisie à une main sur petit écran. Avec un compte ordinaire, vérifier que l’appel direct à `family_tracker.dashboard` avec `profile_id` est refusé. L’accès aux données dépend des contrôles serveur de chaque action.

## Fonctionnement et limites

La carte utilise la connexion WebSocket authentifiée de Home Assistant et les réponses aux actions. Aucun service externe, aucune entité de santé. Les profils et requêtes en attente restent en mémoire sur chaque client. Éviter les traces détaillées de transport et les automatisations qui conserveraient les réponses. Les administrateurs partagent les profils. La sélection locale ne constitue pas une restriction d’accès.

Bébé et Santé relisent les données environ toutes les six secondes lorsque la carte est visible et disponible. Actualiser manuellement les bilans et l’historique après modification ailleurs. Les champs de date utilisent le fuseau de l’appareil. Pour les essais, le régler comme Home Assistant et éviter l’heure locale ambiguë du changement d’heure. La carte ne propose pas le choix entre les deux occurrences. Les [actions 0.6](version-0.6.md) acceptent des heures avec décalage explicite.

## Vérifications reproductibles

La CI Ubuntu 24.04 utilise Python 3.14.2, Home Assistant 2026.10.4 et les dépendances de requirements-test.txt pour Ruff et pytest. Dans un environnement séparé avec Playwright 1.56.0, installer Chromium avec `python -m playwright install chromium` sous Linux, puis lancer `python tests/browser_check.py .tools` depuis le dépôt avec le dossier .tools créé. Sous Windows le test utilise Edge et nécessite les données de fuseaux horaires tzdata. Les aperçus fictifs mobile-fr.png, mobile-en.png et desktop.png restent locaux.

Deux contextes de navigateur partagent un stockage SQLite temporaire réel avec un transport simulé. Les tests Home Assistant contrôlent séparément les actions serveur. L’application Companion, Safari iOS et deux téléphones physiques restent à essayer. La validation complète de sécurité et de restauration en production relève de FT-11.

## Retour arrière

Retirer uniquement le nouveau tableau Famille et sa ressource, puis la copie du module dans www. Arrêter l’instance de test, conserver la base actuelle et remettre le dossier d’intégration 0.6.0. Le schéma reste inchangé depuis 0.6. Redémarrer, recharger les clients et vérifier profils et historique. Ne pas restaurer une ancienne base pour un simple retrait de la carte, car cela ferait perdre les nouvelles entrées.
