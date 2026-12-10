# Checklist avant de confier GARINI à Codex

## Dépôt
- [ ] Dépôt GitHub créé et privé.
- [ ] `main` est propre.
- [ ] `AGENTS.md` et les spécifications sont à la racine.
- [ ] `.gitignore` présent.
- [ ] `.env` absent du dépôt.
- [ ] `.env.example` ne contient aucun secret.

## Comptes et services
- [ ] Projet Supabase créé.
- [ ] Connexion PostgreSQL testée.
- [ ] Bucket Storage privé créé si utilisé.
- [ ] Projet Render prêt.
- [ ] Google OAuth configuré et callback vérifié.
- [ ] Azure Speech testé en français.
- [ ] Azure Speech testé en arabe.
- [ ] Décision finale sur le fournisseur Speech prise.

## Design
- [ ] Logo/nom GARINI validé.
- [ ] Direction visuelle validée.
- [ ] Illustration landing disponible.
- [ ] Mascotte/enfant UI disponible.
- [ ] Couleurs et polices validées.

## Contrôles à chaque lot autonome
- [ ] Lui indiquer le document et l'étape concernée.
- [ ] Lui demander de ne modifier que le périmètre demandé.
- [ ] Exiger les tests et le résumé des changements.
- [ ] Vérifier le diff.
- [ ] Ne pas autoriser de migration destructive; déployer selon le mandat AGENTS.md.
