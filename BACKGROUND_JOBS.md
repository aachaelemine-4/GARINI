# Événements et traitements en arrière-plan

## Objectif

Documenter ce qui doit se produire sans action manuelle constante du parent. La première version doit rester simple : pas de Redis/Celery obligatoire. Utiliser des tâches déclenchées par les requêtes et des vérifications périodiques uniquement si elles sont réellement nécessaires.

## 1. Analyse d'une récitation

Déclencheur : l'enfant envoie un enregistrement.

Séquence :
1. Django vérifie la session, le rôle et l'accès à la tâche.
2. Le fichier audio est validé (taille, type, durée si possible).
3. L'audio est stocké dans le bucket privé ou transmis de manière sécurisée au fournisseur.
4. Django crée une ligne `recitation_attempts` en `PENDING`.
5. L'état passe à `PROCESSING`.
6. Le fournisseur Speech est appelé avec le texte de référence et la langue.
7. Django normalise la réponse : transcription, score, mots omis/incorrects, métriques disponibles.
8. L'état passe à `SUCCESS`; ou `FAILED` si l'appel échoue.
9. L'espace enfant affiche le résultat; l'espace parent conserve l'historique.
10. Si la règle de complétion est `SCORE`, le serveur évalue le seuil.

Ne pas laisser le navigateur envoyer ou modifier le score final.

Si le traitement est trop long pour une requête HTTP, proposer un mécanisme de tâche asynchrone après validation (par exemple une file gérée). Ne pas ajouter Celery/Redis sans vérifier le besoin et le temps disponible.

## 2. Audio généré

Fonction facultative :
- extraire ou utiliser le texte de leçon disponible;
- envoyer le texte au service de synthèse vocale configuré;
- stocker le résultat dans Storage privé;
- enregistrer une pièce jointe `GENERATED_AUDIO`;
- afficher un bouton lecture.

Si le texte vient d'une image ou d'un PDF, l'OCR/extraction est un sous-projet distinct. Ne pas promettre une génération automatique depuis tout document tant que l'extraction n'est pas implémentée et testée.

## 3. Notifications internes

Lorsqu'un événement admissible se produit :
1. vérifier les paramètres de l'enfant;
2. créer un `notification_logs` avec une clé unique;
3. afficher la notification dans l'espace parent;
4. marquer comme lue si un champ de lecture est ajouté au modèle;
5. éviter les doublons grâce à la clé d'idempotence.

Une notification interne n'exige pas un service externe. Pour l'actualisation, commencer avec une actualisation périodique légère ou au rechargement; ne pas introduire de WebSocket au départ.

## 4. Détection de sortie de page

- JavaScript observe `visibilitychange` et `blur`.
- Le navigateur transmet un événement au serveur avec un identifiant de session et l'heure.
- Le serveur applique le seuil configuré et une période de grâce.
- Le retour de visibilité annule l'événement en attente.
- Les signaux doivent être dédupliqués.
- Un heartbeat peut aider à diagnostiquer l'activité, mais l'absence de heartbeat ne prouve pas que l'enfant a quitté la page.
- Le navigateur ne permet pas de surveiller les autres applications de l'appareil.

## 5. Expiration des récompenses

Une récompense expirée ne peut plus être démarrée.
- Vérifier `expires_at` au démarrage du jeu et pendant la session.
- La validation doit être faite côté serveur.
- En première version, l'expiration peut être vérifiée lors des requêtes pertinentes; un cron périodique n'est pas obligatoire.

## 6. Journalisation

Enregistrer les états utiles :
- début/fin d'analyse;
- résultat ou échec;
- envoi de notification;
- consommation/expiration de récompense.

Ne pas journaliser :
- mots de passe;
- clés API;
- cookies/session IDs;
- URL signées complètes;
- audio brut ou données personnelles non nécessaires.
