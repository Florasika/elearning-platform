from django.conf import settings

from .models import Profile


def site(request):
    """Variables disponibles dans tous les gabarits."""
    theme = Profile.LIGHT
    user = getattr(request, "user", None)
    if user is not None and user.is_authenticated:
        theme = Profile.objects.filter(user=user).values_list("theme", flat=True).first() or Profile.LIGHT
    return {
        "DISCORD_INVITE_URL": settings.DISCORD_INVITE_URL,
        "SITE_NAME": settings.SITE_NAME,
        "THEME": theme,
        "LANGUAGE_CODE": getattr(request, "LANGUAGE_CODE", "fr"),
        "COOKIE_CHOICE": request.COOKIES.get(settings.COOKIE_CONSENT_NAME),
    }
