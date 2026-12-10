# Modèle de données initial — GARINI

Le modèle est relationnel PostgreSQL. Les noms ci-dessous sont des noms logiques; Codex peut les adapter aux conventions Django (`User`, `Task`, etc.) tout en conservant les relations et contraintes.

## 1. `users` — utilisateur personnalisé Django

Champs :
- `id` : clé primaire.
- `username` : unique; identifiant de connexion, notamment pour l'enfant.
- `email` : nullable pour l'enfant; généralement présent pour le parent.
- `password` : hash Django uniquement, jamais un mot de passe en clair.
- `first_name` : facultatif.
- `role` : `PARENT` ou `CHILD`.
- `parent_id` : FK nullable vers `users.id`; renseigné uniquement pour un enfant.
- `is_active`, `is_staff`, `is_superuser` : champs Django appropriés.
- `date_joined`, `last_login`.

Contraintes :
- Un parent n'a pas de `parent_id`.
- Un enfant a exactement un `parent_id`.
- Un parent peut avoir plusieurs enfants.
- Le rôle ne doit jamais être modifiable par un formulaire non autorisé.
- Utiliser `AUTH_USER_MODEL` et créer le modèle utilisateur personnalisé avant les premières migrations métier.

## 2. `tasks`

- `id`
- `child_id` : FK vers l'enfant.
- `created_by_id` : FK vers le parent créateur.
- `title`
- `description` : consignes.
- `lesson_text` : texte de référence facultatif pour l'analyse.
- `due_at` : date/heure limite, nullable si aucune échéance.
- `completion_mode` : `MANUAL`, `SCORE`, `PARENT`.
- `min_score` : nullable, valeur de 0 à 100 si le mode score est utilisé.
- `status` : `TODO`, `IN_PROGRESS`, `WAITING_PARENT`, `COMPLETED`.
- `completed_at` : nullable.
- `created_at`, `updated_at`, `archived_at` : nullable.

Fichiers : éviter une colonne par type si la tâche peut recevoir plusieurs pièces jointes. Préférer une table `task_assets` (ci-dessous). Si la première version impose un seul fichier par type, l'architecture doit rester extensible.

## 3. `task_assets`

- `id`
- `task_id` : FK.
- `asset_type` : `PHOTO`, `PDF`, `PARENT_AUDIO`, `GENERATED_AUDIO`, éventuellement `OTHER`.
- `storage_path`
- `original_filename`
- `mime_type`
- `size_bytes`
- `created_at`

Les fichiers restent dans un bucket privé. Vérifier taille, type réel et extension; ne pas faire confiance au seul MIME envoyé par le navigateur.

## 4. `recitation_attempts`

- `id`
- `task_id` : FK.
- `attempt_number`
- `status` : `PENDING`, `PROCESSING`, `SUCCESS`, `FAILED`.
- `reference_text_snapshot` : texte de référence au moment de la tentative.
- `transcript` : texte reconnu, nullable.
- `score` : nullable, 0 à 100.
- `accuracy_score`, `completeness_score`, `fluency_score` : nullable.
- `errors` : JSONB nullable.
- `missing_words` : JSONB nullable.
- `feedback` : texte nullable.
- `provider` : identifiant du moteur réellement utilisé.
- `audio_path` : nullable; supprimer ou expirer l'audio brut selon la politique de conservation décidée.
- `failure_code` / `failure_message_safe` : facultatifs, sans secret ni donnée technique exposée.
- `created_at`, `processed_at`.

Contraintes :
- `UNIQUE(task_id, attempt_number)`.
- Plusieurs tentatives autorisées pour une tâche.
- Score dans l'intervalle 0–100.
- Ne pas fabriquer un score si le fournisseur échoue.

## 5. `child_settings`

Une ligne par enfant :
- `id`
- `child_id` : FK unique.
- `game_tasks_required` : nombre de tâches terminées avant récompense.
- `game_duration_minutes`
- `exit_threshold_seconds`
- `notifications_enabled`
- `notify_exit`
- `notify_task_completed`
- `created_at`, `updated_at`.

Valeurs raisonnables et limites doivent être validées côté serveur. Les réglages sont modifiables uniquement par le parent propriétaire.

## 6. `game_rewards`

- `id`
- `child_id` : FK.
- `duration_seconds`
- `granted_at`
- `expires_at`
- `started_at` : nullable.
- `consumed_at` : nullable.
- `status` : par exemple `AVAILABLE`, `STARTED`, `CONSUMED`, `EXPIRED`.

Une récompense ne doit être utilisée qu'une fois. Le serveur, pas le navigateur, décide de sa validité.

## 7. `game_reward_tasks`

- `id`
- `reward_id` : FK.
- `task_id` : FK.
- `UNIQUE(reward_id, task_id)`.
- Une tâche ne doit contribuer qu'une seule fois à une récompense si telle est la règle métier choisie. Ajouter une contrainte unique sur `task_id` si cette règle est confirmée et si les récompenses ne peuvent jamais réutiliser une tâche.

## 8. `notification_logs`

- `id`
- `parent_id` : FK.
- `child_id` : FK.
- `event_type` : `CHILD_LEFT_PAGE`, `TASK_COMPLETED`, éventuellement `RECITATION_READY`.
- `event_key` : unique, clé d'idempotence.
- `status` : `PENDING`, `SENT`, `FAILED`.
- `attempts`
- `created_at`, `sent_at`
- `last_error_safe`.

Les notifications sont internes à l'application. Pas de WhatsApp, SMS ou e-mail dans le périmètre initial.

## 9. Index et contraintes recommandés

- `users.username` unique.
- `tasks(child_id, status)`.
- `tasks(child_id, due_at)`.
- `tasks(created_by_id, created_at)`.
- `recitation_attempts(task_id, created_at)`.
- `notification_logs(parent_id, status, created_at)`.
- `game_rewards(child_id, status, expires_at)`.
- Contraintes CHECK pour les scores et durées.
- Clés étrangères avec stratégie de suppression explicite.

## 10. Transactions

Utiliser `transaction.atomic()` pour :
- créer une récompense et lier les tâches qui l'ont débloquée;
- incrémenter/attribuer le numéro d'une tentative;
- marquer une récompense comme consommée;
- créer l'événement de notification et sa clé d'idempotence.

Ne pas supprimer en cascade un historique utile sans décision métier claire. Préférer archivage/désactivation pour les tâches et comptes.
