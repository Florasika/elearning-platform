from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, SetPasswordForm, UserCreationForm

from .models import Profile

User = get_user_model()


class ClientAuthenticationForm(AuthenticationForm):
    """Connexion des élèves. Les comptes d'administration n'entrent pas ici :
    ils ont leur propre page de connexion (l'adresse d'admin), avec d'autres identifiants."""

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if user.is_staff or user.is_superuser:
            raise forms.ValidationError(
                "Ce compte sert à administrer le site. Connecte-toi avec ton compte d'élève, "
                "ou crée-en un : les deux n'ont pas les mêmes identifiants.",
                code="staff_account",
            )


class SignupForm(UserCreationForm):
    email = forms.EmailField(
        label="Adresse e-mail",
        help_text="Elle ne sert qu'à retrouver ton compte si tu oublies ton mot de passe.",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Un compte existe déjà avec cette adresse e-mail.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    """Nom d'utilisateur et e-mail. Le mot de passe actuel est exigé pour les modifier."""

    current_password = forms.CharField(label="Mot de passe actuel", widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
                                       help_text="Pour confirmer que c'est bien toi.")

    class Meta:
        model = User
        fields = ("username", "email")
        labels = {"username": "Nom d'utilisateur", "email": "Adresse e-mail"}
        help_texts = {"username": "Lettres, chiffres et @ . + - _ seulement."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Un autre compte utilise déjà cette adresse e-mail.")
        return email

    def clean_current_password(self):
        password = self.cleaned_data["current_password"]
        if not self.instance.check_password(password):
            raise forms.ValidationError("Ce n'est pas ton mot de passe actuel.")
        return password


class PreferencesForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("theme", "language")
        labels = {"theme": "Thème du site", "language": "Langue"}
        widgets = {"theme": forms.RadioSelect}


PASSWORD_HELP = (
    "<ul><li>Au moins 10 caractères</li><li>Pas seulement des chiffres</li>"
    "<li>Pas un mot de passe trop courant</li><li>Pas trop proche de ton nom d'utilisateur</li></ul>"
)


def _tutoie(form):
    """Textes de Django remplacés par des phrases au tutoiement, comme le reste du site."""
    form.fields["new_password1"].label = "Nouveau mot de passe"
    form.fields["new_password1"].help_text = PASSWORD_HELP
    form.fields["new_password2"].label = "Confirme le nouveau mot de passe"
    form.fields["new_password2"].help_text = "Écris-le une seconde fois pour être sûr."
    return form


class TuPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].label = "Ancien mot de passe"
        _tutoie(self)


class TuSetPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _tutoie(self)


class AvatarForm(forms.Form):
    """Photo de profil : on vérifie que c'est une vraie image, puis on la recadre en carré de 256 px."""

    MAX_BYTES = 2 * 1024 * 1024
    photo = forms.ImageField(label="Choisir une photo", widget=forms.FileInput(attrs={"accept": "image/png,image/jpeg,image/webp"}),
                             error_messages={"invalid_image": "Ce fichier n'est pas une image lisible (PNG, JPG ou WebP)."})

    def clean_photo(self):
        photo = self.cleaned_data["photo"]
        if photo.size > self.MAX_BYTES:
            raise forms.ValidationError("Cette image pèse plus de 2 Mo. Choisis-en une plus légère.")
        if getattr(photo, "image", None) is not None and photo.image.format not in ("PNG", "JPEG", "WEBP"):
            raise forms.ValidationError("Formats acceptés : PNG, JPG ou WebP.")
        return photo

    def save(self, profile):
        from io import BytesIO
        from django.core.files.base import ContentFile
        from PIL import Image, ImageOps
        image = ImageOps.exif_transpose(Image.open(self.cleaned_data["photo"]))
        image = ImageOps.fit(image.convert("RGB"), (256, 256), Image.LANCZOS)
        buffer = BytesIO()
        image.save(buffer, "JPEG", quality=88)
        if profile.avatar:
            profile.avatar.delete(save=False)
        profile.avatar.save(f"{profile.user_id}.jpg", ContentFile(buffer.getvalue()), save=True)
