# Sécurité, confidentialité et protection des données

Les utilisateurs sont des enfants : appliquer une approche de minimisation des données et de contrôle parental.

## 1. Authentification

- Utiliser l'authentification Django.
- Modèle utilisateur personnalisé dès le début.
- Parent : Google OAuth via une bibliothèque Django maintenue et configurée correctement.
- Enfant : username + mot de passe créé par le parent.
- Stockage des mots de passe uniquement via les hashers Django.
- Cookies de session `Secure` et `HttpOnly` en production; `SameSite` approprié.
- Activer les protections Django contre CSRF et clickjacking.
- Limiter les tentatives de connexion et prévoir une politique de réinitialisation parentale.

## 2. Autorisation

Chaque vue et chaque service doit vérifier :
- utilisateur connecté;
- rôle attendu;
- parent propriétaire de l'enfant;
- enfant propriétaire de la tâche;
- accès autorisé à la pièce jointe ou tentative.

Ne jamais se fier aux identifiants envoyés par le navigateur. Charger l'objet dans le périmètre de l'utilisateur connecté, par exemple via une queryset filtrée par parent.

Les pages enfant ne doivent pas exposer les données des frères/sœurs ni les outils d'administration parent.

## 3. Secrets et configuration

Secrets à conserver dans les variables d'environnement Render :
- `DJANGO_SECRET_KEY`
- `DATABASE_URL` ou variables PostgreSQL
- clés Supabase serveur si nécessaires
- Google OAuth Client ID/Secret
- clé Azure Speech si le fournisseur est validé
- toute clé de service externe future.

Ne jamais :
- mettre les secrets dans HTML, JavaScript, CSS, dépôt Git ou captures d'écran;
- committer `.env`;
- utiliser une clé `service_role` dans le navigateur;
- afficher les secrets dans les logs.

Fournir `.env.example` avec des valeurs fictives ou vides uniquement.

## 4. Fichiers téléversés

- Bucket privé.
- Vérifier extension, MIME réel et taille maximale.
- Générer des noms de fichiers internes aléatoires; ne pas utiliser directement le nom de fichier comme chemin.
- Empêcher les chemins traversants (`../`).
- Ne pas servir directement des fichiers non fiables comme du HTML exécutable.
- Générer des URLs signées à courte durée après vérification de permission.
- Définir des limites de conservation et suppression des audios.
- Éviter de garder l'audio brut plus longtemps que nécessaire.

## 5. Base de données

- Connexion chiffrée en production.
- Compte DB avec privilèges minimaux lorsque la configuration le permet.
- Migrations versionnées.
- Sauvegardes et procédure de restauration vérifiées.
- Pas de requêtes SQL construites par concaténation de données utilisateur.
- Contraintes et validations côté serveur.

## 6. Web

- HTTPS obligatoire en production.
- `DEBUG=False`.
- `ALLOWED_HOSTS` strict.
- `CSRF_TRUSTED_ORIGINS` exact.
- `SECURE_SSL_REDIRECT=True` si la configuration Render le permet.
- HSTS après vérification du domaine et HTTPS.
- `X_FRAME_OPTIONS`, `SECURE_CONTENT_TYPE_NOSNIFF` et politique de cookies configurés.
- Dépendances maintenues et mises à jour.
- Protection contre XSS : échappement Django par défaut; ne pas marquer arbitrairement du contenu utilisateur comme `safe`.
- Validation des formulaires et limitation de débit sur login/upload/analyse.

## 7. Données des enfants

- Collecter le minimum nécessaire.
- Ne pas demander un e-mail à l'enfant.
- Ne pas afficher publiquement le nom complet ou les résultats.
- Ne pas partager les audios avec un tiers autre que le fournisseur strictement nécessaire et configuré.
- Informer le parent du recours à un service IA et de ses limites.
- Définir une durée de conservation/suppression des fichiers audio et des comptes.
- Ne pas utiliser les enregistrements pour entraîner un modèle sans consentement explicite et base légale appropriée.

## 8. Déploiement et opérations

- Ne pas copier des données de production dans les tests.
- Utiliser un environnement de test distinct si possible.
- Ne pas lancer de migrations destructives en production sans sauvegarde et approbation.
- Vérifier les logs Render après déploiement.
- Ne jamais annoncer un déploiement réussi sans vérifier le statut du service et la page réelle.
