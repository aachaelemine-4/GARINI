# GARINI — vision et périmètre fonctionnel

## 1. Idée fondatrice

GARINI est une plateforme de suivi des apprentissages à domicile. Le projet vient d'une situation réelle : une mère devait régulièrement demander à son enfant de réciter ses leçons. Elle a fini par enregistrer sa voix pour que l'enfant puisse écouter et répéter, mais elle avait encore du mal à retrouver facilement les leçons, suivre les progrès et savoir si le travail avait réellement été fait.

La plateforme doit transformer cette expérience en un parcours simple :
- le parent prépare et organise les tâches;
- l'enfant consulte ses tâches et apprend avec les supports fournis;
- l'enfant peut enregistrer sa récitation;
- le système fournit une analyse indicative lorsque le service IA est opérationnel;
- le parent suit les progrès depuis son espace.

La page d'accueil doit raconter cette histoire avec émotion et clarté avant de présenter la solution.

## 2. Utilisateurs et rôles

### Parent
- Se connecte principalement avec Google OAuth.
- Crée le compte de l'enfant.
- Peut gérer plusieurs enfants.
- Crée les tâches, fournit les supports et définit les consignes.
- Consulte les tentatives de récitation et les progrès.
- Configure les règles de récompense, les notifications et la surveillance de sortie de page.

### Enfant
- Dispose d'un compte créé par son parent.
- Se connecte avec un identifiant et un mot de passe; aucune adresse e-mail n'est requise.
- Consulte uniquement son propre espace et ses propres tâches.
- Écoute les audios, consulte les documents et enregistre ses récitations.
- Accède au jeu lorsque les conditions de récompense sont atteintes.

### Relation parent-enfant
- Un enfant est rattaché à un seul compte parent dans la première version.
- Un parent peut gérer plusieurs enfants.
- Si les deux parents souhaitent suivre l'enfant, ils peuvent partager le même compte parent dans cette première version; ne pas créer une gestion multi-parent/enfant maintenant.

## 3. Fonctionnalités de la première version

1. Landing page publique avec récit mère-enfant et présentation du produit.
2. Authentification parent par Google OAuth.
3. Authentification enfant par identifiant/mot de passe.
4. Création et gestion des profils enfants.
5. Création de tâches avec titre, consigne, date limite, texte de référence et pièces jointes.
6. Pièces jointes possibles : photo, PDF, audio enregistré par le parent.
7. Audio généré automatiquement à partir du texte ou du support, seulement si la fonctionnalité est validée et réalisable avec le service choisi.
8. Espace enfant avec tâches, supports, audio et progression.
9. Enregistrement de plusieurs tentatives de récitation.
10. Analyse indicative de la récitation et conservation de l'historique.
11. Tableau de bord parent.
12. Paramètres parentaux : seuil de tâches avant déblocage du jeu, durée du jeu, délai de sortie de page et types de notifications internes.
13. Notifications dans l'application, destinées au parent.
14. Un jeu : serpent mathématique.

## 4. Hors périmètre initial

- WhatsApp ou tout autre canal externe de notification.
- Chatbot éducatif général.
- Plusieurs jeux.
- Application mobile native.
- Architecture microservices.
- Interface React/SPA.
- Plusieurs parents liés au même enfant.
- Analyse IA présentée comme une note scolaire officielle.

## 5. Langues

Les leçons/récitations doivent pouvoir être en arabe et en français. L'interface peut être conçue pour évoluer vers une interface multilingue. Prévoir RTL pour les contenus et écrans arabes. Ne pas supposer qu'un moteur de reconnaissance donne une qualité identique en arabe et en français.

## 6. Principe de confiance

Un score de récitation est une estimation automatique. L'interface doit expliquer que le résultat peut être affecté par le bruit, le microphone, l'accent, la prononciation de l'enfant et les limites du modèle. Le parent garde le jugement final.
