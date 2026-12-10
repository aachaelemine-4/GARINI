# GitHub, Codex et Render — workflow de travail

## 1. GitHub

Le dépôt GitHub est la source de vérité du code.

Recommandations :
- dépôt privé pendant le développement;
- branche `main` protégée autant que possible;
- branche de travail, par exemple `feature/garini-mvp`;
- commits petits et explicites;
- pull request avant fusion dans `main`;
- ne jamais pousser `.env`, mots de passe, clés ou données d'enfants.

Exemple de séquence locale :

```bash
git status
git add <fichiers-validés>
git commit -m "feat: add parent task workflow"
git push -u origin feature/garini-mvp
```

Après validation de la pull request, fusionner vers `main`.

## 2. Fichiers à garder dans le dépôt

- `AGENTS.md`
- `README.md`
- documents de spécification `.md`
- `.env.example`
- `.gitignore`
- `requirements.txt` ou fichier de dépendances choisi
- migrations Django.

Exemple `.gitignore` :

```gitignore
.env
.env.*
!.env.example
__pycache__/
*.py[cod]
db.sqlite3
media/
staticfiles/
.venv/
venv/
.idea/
.vscode/
.DS_Store
```

Adapter selon les fichiers réellement nécessaires. Ne pas ignorer les fichiers statiques source utilisés par le projet.

## 3. Utilisation de Codex

1. Connecter Codex au dépôt GitHub voulu.
2. Lui donner accès uniquement au dépôt nécessaire.
3. Ajouter ce dossier de spécifications au dépôt, à la racine.
4. Demander à Codex de lire `AGENTS.md` et les documents avant toute tâche.
5. Commencer par un audit et un plan courts, puis exécuter le mandat.
6. Faire travailler Codex par étapes courtes.
7. Exiger les tests et un résumé des fichiers modifiés.
8. Examiner les diffs avant de fusionner.
9. Ne pas lui fournir les secrets dans les prompts ou les fichiers suivis par Git.

Prompt initial suggéré :

> Lis `AGENTS.md` et tous les documents de spécification. Inspecte le dépôt avant modification. Fais un rapport sur l'état actuel, les écarts, les décisions ouvertes et un plan MVP ordonné. Puis exécute immédiatement le mandat prioritaire AGENTS.md.

## 4. Render

Render héberge l'application Django. Le déploiement peut être déclenché depuis le dépôt GitHub selon la configuration Render.

Avant production :
- configurer le service web Python;
- définir la commande de build;
- définir la commande de démarrage Gunicorn;
- configurer les variables d'environnement;
- configurer le domaine et HTTPS;
- vérifier `ALLOWED_HOSTS` et `CSRF_TRUSTED_ORIGINS`;
- exécuter les migrations de manière contrôlée;
- collecter les fichiers statiques avec la configuration Django adaptée;
- vérifier les logs et la page déployée.

Ne pas supposer que le déploiement a réussi uniquement parce qu'une commande s'est terminée. Vérifier l'état Render et ouvrir l'application.

Guide officiel Django sur Render :
https://render.com/docs/deploy-django

## 5. Secrets Render

Configurer les secrets dans l'interface de gestion des variables d'environnement Render :
- `DJANGO_SECRET_KEY`
- `DATABASE_URL`
- identifiants OAuth Google;
- clés du stockage privé si utilisées;
- clé Speech uniquement si fournisseur confirmé.

Ne pas inscrire les valeurs dans GitHub, `README.md`, `AGENTS.md` ou `.env.example`.

## 6. Contrôle humain

L'utilisatrice garde le contrôle sur :
- fusion dans `main`;
- secrets et accès OAuth;
- modifications du schéma DB sensibles;
- migrations destructives;
- suppression de données;
- déploiement production.

Le mandat AGENTS.md autorise la fusion finale, les migrations non destructives et le déploiement final de GARINI; les autres opérations sensibles nécessitent confirmation.
