from django.conf import settings


def site(request):
    return {"DISCORD_INVITE_URL": settings.DISCORD_INVITE_URL}
