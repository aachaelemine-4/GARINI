# Règles métier — GARINI

## 1. Comptes et accès

- Le parent crée le compte enfant.
- L'enfant se connecte avec un identifiant et un mot de passe.
- Un enfant ne voit que ses propres tâches, supports, tentatives, résultats et récompenses.
- Un parent ne voit que les enfants qui lui sont rattachés.
- Toute vérification d'appartenance est faite côté serveur sur chaque requête sensible.

## 2. Cycle de vie d'une tâche

États proposés :
- `TODO` : créée, pas encore commencée.
- `IN_PROGRESS` : l'enfant a commencé.
- `WAITING_PARENT` : l'enfant a soumis son travail et une validation parent est requise.
- `COMPLETED` : tâche validée selon le mode choisi.

Modes de validation :
- `MANUAL` : l'enfant marque la tâche comme terminée; le parent peut confirmer selon le parcours retenu.
- `SCORE` : la tâche est considérée terminée si une analyse réussie atteint `min_score`; les règles exactes de tentative doivent être visibles au parent.
- `PARENT` : l'enfant soumet, puis le parent valide.

La date de retard est calculée :
- tâche en retard si `due_at` est passé et la tâche n'est pas terminée;
- ne pas stocker un état `LATE` comme vérité indépendante si cela peut être dérivé.

Les transitions doivent être contrôlées côté serveur. Ne pas accepter qu'un enfant envoie directement `status=COMPLETED` si le mode choisi exige une validation parent ou un score.

## 3. Tentatives de récitation

- Une tâche peut avoir plusieurs tentatives.
- Chaque tentative garde un instantané du texte de référence utilisé.
- L'analyse retourne un résultat ou un état d'échec explicite.
- L'historique doit rester consultable par le parent.
- Le résultat est indicatif et ne constitue pas une évaluation scolaire officielle.
- Ne pas écraser une tentative précédente lorsqu'une nouvelle est créée.

## 4. Récompense de jeu

- Le parent définit le nombre de tâches requises et la durée de jeu.
- Le serveur détermine quelles tâches sont éligibles.
- Une tâche ne doit pas compter plusieurs fois pour débloquer plusieurs récompenses, sauf décision explicite ultérieure.
- Une récompense a une durée limitée et est consommable une seule fois.
- Le navigateur ne peut pas prolonger la durée ou créer une récompense.
- Le serveur valide l'heure de début et l'expiration.

## 5. Jeu

Jeu initial : serpent mathématique.
- L'enfant dirige un serpent.
- Une question de calcul est affichée.
- Plusieurs réponses apparaissent; le serpent doit récupérer la bonne réponse.
- Les questions deviennent progressivement plus difficiles.
- La durée maximale provient de la récompense validée par le serveur.
- Les questions et mouvements peuvent être générés en JavaScript côté navigateur; aucune table de questions n'est nécessaire au départ.
- Le serveur enregistre la session/récompense consommée et sa durée réelle si le suivi est activé.
- Le jeu doit être utilisable sur ordinateur et écran tactile.

## 6. Sortie de page / activité

Le navigateur peut détecter des signaux comme `visibilitychange` et `blur`, mais ne peut pas savoir de manière fiable si l'enfant a ouvert une autre application ou si la connexion a simplement été perdue.

Règle :
- un signal isolé ne déclenche pas immédiatement une alerte;
- appliquer `exit_threshold_seconds`;
- vérifier le retour/activité avant de créer l'événement;
- ignorer les pertes réseau sans signal fiable;
- limiter les notifications répétées;
- utiliser une clé d'idempotence par événement;
- expliquer clairement au parent que la détection est indicative et dépend du navigateur.

Ne pas prétendre surveiller l'appareil entier ou les autres applications.

## 7. Notifications internes

Événements initiaux :
- enfant quitte la page de travail au-delà du seuil configuré;
- tâche terminée ou soumise, selon le mode de validation.

Paramètres :
- notifications activées/désactivées;
- notification de sortie;
- notification de tâche terminée.

Destinataire : parent uniquement. Notifications affichées dans l'espace parent. Pas d'intégration WhatsApp dans la première version.

## 8. Échecs

- Si le service IA ne répond pas : tentative `FAILED`, message clair et possibilité de réessayer.
- Si l'upload échoue : conserver le formulaire et expliquer l'erreur; ne pas créer une pièce jointe fantôme.
- Si la notification échoue : enregistrer l'échec, éviter les doublons et permettre une nouvelle tentative contrôlée.
- Si le réseau tombe : ne pas déduire automatiquement que l'enfant a quitté la page.
