# Architecture technique de GARINI

## 1. Architecture retenue

Monolithe Django modulaire :

```text
Navigateur parent / enfant
        |
        | HTTPS
        v
Django (Render)
  - URLs / vues
  - templates HTML
  - CSS / JavaScript
  - authentification et permissions
  - services métier
  - traitement des événements
        |
        +--------------------> Supabase PostgreSQL
        |                       - utilisateurs
        |                       - tâches
        |                       - tentatives
        |                       - paramètres
        |                       - récompenses
        |                       - notifications
        |
        +--------------------> Supabase Storage privé
        |                       - PDF
        |                       - photos
        |                       - audio
        |
        +--------------------> Fournisseur Speech IA (à confirmer)
                                - analyse de récitation
                                - éventuellement synthèse vocale
```

## 2. Responsabilités

### Django
Django est le backend principal. Il gère :
- sessions et authentification;
- permissions;
- validation;
- règles métier;
- accès aux données via ORM;
- génération des pages;
- orchestration des appels IA;
- notifications internes;
- accès sécurisé aux fichiers.

### Supabase
Utiliser Supabase comme :
- base PostgreSQL relationnelle;
- stockage de fichiers privé (Storage), si retenu.

Ne pas utiliser Supabase Auth dans la première version : l'authentification est gérée par Django. Supabase n'est pas une base NoSQL dans ce projet.

### Render
Héberge l'application Django. Les secrets sont configurés dans les variables d'environnement du service Render, pas dans le dépôt Git.

## 3. Structure Django suggérée

Une structure possible, à adapter à l'état réel du dépôt :

```text
GARINI/
  manage.py
  config/
    settings.py
    urls.py
    wsgi.py
  accounts/
    models.py
    views.py
    forms.py
    services.py
    permissions.py
  children/
    models.py
    views.py
    services.py
  tasks/
    models.py
    views.py
    forms.py
    services.py
  recitations/
    models.py
    views.py
    services.py
    providers/
      base.py
      azure_speech.py
  rewards/
    models.py
    services.py
  notifications/
    models.py
    services.py
  templates/
  static/
    css/
    js/
    images/
  tests/
```

Ne pas créer toutes ces applications si le dépôt existant justifie une structure plus simple. Conserver une séparation claire des responsabilités.

## 4. Connexion à Supabase PostgreSQL

- Utiliser une URL de connexion adaptée à l'environnement Render.
- Préférer le mode de connexion recommandé par Supabase pour les connexions persistantes de l'application; vérifier les exigences IPv4/IPv6 et le mode de pooling de l'offre utilisée.
- Configurer `CONN_MAX_AGE` raisonnablement si compatible avec le mode de connexion.
- Ne jamais exposer le mot de passe DB dans le frontend ou dans Git.
- Les migrations Django sont la source de vérité du schéma applicatif.
- Vérifier la stratégie de sauvegarde et de restauration avant mise en production.

## 5. Fichiers

Les documents, photos et audios ne doivent pas être stockés en blobs dans les tables PostgreSQL. Stocker les fichiers dans un bucket privé et conserver dans la base :
- le chemin/identifiant du fichier;
- le type MIME;
- la taille;
- le nom d'origine si nécessaire;
- la date de dépôt.

Les accès passent par Django, qui vérifie les permissions avant de fournir une URL signée courte durée ou un flux autorisé.

## 6. Pas de complexité prématurée

Pour la première version :
- pas de microservices;
- pas de Redis/Celery;
- pas d'API REST distincte;
- pas de frontend SPA;
- pas de WebSocket nécessaire.

Les traitements qui prennent du temps peuvent d'abord être déclenchés de manière synchrone avec une limite de durée et un état `PROCESSING`, si les tests montrent que c'est acceptable. Si l'analyse audio dépasse les limites de requête ou bloque l'expérience, proposer une file de tâches hébergée; ne pas ajouter une infrastructure sans validation.
