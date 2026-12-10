# Pages et parcours — GARINI

## 1. Pages publiques

### Landing page `/`
- récit mère-enfant;
- présentation de la solution;
- fonctionnalités;
- CTA connexion/inscription parent;
- footer.

### Connexion parent
- connexion Google OAuth;
- gestion des erreurs OAuth;
- redirection vers le tableau de bord parent.

### Connexion enfant
- identifiant + mot de passe;
- interface simple adaptée à l'enfant;
- aucune adresse e-mail requise.

## 2. Espace parent

### Tableau de bord
- sélection de l'enfant si plusieurs enfants;
- nombre de tâches à faire/terminées/en retard;
- progression récente;
- dernières tentatives de récitation;
- notifications internes;
- raccourci créer une tâche.

### Gestion des enfants
- liste des enfants;
- création d'un compte enfant;
- modification des informations autorisées;
- réinitialisation du mot de passe enfant;
- accès au profil et à la progression.

### Tâches
- liste avec recherche, filtres et pagination;
- création/modification/archivage;
- détail de tâche;
- statut, date limite et mode de validation;
- supports et audio.

Formulaire de création :
- titre;
- description/consigne;
- texte de référence facultatif;
- date limite;
- photo;
- PDF;
- audio du parent;
- mode de validation;
- score minimum si mode SCORE.

### Détail d'une tâche
- consigne;
- fichiers;
- statut;
- tentatives;
- résultats;
- action parent si validation requise.

### Récitations
- historique par enfant/tâche;
- transcription si disponible;
- score et métriques réellement retournés;
- mots omis/incorrects si le fournisseur les fournit;
- message indiquant que le score est indicatif.

### Paramètres enfant
- nombre de tâches avant déblocage du jeu;
- durée du jeu;
- seuil de sortie de page;
- notifications activées;
- notification de sortie;
- notification de tâche terminée.

## 3. Espace enfant

### Tableau de bord
- message d'accueil;
- mascotte;
- tâches à faire;
- progression;
- récompense/jeu si débloqué.

### Détail d'une tâche
- titre et consignes;
- photo/PDF;
- audio parent et audio généré s'il existe;
- bouton démarrer/continuer;
- action de soumission adaptée au mode de validation.

### Récitation
- texte de référence si autorisé;
- autorisation microphone;
- enregistrement/arrêt/écoute;
- envoi;
- état d'analyse;
- résultat ou message d'échec et possibilité de réessayer.

### Résultat
- résultat indicatif;
- éléments corrects;
- mots à retravailler si disponibles;
- encouragement non culpabilisant;
- prochaine action claire.

### Jeu
- serpent mathématique;
- durée restante provenant de la récompense serveur;
- écran de fin;
- impossibilité de relancer une récompense déjà consommée.

## 4. Parcours principal parent

1. Le parent arrive sur la landing page.
2. Il se connecte avec Google.
3. Il crée le profil de son enfant.
4. Il crée une tâche et ajoute les supports.
5. Il définit la date limite et le mode de validation.
6. L'enfant réalise la tâche.
7. L'enfant écoute et enregistre sa récitation si demandé.
8. Le système analyse la récitation si le service est configuré.
9. Le parent consulte le résultat et valide si nécessaire.
10. Le parent suit la progression et reçoit les notifications internes activées.

## 5. Parcours principal enfant

1. L'enfant se connecte.
2. Il voit ses tâches.
3. Il ouvre une tâche.
4. Il consulte les documents et écoute l'audio.
5. Il enregistre sa récitation.
6. Il voit le résultat ou un état d'analyse.
7. Il termine la tâche selon le mode de validation.
8. Lorsqu'il atteint le nombre de tâches défini, une récompense de jeu peut être disponible.

## 6. Navigation et protection

- Toute route parent est protégée par rôle parent.
- Toute route enfant est protégée par rôle enfant.
- Les URLs ne constituent pas une autorisation.
- Les pages de détail doivent filtrer les objets par propriétaire.
- Prévoir pagination pour les listes; ne pas charger toutes les tâches/tentatives d'un enfant d'un seul coup.
