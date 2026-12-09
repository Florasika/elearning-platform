from django.conf import settings
from django.utils.cache import patch_cache_control

# Tout vient du site lui-même, sauf les vidéos YouTube (domaine sans cookies publicitaires).
CSP = "; ".join([
    "default-src 'self'",
    # Pyodide (Python dans le navigateur) compile du WebAssembly ; rien d'autre n'est autorisé en plus.
    "script-src 'self' 'wasm-unsafe-eval'",
    "worker-src 'self'",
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


from django.contrib.sessions.middleware import SessionMiddleware  # noqa: E402


class SplitSessionMiddleware(SessionMiddleware):
    """Deux sessions indépendantes dans le même navigateur : une pour le site élève, une pour l'admin.

    Sans ça, il n'y a qu'un cookie de session : se connecter à l'admin déconnecte l'élève, et inversement.
    Ici l'admin a son propre cookie, donc on peut rester connecté aux deux en même temps."""

    @staticmethod
    def _cookie_name(request):
        if request.path.startswith("/" + settings.ADMIN_URL):
            return settings.ADMIN_SESSION_COOKIE_NAME
        return settings.SESSION_COOKIE_NAME

    def process_request(self, request):
        request.session = self.SessionStore(request.COOKIES.get(self._cookie_name(request)))

    def process_response(self, request, response):
        import time
        from django.contrib.sessions.backends.base import UpdateError
        from django.contrib.sessions.exceptions import SessionInterrupted
        from django.utils.cache import patch_vary_headers
        from django.utils.http import http_date

        name = self._cookie_name(request)
        try:
            accessed, modified, empty = request.session.accessed, request.session.modified, request.session.is_empty()
        except AttributeError:
            return response
        if name in request.COOKIES and empty:
            response.delete_cookie(name, path=settings.SESSION_COOKIE_PATH, domain=settings.SESSION_COOKIE_DOMAIN,
                                   samesite=settings.SESSION_COOKIE_SAMESITE)
            need_vary = True
        else:
            need_vary = accessed
            if (modified or settings.SESSION_SAVE_EVERY_REQUEST) and not empty:
                if request.session.get_expire_at_browser_close():
                    max_age = expires = None
                else:
                    max_age = request.session.get_expiry_age()
                    expires = http_date(time.time() + max_age)
                if response.status_code < 500:
                    try:
                        request.session.save()
                    except UpdateError:
                        raise SessionInterrupted("La session a été supprimée pendant la requête.")
                    response.set_cookie(name, request.session.session_key, max_age=max_age, expires=expires,
                                        domain=settings.SESSION_COOKIE_DOMAIN, path=settings.SESSION_COOKIE_PATH,
                                        secure=settings.SESSION_COOKIE_SECURE or None,
                                        httponly=settings.SESSION_COOKIE_HTTPONLY or None,
                                        samesite=settings.SESSION_COOKIE_SAMESITE)
                    need_vary = True
        if need_vary:
            patch_vary_headers(response, ("Cookie",))
        return response
