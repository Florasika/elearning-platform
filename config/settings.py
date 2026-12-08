import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

from django.core.exceptions import ImproperlyConfigured

# En production : définir DJANGO_SECRET_KEY, DJANGO_DEBUG=0 et DJANGO_ALLOWED_HOSTS
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "dev-only-insecure-key"
    else:
        # Mieux vaut ne pas démarrer que tourner avec une clé connue de tous.
        raise ImproperlyConfigured("DJANGO_SECRET_KEY est obligatoire quand DJANGO_DEBUG=0.")

# Mettre DJANGO_BEHIND_PROXY=1 si l'hébergeur place un proxy HTTPS devant l'appli (cas courant).
BEHIND_PROXY = os.environ.get("DJANGO_BEHIND_PROXY", "0") == "1"
ALLOWED_HOSTS = [h for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h]
CSRF_TRUSTED_ORIGINS = [o for o in os.environ.get("DJANGO_CSRF_ORIGINS", "").split(",") if o]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "learning",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "learning.middleware.SplitSessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "learning.middleware.SecurityHeadersMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "learning.context.site",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
# Pour PostgreSQL gratuit en ligne : installer dj-database-url et lire DATABASE_URL ici.

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
     "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "fr"
TIME_ZONE = "Africa/Lome"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"

# ---------------------------------------------------------------------------
# Sécurité : HTTPS, cookies, en-têtes, anti force brute
# ---------------------------------------------------------------------------
if BEHIND_PROXY:
    # Le proxy de l'hébergeur termine le HTTPS et indique le protocole d'origine.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SECURE_SSL_REDIRECT = not DEBUG
# HSTS : on démarre court (1 h). Une fois le HTTPS validé, passer à 31536000 (1 an) via l'environnement.
SECURE_HSTS_SECONDS = 0 if DEBUG else int(os.environ.get("DJANGO_HSTS_SECONDS", "3600"))
SECURE_HSTS_INCLUDE_SUBDOMAINS = os.environ.get("DJANGO_HSTS_SUBDOMAINS", "0") == "1"
# "same-origin" (défaut Django) empêche YouTube de recevoir l'origine du site et peut bloquer ses
# lecteurs intégrés. Cette valeur n'envoie que le domaine, jamais le chemin.
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

# Cookie de session : illisible par JavaScript, jamais envoyé depuis un autre site en POST, HTTPS seulement
# en production. Le préfixe __Host- oblige le navigateur à n'accepter le cookie que sur ce domaine, en HTTPS.
SESSION_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 60 * 60 * 24 * 7  # 7 jours, puis reconnexion
SESSION_COOKIE_NAME = "sessionid" if DEBUG else "__Host-sessionid"
ADMIN_SESSION_COOKIE_NAME = "admin_sessionid" if DEBUG else "__Host-admin-sessionid"

CSRF_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_NAME = "csrftoken" if DEBUG else "__Host-csrftoken"

# Anti force brute : N échecs de connexion par (adresse IP, identifiant) sur la période (en secondes).
LOGIN_MAX_FAILURES = 5
LOGIN_FAILURE_WINDOW = 15 * 60
SIGNUP_MAX_PER_HOUR = 5

# Le compteur doit être partagé entre les processus du serveur : cache en base en production
# (créer la table une fois avec `python manage.py createcachetable`).
if DEBUG:
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
else:
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.db.DatabaseCache",
                          "LOCATION": "django_cache"}}

# Règle commerciale : les N premiers cours de chaque sujet sont gratuits.
FREE_COURSES_PER_SUBJECT = 2
# Nombre de places par défaut d'une cohorte.
DEFAULT_COHORT_CAPACITY = 15
# Lien d'invitation Discord (à remplir).
DISCORD_INVITE_URL = os.environ.get("DISCORD_INVITE_URL", "")
# Contact pour débloquer un cours payant (paiement manuel au début).
CONTACT_PAYMENT = os.environ.get("CONTACT_PAYMENT", "Écris-moi sur Discord pour débloquer ce cours.")

COURSE_PRICE_XOF = int(os.environ.get("COURSE_PRICE_XOF", "5000"))
FEDAPAY_SECRET_KEY = os.environ.get("FEDAPAY_SECRET_KEY", "")
FEDAPAY_ENV = os.environ.get("FEDAPAY_ENV", "sandbox")
SITE_URL = os.environ.get("SITE_URL", "http://127.0.0.1:8000")
MAX_NOTEBOOK_BYTES = 2 * 1024 * 1024
SUBMISSIONS_MAX_PER_HOUR = 20

SITE_NAME = "Elearning"
COOKIE_CONSENT_NAME = "cookie_choice"
COOKIE_CONSENT_MAX_AGE = 60 * 60 * 24 * 182
ADMIN_URL = os.environ.get("DJANGO_ADMIN_URL", "admin/")
PASSWORD_RESET_TIMEOUT = 60 * 60
PASSWORD_RESET_MAX_PER_HOUR = 5
FEATURED_SUBJECTS = ["python", "sql", "excel", "linux"]
FEATURED_COUNT = 4
if os.environ.get("EMAIL_HOST"):
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = os.environ["EMAIL_HOST"]
    EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
    EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
    EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
    EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "1") == "1"
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "Elearning <no-reply@localhost>")

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
LANGUAGES = [("fr", "Français"), ("en", "English"), ("es", "Español"), ("pt", "Português")]
LOCALE_PATHS = [BASE_DIR / "locale"]
MIDDLEWARE += ["learning.middleware.UserLanguageMiddleware"]

#admin username: Admin, MP: ADMIN1234567890
#client username: flora; MP: Flora@1234

# Cours payants (prix en euros)
FREE_COURSES_PER_SUBJECT = 2
COURSE_PRICES_EUR = {3: "9.00", 4: "12.00", 5: "15.00"}
COURSE_PRICE_DEFAULT_EUR = "15.00"

# PayPal : tant que ces deux valeurs sont vides, le bouton « Payer » n'apparaît pas.
PAYPAL_CLIENT_ID = os.environ.get("PAYPAL_CLIENT_ID", "")
PAYPAL_CLIENT_SECRET = os.environ.get("PAYPAL_CLIENT_SECRET", "")
PAYPAL_ENV = os.environ.get("PAYPAL_ENV", "sandbox")  # "sandbox" pour tester, "live" en vrai