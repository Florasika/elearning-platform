# Plateforme e-learning Data & Dev (MVP)

Site Django : sujets, cours, leçons (vidéo + texte), mini-projets, quiz, cohortes à places limitées.
Les 2 premiers cours de chaque sujet sont gratuits, les suivants se débloquent à la main.

## Lancer en local

```bash
python -m venv .venv && source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_pilot          # charge les 20 sujets + le sujet pilote Python
python manage.py createsuperuser     # ton compte admin
python manage.py runserver
```

Site : http://127.0.0.1:8000/ — Admin : http://127.0.0.1:8000/admin/

## Écrire du contenu

Tout se fait dans l'admin : Cours > ouvrir un cours > ajouter ses leçons (texte en Markdown, lien YouTube
non répertorié), ses projets, puis les questions du quiz dans « Questions ». Pour publier un nouveau sujet,
coche « publié » dans Sujets. Les leçons marquées « Contenu à rédiger » sont des emplacements.

## Débloquer un cours payant (paiement manuel)

Admin > **Unlocks** > Ajouter : choisis l'élève et le cours, note la référence du paiement.
La règle « 2 cours gratuits par sujet » se règle dans `config/settings.py` (`FREE_COURSES_PER_SUBJECT`).

## Cohortes et quota

Admin > **Cohorts** : choisis le sujet, le nombre de places (15 par défaut) et la date de début.
À l'inscription, le site refuse automatiquement au-delà du quota. Pour fermer une cohorte, passe son statut à « Fermée ».

## Variables d'environnement (production)

| Variable | Rôle |
| --- | --- |
| `DJANGO_SECRET_KEY` | clé secrète, obligatoire : le site refuse de démarrer sans elle quand `DJANGO_DEBUG=0` |
| `DJANGO_DEBUG` | `0` en production |
| `DJANGO_ALLOWED_HOSTS` | domaine(s) du site, séparés par des virgules |
| `DJANGO_CSRF_ORIGINS` | ex. `https://monsite.example` |
| `DJANGO_BEHIND_PROXY` | `1` si l'hébergeur met un proxy HTTPS devant l'appli (cas courant) |
| `DJANGO_HSTS_SECONDS` | 3600 par défaut ; passer à 31536000 une fois le HTTPS validé |
| `DISCORD_INVITE_URL` | lien d'invitation Discord |
| `CONTACT_PAYMENT` | message affiché sur un cours verrouillé |

## Sécurité de la connexion et cookies

- **Mots de passe** : 10 caractères minimum, refus des mots de passe courants ou proches de l'identifiant,
  stockage haché par Django. Changement possible via le nom d'utilisateur en haut à droite.
- **Force brute** : après 5 échecs sur un même identifiant depuis la même adresse, la connexion est bloquée
  15 minutes (même avec le bon mot de passe). Un échec ne dit jamais si c'est l'identifiant ou le mot de passe.
  L'inscription est limitée à 5 comptes par heure et par adresse. En production, lancer une fois
  `python manage.py createcachetable` pour que le compteur soit partagé entre les processus.
- **Cookies** : deux seulement, tous deux strictement nécessaires au fonctionnement.
  `sessionid` (connexion, 7 jours) et `csrftoken` (protège les formulaires). Ils sont `HttpOnly` (illisibles par
  JavaScript), `SameSite=Lax`, `Secure` en production, et préfixés `__Host-` (acceptés seulement sur ce domaine, en HTTPS).
  Aucun cookie de suivi ni de publicité. Les vidéos passent par `youtube-nocookie.com`.
  Un visiteur non connecté ne reçoit aucun cookie, hors page de connexion et d'inscription.
- **En-têtes** : politique CSP stricte (rien de tiers sauf la vidéo YouTube), pas d'intégration du site dans un
  autre (`frame-ancestors 'none'`), pages connectées jamais mises en cache par un proxy partagé.
- **HTTPS** : redirection automatique en production et HSTS démarré à 1 heure.
- Vérification : `DJANGO_DEBUG=0 DJANGO_SECRET_KEY=... python manage.py check --deploy`. Il reste deux
  avertissements volontaires (`HSTS_INCLUDE_SUBDOMAINS` et `HSTS_PRELOAD`) : à n'activer que si tous tes
  sous-domaines sont en HTTPS.
- Pas encore de « mot de passe oublié » : il faudrait demander l'email à l'inscription et configurer un envoi
  d'emails. En attendant, tu peux réinitialiser un mot de passe depuis l'admin.

## Avant de mettre en ligne

- Les offres d'hébergement gratuites changent : vérifie les conditions du moment (PythonAnywhere, Render…).
- SQLite convient pour tester. En ligne, prends une base PostgreSQL gratuite : le verrou qui protège le quota
  (`select_for_update`) n'agit que sur PostgreSQL. Avec SQLite et très peu d'inscrits, le risque est faible.
- Avec `DJANGO_DEBUG=0`, lance `python manage.py collectstatic` et sers les fichiers statiques
  (WhiteNoise : `pip install whitenoise` puis l'ajouter aux middlewares).
- Les liens YouTube non répertoriés peuvent être partagés : c'est l'option gratuite, pas une protection.
- Nettoie les sessions expirées de temps en temps : `python manage.py clearsessions`.

## Tests

```bash
python manage.py test
```

## Choix à confirmer

Le quota de 15 ne s'applique pour l'instant qu'aux **cohortes**. L'accès aux cours gratuits en autonomie
n'est pas limité (il demande seulement un compte).
