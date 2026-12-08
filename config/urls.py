from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.conf.urls.static import static
from django.urls import include, path, reverse_lazy
from django.views.generic import RedirectView

from learning.forms import TuSetPasswordForm
from learning.views import ThrottledLoginView, ThrottledPasswordResetView

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path("connexion/", ThrottledLoginView.as_view(), name="login"),
    path("deconnexion/", auth_views.LogoutView.as_view(), name="logout"),
    # Changer son mot de passe se fait maintenant dans Mon espace > Sécurité
    path("mot-de-passe/", RedirectView.as_view(pattern_name="account_security"), name="password_change"),
    # Mot de passe oublié
    path("mot-de-passe-oublie/", ThrottledPasswordResetView.as_view(), name="password_reset"),
    path("mot-de-passe-oublie/envoye/", auth_views.PasswordResetDoneView.as_view(
        template_name="registration/password_reset_done.html"), name="password_reset_done"),
    path("mot-de-passe-oublie/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(
        template_name="registration/password_reset_confirm.html", form_class=TuSetPasswordForm,
        success_url=reverse_lazy("password_reset_complete")), name="password_reset_confirm"),
    path("mot-de-passe-oublie/termine/", auth_views.PasswordResetCompleteView.as_view(
        template_name="registration/password_reset_complete.html"), name="password_reset_complete"),
    path("", include("learning.urls")),
]

# Photos de profil : servies par Django seulement en développement. En production, le serveur web sert MEDIA_ROOT.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
