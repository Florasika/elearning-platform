import re

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from learning.models import Lesson, Profile

User = get_user_model()
PW = "Zx-9fT!kq2mW-ok"


class ShellTests(TestCase):
    """Barre du haut, pied de page, nom du site."""

    def test_navbar_footer_and_name(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn('class="site-nav"', html)
        self.assertIn('class="site-footer"', html)
        self.assertIn("Elearning", html)
        self.assertNotIn("Data &amp; Dev", html)
        self.assertIn(reverse("password_reset"), html)  # lien du pied de page pour un visiteur

    def test_logout_is_not_in_the_navbar_but_in_my_space(self):
        self.client.force_login(User.objects.create_user("ama", "a@x.com", PW))
        home = self.client.get(reverse("home")).content.decode()
        self.assertNotIn(reverse("logout"), home)
        space = self.client.get(reverse("my_space")).content.decode()
        self.assertIn('id="quitter"', space)
        self.assertIn("Te déconnecter ?", space)
        self.assertIn(reverse("logout"), space)

    def test_theme_is_rendered_from_preferences(self):
        user = User.objects.create_user("ama", "a@x.com", PW)
        self.client.force_login(user)
        self.assertIn('data-theme="light"', self.client.get(reverse("home")).content.decode())
        self.client.post(reverse("account_preferences"), {"theme": "dark", "language": "fr"})
        self.assertEqual(Profile.objects.get(user=user).theme, "dark")
        self.assertIn('data-theme="dark"', self.client.get(reverse("home")).content.decode())

    def test_error_pages_use_the_site_theme(self):
        r = self.client.get("/cette-page-n-existe-pas/")
        self.assertEqual(r.status_code, 404)
        self.assertContains(r, "Cette page n'existe pas", status_code=404)


class CookieTests(TestCase):
    def test_banner_until_a_choice_is_made(self):
        self.assertContains(self.client.get(reverse("home")), "cookie-bar")
        r = self.client.post(reverse("cookies"), {"choice": "essential", "next": "/parcours/"})
        self.assertRedirects(r, "/parcours/", fetch_redirect_response=False)
        self.assertEqual(r.cookies[settings.COOKIE_CONSENT_NAME].value, "essential")
        self.assertNotContains(self.client.get(reverse("home")), "cookie-bar")

    def test_unknown_choice_and_foreign_redirect_are_refused(self):
        self.assertEqual(self.client.post(reverse("cookies"), {"choice": "tout"}).status_code, 400)
        r = self.client.post(reverse("cookies"), {"choice": "all", "next": "https://evil.example/"})
        self.assertEqual(r["Location"], reverse("cookies"))

    def test_policy_page_lists_the_cookies(self):
        html = self.client.get(reverse("cookies")).content.decode()
        for name in ("sessionid", "csrftoken", "cookie_choice", "YouTube"):
            self.assertIn(name, html)

    def test_video_needs_consent(self):
        call_command("seed_pilot", verbosity=0)
        lesson = Lesson.objects.filter(course__subject__slug="python", course__number=1).first()
        lesson.video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        lesson.save()
        self.client.force_login(User.objects.create_user("ama", "a@x.com", PW))
        html = self.client.get(lesson.get_absolute_url()).content.decode()
        self.assertNotIn("<iframe", html)
        self.assertIn("Ouvrir sur YouTube", html)
        self.client.cookies[settings.COOKIE_CONSENT_NAME] = "essential"
        self.assertNotIn("<iframe", self.client.get(lesson.get_absolute_url()).content.decode())
        self.client.cookies[settings.COOKIE_CONSENT_NAME] = "all"
        self.assertIn("<iframe", self.client.get(lesson.get_absolute_url()).content.decode())


class AdminSeparationTests(TestCase):
    def setUp(self):
        cache.clear()
        self.staff = User.objects.create_user("boss", "b@x.com", PW, is_staff=True, is_superuser=True)
        self.pupil = User.objects.create_user("eleve", "e@x.com", PW)

    def test_admin_account_cannot_sign_in_on_the_client_site(self):
        r = self.client.post(reverse("login"), {"username": "boss", "password": PW})
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(r, "administrer le site")

    def test_pupil_signs_in_on_client_site_but_not_in_admin(self):
        r = self.client.post(reverse("login"), {"username": "eleve", "password": PW})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.client.get("/" + settings.ADMIN_URL).status_code, 302)  # renvoyé vers la connexion admin
        self.assertIn("login", self.client.get("/" + settings.ADMIN_URL)["Location"])

    def test_staff_has_no_admin_link_in_navbar(self):
        self.client.force_login(self.staff)
        self.assertNotIn(settings.ADMIN_URL, self.client.get(reverse("home")).content.decode().split("<main")[0])

    def test_wrong_password_message_does_not_mention_roles(self):
        r = self.client.post(reverse("login"), {"username": "boss", "password": "mauvais"})
        self.assertNotContains(r, "administrer le site")


class SignupTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_email_is_required_and_unique(self):
        User.objects.create_user("deja", "dup@x.com", PW)
        r = self.client.post(reverse("signup"), {"username": "nouveau", "password1": PW, "password2": PW})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username="nouveau").exists())
        r = self.client.post(reverse("signup"), {"username": "nouveau", "email": "DUP@x.com", "password1": PW, "password2": PW})
        self.assertContains(r, "existe déjà")
        r = self.client.post(reverse("signup"), {"username": "nouveau", "email": "n@x.com", "password1": PW, "password2": PW})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(User.objects.get(username="nouveau").email, "n@x.com")


class PasswordResetTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("ama", "ama@x.com", PW)

    def test_login_page_links_to_reset(self):
        self.assertContains(self.client.get(reverse("login")), reverse("password_reset"))

    def test_full_reset_flow(self):
        r = self.client.post(reverse("password_reset"), {"email": "ama@x.com"})
        self.assertRedirects(r, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Ton nouveau mot de passe", mail.outbox[0].subject)
        link = re.search(r"https?://[^/]+(/mot-de-passe-oublie/[^\s]+)", mail.outbox[0].body).group(1)
        page = self.client.get(link, follow=True)  # Django redirige vers l'URL « set-password »
        self.assertContains(page, "Choisis un nouveau mot de passe")
        post_url = page.redirect_chain[-1][0]
        new = "Nouveau-Mdp-2026!"
        r = self.client.post(post_url, {"new_password1": new, "new_password2": new})
        self.assertRedirects(r, reverse("password_reset_complete"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new))
        # le lien ne marche qu'une fois
        self.assertContains(self.client.get(link, follow=True), "Lien invalide")

    def test_unknown_address_gets_the_same_answer_and_no_mail(self):
        r = self.client.post(reverse("password_reset"), {"email": "inconnu@x.com"})
        self.assertRedirects(r, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)

    def test_requests_are_throttled(self):
        for _ in range(settings.PASSWORD_RESET_MAX_PER_HOUR):
            self.client.post(reverse("password_reset"), {"email": "ama@x.com"})
        r = self.client.post(reverse("password_reset"), {"email": "ama@x.com"})
        self.assertEqual(r.status_code, 429)


class MySpaceSectionsTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("ama", "ama@x.com", PW)
        self.client.force_login(self.user)

    def test_sections_require_login(self):
        self.client.logout()
        for name in ("my_space", "account_profile", "account_security", "account_preferences"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 302, name)

    def test_every_section_renders_with_the_menu(self):
        for name in ("my_space", "account_profile", "account_security", "account_preferences"):
            html = self.client.get(reverse(name)).content.decode()
            for target in ("account_profile", "account_security", "account_preferences"):
                self.assertIn(reverse(target), html, name)
            self.assertNotRegex(html, r'style="')

    def test_profile_change_needs_current_password(self):
        r = self.client.post(reverse("account_profile"), {
            "username": "ama2", "email": "ama@x.com", "current_password": "faux"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Ce n&#x27;est pas ton mot de passe actuel")
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "ama")
        r = self.client.post(reverse("account_profile"), {
            "username": "ama2", "email": "neuf@x.com", "current_password": PW})
        self.assertRedirects(r, reverse("account_profile"))
        self.user.refresh_from_db()
        self.assertEqual((self.user.username, self.user.email), ("ama2", "neuf@x.com"))

    def test_username_and_email_stay_unique(self):
        User.objects.create_user("autre", "autre@x.com", PW)
        r = self.client.post(reverse("account_profile"), {
            "username": "autre", "email": "ama@x.com", "current_password": PW})
        self.assertEqual(r.status_code, 200)
        r = self.client.post(reverse("account_profile"), {
            "username": "ama", "email": "AUTRE@x.com", "current_password": PW})
        self.assertContains(r, "utilise déjà")

    def test_invalid_post_does_not_rename_the_user_in_the_navbar(self):
        r = self.client.post(reverse("account_profile"), {
            "username": "usurpateur", "email": "ama@x.com", "current_password": "faux"})
        self.assertNotIn("usurpateur", r.content.decode().split('class="who-name"')[0].split("<main")[0])

    def test_logout_everywhere_ends_all_sessions_of_this_user_only(self):
        other = User.objects.create_user("autre", "autre@x.com", PW)
        from django.test import Client
        second_device, third = Client(), Client()
        second_device.force_login(self.user)
        third.force_login(other)
        r = self.client.post(reverse("account_security"), {"action": "logout_all"})
        self.assertRedirects(r, reverse("login"))
        self.assertEqual(second_device.get(reverse("my_space")).status_code, 302)
        self.assertEqual(third.get(reverse("my_space")).status_code, 200)

    def test_logout_works_with_post_only(self):
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertEqual(self.client.post(reverse("logout")).status_code, 302)

    def test_old_password_address_redirects_to_security(self):
        self.assertRedirects(self.client.get(reverse("password_change")), reverse("account_security"))


class AvatarAndLanguageTests(TestCase):
    def setUp(self):
        import tempfile
        from django.test import override_settings
        self._media = tempfile.mkdtemp()
        self._ov = override_settings(MEDIA_ROOT=self._media)
        self._ov.enable()
        self.user = User.objects.create_user("lea", "lea@example.com", PW)
        self.client.login(username="lea", password=PW)

    def tearDown(self):
        import shutil
        self._ov.disable()
        shutil.rmtree(self._media, ignore_errors=True)

    def _png(self, size=(600, 300)):
        from io import BytesIO
        from PIL import Image
        from django.core.files.uploadedfile import SimpleUploadedFile
        buf = BytesIO()
        Image.new("RGB", size, "red").save(buf, "PNG")
        return SimpleUploadedFile("moi.png", buf.getvalue(), content_type="image/png")

    def test_upload_resizes_to_square_and_shows_in_menu(self):
        from PIL import Image
        r = self.client.post(reverse("account_profile"), {"action": "avatar", "photo": self._png()})
        self.assertRedirects(r, reverse("account_profile"))
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(Image.open(profile.avatar.path).size, (256, 256))
        self.assertIn('class="avatar"', self.client.get(reverse("my_space")).content.decode())

    def test_default_icon_without_photo(self):
        self.assertIn("avatar-default", self.client.get(reverse("my_space")).content.decode())

    def test_fake_image_is_refused(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        fake = SimpleUploadedFile("x.png", b"pas une image", content_type="image/png")
        r = self.client.post(reverse("account_profile"), {"action": "avatar", "photo": fake})
        self.assertContains(r, "pas une image lisible")
        self.assertFalse(Profile.objects.filter(user=self.user).exclude(avatar="").exists())

    def test_remove_photo(self):
        self.client.post(reverse("account_profile"), {"action": "avatar", "photo": self._png()})
        self.client.post(reverse("account_profile"), {"action": "avatar_remove"})
        self.assertFalse(Profile.objects.get(user=self.user).avatar)

    def test_four_languages_offered_and_interface_translates(self):
        html = self.client.get(reverse("account_preferences")).content.decode()
        for name in ("Français", "English", "Español", "Português"):
            self.assertIn(name, html)
        self.client.post(reverse("account_preferences"), {"theme": "light", "language": "en"})
        page = self.client.get(reverse("my_space")).content.decode()
        self.assertIn('<html lang="en"', page)
        self.assertIn("Log out", page)
        self.assertIn("Personal information", page)

    def test_visitors_stay_in_french(self):
        self.client.logout()
        self.assertIn("Créer un compte", self.client.get(reverse("home")).content.decode())


def admin_login(client, user):
    """Connecte `user` à l'admin (cookie de session propre à l'admin)."""
    client.force_login(user)
    client.cookies[settings.ADMIN_SESSION_COOKIE_NAME] = client.cookies[settings.SESSION_COOKIE_NAME].value


class AdminDashboardTests(TestCase):
    def test_dashboard_stats_and_shortcuts_for_admin_only(self):
        User.objects.create_user("eleve", "e@example.com", PW)
        admin = User.objects.create_superuser("boss", "b@example.com", PW)
        admin_login(self.client, admin)
        html = self.client.get(reverse("admin:index")).content.decode()
        self.assertIn("Élèves inscrits", html)
        self.assertIn("Ajouter un cours", html)
        self.assertIn("Ajouter une question de quiz", html)
        self.assertIn("css/admin.css", html)

    def test_user_list_shows_role_and_progress(self):
        User.objects.create_user("eleve", "e@example.com", PW)
        admin = User.objects.create_superuser("boss", "b@example.com", PW)
        admin_login(self.client, admin)
        html = self.client.get(reverse("admin:auth_user_changelist")).content.decode()
        self.assertIn("Leçons terminées", html)
        self.assertIn("Élève", html)

    def test_client_cannot_open_admin(self):
        user = User.objects.create_user("eleve", "e@example.com", PW)
        self.client.force_login(user)
        self.client.cookies[settings.ADMIN_SESSION_COOKIE_NAME] = self.client.cookies[settings.SESSION_COOKIE_NAME].value
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)


class SeparateSessionsTests(TestCase):
    def test_client_and_admin_stay_logged_in_together(self):
        from django.test import Client
        User.objects.create_user("eleve", "e@example.com", PW)
        User.objects.create_superuser("boss", "b@example.com", PW)
        c = Client()
        admin_url = "/" + settings.ADMIN_URL
        self.assertTrue(c.login(username="eleve", password=PW))  # login() pose le cookie standard
        r = c.post(admin_url + "login/?next=" + admin_url, {"username": "boss", "password": PW})
        self.assertEqual(r.status_code, 302)
        # l'élève est toujours connecté sur le site...
        self.assertEqual(c.get(reverse("my_space")).status_code, 200)
        self.assertIn("eleve", c.get(reverse("account_profile")).content.decode())
        # ...et l'admin aussi
        self.assertEqual(c.get(admin_url).status_code, 200)
        self.assertIn(settings.ADMIN_SESSION_COOKIE_NAME, c.cookies)
        self.assertIn(settings.SESSION_COOKIE_NAME, c.cookies)

    def test_logging_out_of_site_keeps_admin(self):
        from django.test import Client
        User.objects.create_user("eleve", "e@example.com", PW)
        User.objects.create_superuser("boss", "b@example.com", PW)
        c = Client()
        admin_url = "/" + settings.ADMIN_URL
        c.post(admin_url + "login/?next=" + admin_url, {"username": "boss", "password": PW})
        c.login(username="eleve", password=PW)
        c.post(reverse("logout"))
        self.assertEqual(c.get(reverse("my_space")).status_code, 302)
        self.assertEqual(c.get(admin_url).status_code, 200)
