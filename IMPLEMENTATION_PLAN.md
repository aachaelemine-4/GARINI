# Plan d'implémentation — MVP GARINI

## Principe

Le créneau de concours est d'environ 90 minutes. Il est irréaliste de garantir que toute la plateforme complète sera construite, testée et déployée dans ce temps si rien n'est préparé. Préparer à l'avance le dépôt, les comptes, variables, schéma, design, et un squelette testable.

## Priorité 0 — avant le concours

- Créer dépôt GitHub privé.
- Créer projet Supabase et vérifier la connexion PostgreSQL.
- Créer service Render ou préparer ses paramètres.
- Configurer Google OAuth (URL callback et secrets).
- Tester les comptes et autorisations.
- Tester Azure Speech séparément en français et arabe; décider si on l'utilise.
- Préparer illustrations, logo/mascotte et composants UI.
- Installer les dépendances et verrouiller les versions.
- Préparer les migrations de base et une base de test.
- Mettre les spécifications dans le dépôt.
- Préparer `.env.example` et `.gitignore`.

## Priorité 1 — MVP indispensable

1. Initialisation Django et configuration.
2. Modèle utilisateur personnalisé et migrations.
3. Authentification parent/enfant et permissions.
4. Création du profil enfant.
5. Création/liste/détail des tâches.
6. Espace enfant et consultation des tâches.
7. Upload privé des supports.
8. Enregistrement audio côté navigateur.
9. Gestion de l'état de tentative (même si le fournisseur IA n'est pas encore activé).
10. Tableau de bord parent basique.
11. Tests d'accès croisé entre parents/enfants.

## Priorité 2 — après le cœur fonctionnel

- Intégration du fournisseur de prononciation validé.
- Historique des tentatives et analyse.
- Notifications internes.
- Récompenses et jeu serpent.
- Audio généré.
- Détection indicative de sortie de page.

## Proposition de répartition des 90 minutes

À utiliser uniquement si le squelette et les comptes sont déjà prêts :
- 10 min : vérifier environnement, base et migrations;
- 15 min : auth et permissions;
- 20 min : tâches parent et stockage;
- 15 min : espace enfant et enregistrement;
- 10 min : branchement IA si déjà testé et configuré;
- 10 min : jeu/récompense ou notifications selon priorité;
- 10 min : tests rapides, déploiement et vérification.

Cette répartition est indicative. En cas de retard, réduire le périmètre plutôt que sacrifier la sécurité ou inventer une fonctionnalité.

## Stratégie de repli

Si l'analyse IA ne peut pas être intégrée :
- conserver l'enregistrement et l'historique;
- afficher un statut « analyse indisponible »;
- permettre au parent de consulter/écouter la tentative si autorisé;
- ne pas afficher de faux score.

Si le jeu ne peut pas être terminé :
- afficher la progression et le statut de récompense sans jeu factice.

Si le déploiement échoue :
- conserver un build local fonctionnel et documenter précisément l'erreur.

## Exécution autonome

Appliquer le mandat AGENTS.md : push après chaque lot testé, migrations Supabase progressives, déploiement Render final uniquement. Les prérequis manquants sont des tâches à réaliser, pas des motifs pour interrompre tout le développement.
