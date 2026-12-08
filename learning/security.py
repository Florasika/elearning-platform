"""Limitation des tentatives (connexion, inscription) et signaux associés."""
import hashlib

from django.conf import settings
from django.contrib.auth.signals import user_logged_in, user_login_failed
from django.core.cache import cache
from django.dispatch import receiver


def client_ip(request):
    """Adresse du client.

    Derrière un seul proxy de confiance (DJANGO_BEHIND_PROXY=1), c'est la dernière entrée de
    X-Forwarded-For, celle que le proxy ajoute lui-même. Les entrées précédentes peuvent être
    falsifiées par le visiteur, on ne s'en sert pas.
    """
    if settings.BEHIND_PROXY:
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            return forwarded.split(",")[-1].strip()
    return request.META.get("REMOTE_ADDR", "inconnue")


def _key(scope, ident):
    # Haché : les identifiants ne sont pas stockés en clair dans le cache.
    return f"rl:{scope}:{hashlib.sha256(ident.lower().encode()).hexdigest()}"


def hits(scope, ident):
    return cache.get(_key(scope, ident), 0)


def add_hit(scope, ident, window):
    key = _key(scope, ident)
    cache.add(key, 0, window)
    try:
        cache.incr(key)
    except ValueError:  # la clé a expiré entre-temps
        cache.set(key, 1, window)


def clear(scope, ident):
    cache.delete(_key(scope, ident))


def login_ident(request, username):
    return f"{client_ip(request)}|{username}"


def login_locked(request, username):
    return hits("login", login_ident(request, username)) >= settings.LOGIN_MAX_FAILURES


@receiver(user_login_failed)
def _count_failure(sender, credentials, request=None, **kwargs):
    if request is not None:
        add_hit("login", login_ident(request, credentials.get("username", "")),
                settings.LOGIN_FAILURE_WINDOW)


@receiver(user_logged_in)
def _reset_failures(sender, request, user, **kwargs):
    if request is not None:
        clear("login", login_ident(request, user.get_username()))
