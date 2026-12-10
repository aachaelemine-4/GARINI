# GARINI — dossier de préparation pour Codex

Ce dossier contient les spécifications fonctionnelles, techniques, de sécurité, de design et de déploiement du projet **GARINI**. Il sert de référence à Codex pendant la réalisation.

## Décision importante

**Commence après un audit bref, sans attendre une validation systématique.** Applique le mandat prioritaire dans `AGENTS.md`.

## Documents à lire dans cet ordre

1. `AGENTS.md` — règles impératives pour Codex.
2. `PROJECT_BRIEF.md` — vision, utilisateurs et périmètre.
3. `ARCHITECTURE.md` — architecture technique retenue.
4. `DATABASE.md` — modèle relationnel et contraintes.
5. `BUSINESS_RULES.md` — comportements attendus.
6. `BACKGROUND_JOBS.md` — traitements en arrière-plan et événements.
7. `SECURITY.md` — sécurité et confidentialité.
8. `DESIGN_SYSTEM.md` — identité visuelle et UX.
9. `PAGES_AND_WORKFLOWS.md` — pages, parcours et navigation.
10. `AI_SPEECH.md` — analyse de récitation, Azure envisagé mais non confirmé.
11. `GITHUB_CODEX_RENDER.md` — GitHub, branches, Codex et Render.
12. `IMPLEMENTATION_PLAN.md` — ordre de réalisation et priorités.
13. `.env.example` — noms des variables, sans valeurs secrètes.

## À propos des décisions non confirmées

- Les récitations doivent être prises en charge en **arabe et en français**. La qualité de l'analyse doit être testée séparément dans chaque langue.
- **Azure AI Speech est une piste à tester, pas un choix définitif.** Ne code pas une dépendance irréversible à Azure avant validation.
- Les notifications sont **internes à l'application** dans le périmètre initial. Pas d'intégration WhatsApp.
- Le parent se connecte avec Google OAuth via Django; l'enfant utilise un identifiant et un mot de passe créés par le parent.
- Le projet est un monolithe Django avec templates HTML/CSS/JavaScript, Supabase PostgreSQL et Supabase Storage privé, hébergé sur Render.
- Une seule activité ludique est prévue au départ : un jeu de serpent avec questions de calcul.

## Ce qui n'est pas demandé

- Pas de WeWeb.
- Pas de React, Next.js ou architecture microservices.
- Pas de chatbot général.
- Pas d'intégration WhatsApp.
- Pas de faux score IA si le service d'analyse échoue.
- Pas de migration destructive sans approbation explicite; déploiement final selon le mandat AGENTS.md.
