from django.conf import settings
from django.utils.cache import patch_cache_control

# Tout vient du site lui-même, sauf les vidéos YouTube (domaine sans cookies publicitaires).
CSP = "; ".join([
    "default-src 'self'",
    "img-src 'self' data:",
    "frame-src https://www.youtube-nocookie.com",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
])


class SecurityHeadersMiddleware:
    """Ajoute les en-têtes de sécurité que Django n'envoie pas tout seul."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        # L'admin Django utilise des scripts et styles en ligne : on ne lui applique pas la CSP.
        if not request.path.startswith("/" + settings.ADMIN_URL):
            response.setdefault("Content-Security-Policy", CSP)
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        # Une page vue connecté ne doit pas rester dans le cache d'un proxy partagé.
        if getattr(request, "user", None) is not None and request.user.is_authenticated:
            patch_cache_control(response, private=True)
        return response


class UserLanguageMiddleware:
    """Active la langue choisie dans Mon espace > Préférences (français pour les visiteurs)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        from django.utils import translation
        code = "fr"
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            profile = getattr(user, "profile", None)
            if profile and profile.language in dict(settings.LANGUAGES):
                code = profile.language
        translation.activate(code)
        request.LANGUAGE_CODE = code
        try:
            response = self.get_response(request)
        finally:
            translation.deactivate()
        response.headers.setdefault("Content-Language", code)
        return response
