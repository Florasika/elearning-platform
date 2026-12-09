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

## Projets corrigés automatiquement

Chaque projet peut avoir des règles (`Project.checks`, voir `learning/grading.py`). L'élève dépose un
notebook `.ipynb` ; il est lu comme du texte (jamais exécuté) : on vérifie les fonctions appelées et les
résultats enregistrés. Réussi = le projet suivant du cours s'ouvre. Sans règles, le rendu attend ta
validation : admin, table « Rendus », statut « Validé ». Les règles des projets Python des cours 1 et 2
sont dans `seed_pilot.py` (`PROJECT_SPECS`) ; relance `python manage.py seed_pilot` pour les appliquer.

## Paiement (PayPal, en euros)

Variables d'environnement : `PAYPAL_CLIENT_ID`, `PAYPAL_CLIENT_SECRET`, `PAYPAL_ENV` (`sandbox` puis `live`),
`SITE_URL`. Les prix par numéro de cours sont dans `COURSE_PRICES_EUR` (settings) ; un prix propre à un
cours se règle dans l'admin. Dans l'espace développeur PayPal, ajoute un webhook vers
`SITE_URL/paiement/webhook/` (événements CHECKOUT.ORDER.APPROVED et PAYMENT.CAPTURE.COMPLETED).
Sans identifiants, le site reste en déblocage manuel (table « Unlock » de l'admin).
Un cours n'est débloqué que si PayPal confirme la commande « COMPLETED », au bon montant, en euros.

## Parcours, Mon espace et leçons rédigées

- `/parcours/` : parcours conseillés (liste `PARCOURS` dans `learning/ui.py`), avec la progression de l'élève.
- `/mon-espace/` : reprendre la dernière leçon, avancement par sujet, projets validés ou en attente, cohortes, cours débloqués. Pas de points ni de classement.
- Une leçon a une durée, un niveau et des objectifs (un par ligne) à remplir dans l'admin. Ses titres `##` deviennent des sections numérotées ; la section « Essaie toi-même » est mise en valeur, et chaque bloc de code a un bouton « Copier » (`static/js/lesson.js`).
- Le contenu rédigé vit dans `learning/lessons_content.py` (modèle : Linux, cours 1). `python manage.py seed_pilot` ne remplit que les textes encore vides, il n'écrase jamais tes modifications.

## Interface, comptes et cookies

- Nom du site : `SITE_NAME` dans `config/settings.py` (« Elearning » pour l'instant).
- Barre du haut, pied de page et bandeau cookies sont dans `templates/base.html`. Les couleurs (thème clair et sombre) sont toutes dans `static/css/site.css`.
- Cookies : `cookie_choice` retient « tout accepter » ou « refuser les optionnels ». Sans accord, les vidéos YouTube ne se chargent pas (lien « Ouvrir sur YouTube » à la place).
- Les comptes d'administration ne peuvent pas se connecter sur le site des élèves, et inversement un compte d'élève n'ouvre pas l'admin. L'adresse de l'admin se change avec la variable `DJANGO_ADMIN_URL` (par exemple `gestion-k7x/`).
- Mot de passe oublié : en développement, l'e-mail s'affiche dans le terminal où tourne `runserver`. En production, définir `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` et `DEFAULT_FROM_EMAIL`, sinon personne ne reçoit le lien.
- Mon espace : tableau de bord, informations personnelles, sécurité, préférences (thème clair, sombre ou comme l'appareil). La déconnexion se fait depuis Mon espace, avec une fenêtre de confirmation.

## Photo de profil, langues, admin

- Photo : Mon espace > Informations personnelles (PNG/JPG/WebP, 2 Mo, recadrée 256×256). Fichiers dans `media/` ; en production, faire servir `MEDIA_ROOT` par le serveur web.
- Langues : fr, en, es, pt. Seule l'interface commune est traduite (menus, pied de page, cookies, Mon espace) ; les cours restent en français. Pour ajouter une phrase : l'ajouter dans `locale/<code>/LC_MESSAGES/django.po`, puis `python manage.py compilemessages` (nécessite gettext).
- Admin : tableau de bord (chiffres, inscriptions sur 14 jours, raccourcis) sur `/<DJANGO_ADMIN_URL>/`.

## Python en parcours

`python manage.py seed_pilot` (ou `seed_python_tracks`) range Python en tronc commun (cours 1-2), branche développeur (3-5) et branche data analyst (6-10, les anciens cours 1-5 déplacés sans perte). Chaque nouveau cours a 4 leçons, 5 mini-projets corrigés automatiquement et 5 questions de quiz. Le test `test_python_tracks` exécute la solution de référence de chaque projet pour garantir qu'il est réalisable.

## Paiement par pack, cohortes, notebook

- **Pack** : un seul paiement PayPal (carte Visa/Mastercard ou compte PayPal) débloque tous les cours payants d'un sujet. Prix par défaut 50 € ; modifiable par sujet dans l'admin (Sujets > prix du pack). Les anciens achats par cours restent valables.
- **Cohortes** : le site et l'admin affichent « 1 sur 15 inscrits ».
- **Notebook** : `python manage.py fetch_pyodide` (une fois) installe Python pour le navigateur dans `static/vendor/pyodide`. Les projets cochés « notebook dans la page » s'ouvrent alors avec un éditeur, sans fichier à télécharger.
- Seul l'admin crée ou modifie les cours, leçons, projets et quiz.
