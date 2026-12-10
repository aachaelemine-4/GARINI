# Mandat d'exécution prioritaire — GARINI

Le nom officiel est GARINI (identifiant technique `garini`). Ce mandat remplace les anciennes consignes d'attente systématique, y compris dans les autres documents. Les spécifications fonctionnelles, visuelles, techniques et de sécurité restent obligatoires.

- Lire intégralement les spécifications et inspecter le dossier local. Faire un audit et un plan très courts, puis commencer immédiatement les étapes non bloquées. La demande de lancement vaut autorisation de développer, créer les ressources gratuites dédiées à GARINI, appliquer les migrations non destructives sur cette nouvelle base, effectuer les commits et push progressifs et déployer la version finale sur Render après les contrôles. Ne pas attendre une validation à chaque étape ordinaire.
- Utiliser en priorité les plugins GitHub, Supabase et Render déjà connectés; vérifier les comptes, les permissions et les ressources cibles. GitHub attendu : `aachaelemine-4`. Ne pas utiliser un compte tiers. Si le plugin ne permet pas une opération, utiliser un outil local autorisé et fonctionnel; ne pas contourner le sandbox. Demander seulement l'action minimale indispensable si un accès manque. Continuer les autres tâches indépendantes.
- Créer ou réutiliser uniquement le dépôt privé GARINI et le projet Supabase dédié GARINI, après vérification de leur identité. Ne pas modifier d'autres projets. Utiliser le plan gratuit si disponible; demander accord avant tout coût. Si plusieurs organisations ou espaces sont possibles et que la cible est ambiguë, demander une confirmation ciblée.
- Créer réellement le schéma PostgreSQL Supabase par les migrations Django versionnées, après définition du modèle utilisateur personnalisé. Les migrations Django sont la source de vérité : ne pas créer en parallèle les mêmes tables via SQL/MCP. Vérifier connexion TLS, tables, contraintes, index et isolation des accès; ne pas exposer les tables métier via les API publiques Supabase (désactiver leur exposition ou appliquer des droits/RLS adaptés). Créer le bucket privé des supports et audios. Django gère l'authentification, pas Supabase Auth.
- Développer localement par lots fonctionnels courts selon IMPLEMENTATION_PLAN.md. Après chaque lot cohérent et testé : vérifier le diff, sélectionner les fichiers sans secrets, créer un commit explicite et pousser sur `feature/garini-mvp`. Ne jamais attendre la fin pour tout pousser. Vérifier le SHA distant et conserver la correspondance avec le code local. Ne pas simuler un push si le plugin ne sait pas transférer les fichiers locaux. Pas de force push. Préparer une pull request finale et fusionner dans main seulement si les contrôles réussissent et les protections du dépôt l'autorisent; le mandat autorise cette fusion finale pour GARINI.
- Désactiver ou éviter le déploiement automatique pendant les lots. Après réalisation des fonctionnalités obligatoires et réussite des tests, configurer le service web Django GARINI sur Render, les secrets via les mécanismes sécurisés, Gunicorn, collectstatic, migrations contrôlées, HTTPS et les paramètres de sécurité. Déployer le commit final validé. Vérifier le statut, les logs, l'URL publique et les parcours essentiels. Ne pas annoncer un succès sans preuve. Si une fonctionnalité obligatoire reste bloquée, demander avant de publier une version réduite.
- Ne jamais demander de coller des secrets dans le chat, ni les afficher ou les committer. Google OAuth et Speech peuvent nécessiter une configuration externe par la propriétaire. Azure reste non confirmé; ne pas inventer de scores, ni transmettre de vrais audios d'enfants pour les tests. Utiliser des données fictives. Demander accord avant un fournisseur non validé, une dépense, une migration destructive, une suppression de données ou une modification majeure des spécifications.
- Travailler rapidement : regrouper les vérifications, limiter les messages aux résultats utiles, ne pas répéter le plan, privilégier les tâches indépendantes et les tests ciblés puis la suite complète finale. Ne pas sacrifier les tests, la sécurité ou le design pour gagner du temps. Ne pas promettre un délai garanti.
- Rapport final : fonctionnalités réellement livrées, tests et résultats, liens GitHub et Render, projet Supabase, commits poussés, limites et opérations restantes. Aucun secret.

---

# Instructions pour Codex — GARINI

## Règle numéro 1 : comprendre avant de modifier

Avant toute intervention :
1. Lis intégralement les fichiers de spécification du dossier.
2. Inspecte le dépôt et décris brièvement son état actuel.
3. Compare le code existant aux spécifications.
4. Liste les décisions non résolues et les risques.
5. Propose un plan par étapes avec les fichiers qui seront créés/modifiés.
6. Commence immédiatement selon le mandat d'exécution prioritaire.

Ne prétends jamais qu'une fonctionnalité est terminée si elle n'a pas été exécutée et testée.

## Stack autorisée

- Python + Django.
- Django Templates, HTML, CSS et JavaScript vanilla.
- Supabase comme PostgreSQL et, si nécessaire, Supabase Storage privé.
- Render pour héberger Django.
- Django ORM pour accéder à PostgreSQL.
- Django authentication avec un modèle utilisateur personnalisé.
- Google OAuth pour les comptes parent, à intégrer avec une bibliothèque Django adaptée (par exemple django-allauth) après validation de la configuration OAuth.
- Enfant : identifiant + mot de passe, sans obligation d'adresse e-mail.
- Azure AI Speech est une option à évaluer pour la récitation; ne pas la rendre obligatoire avant validation.

Ne pas introduire React, Next.js, WeWeb, microservices, Redis, Celery ou une API REST séparée sans demande et justification validée.

## Principes de développement

- Code modulaire : séparer modèles, vues, formulaires, services, permissions et templates.
- Ne pas concentrer toute la logique dans `views.py`.
- Utiliser des noms explicites et cohérents.
- Garder les règles métier côté serveur.
- Valider les données côté serveur même si le navigateur les valide déjà.
- Utiliser Django ORM et des requêtes optimisées.
- Ajouter des migrations versionnées.
- Ajouter des tests ciblés pour les permissions, les transitions d'état, les récompenses et les notifications.
- Prévoir des états de chargement, erreur, vide et succès dans l'interface.
- Rendre les pages responsive et accessibles au clavier.
- Utiliser des transactions pour les opérations qui doivent être atomiques.
- Prévoir des logs utiles, sans enregistrer de secrets ni de données audio sensibles inutilement.

## Sécurité non négociable

- Ne jamais mettre de clé secrète, mot de passe, token ou clé Supabase privilégiée dans le code frontend ou dans Git.
- Ne jamais committer `.env`.
- Vérifier côté serveur que le parent connecté possède bien l'enfant et la tâche demandés.
- Ne jamais faire confiance à un `child_id`, `parent_id`, rôle ou score envoyé par le navigateur.
- Les fichiers des enfants doivent rester privés.
- Les URL signées de fichiers doivent être de courte durée.
- Protéger les formulaires avec CSRF et les vues avec les permissions appropriées.
- Limiter et valider les téléversements.
- Ne pas exposer les erreurs techniques ou les secrets dans les réponses utilisateur.
- Utiliser HTTPS en production.
- Ne pas effectuer de migration destructive, suppression de données ou déploiement hors du mandat sans accord.

## Gestion du périmètre

Le concours impose une fenêtre de réalisation courte. Prioriser une version fiable et cohérente plutôt qu'une multitude de fonctionnalités incomplètes.

Périmètre initial :
- page publique de présentation;
- connexion parent et enfant;
- création et suivi des tâches;
- dépôt/consultation des supports de cours;
- enregistrement de récitation;
- analyse de récitation si le fournisseur est configuré et validé;
- tableau de bord parent;
- paramètres enfant;
- notifications internes;
- jeu de serpent mathématique avec récompense.

Pas d'intégration WhatsApp. Pas de chatbot général.

## Méthode de travail demandée

Pour chaque étape :
1. annoncer l'objectif;
2. lister les fichiers touchés;
3. implémenter uniquement cette étape;
4. exécuter les tests et commandes pertinentes;
5. rapporter les résultats réels;
6. signaler les éléments non testés;
7. continuer automatiquement les étapes autorisées par le mandat; demander uniquement les validations exceptionnelles prévues.

Ne pas remplacer silencieusement les choix des spécifications par des choix personnels. Si une adaptation est nécessaire, expliquer le problème et demander validation.
