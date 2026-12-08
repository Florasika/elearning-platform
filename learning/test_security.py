from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import Course, Lesson, Subject

User = get_user_model()
GOOD = "Zx-9fT!kq2mW-ok"


class AuthSecurityTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("ama", password=GOOD)
        User.objects.create_user("kofi", password=GOOD)

    def bad_login(self, name="ama", n=1):
        for _ in range(n):
            self.client.post(reverse("login"), {"username": name, "password": "mauvais"})

    def test_lockout_after_max_failures_even_with_right_password(self):
        self.bad_login(n=settings.LOGIN_MAX_FAILURES)
        resp = self.client.post(reverse("login"), {"username": "ama", "password": GOOD})
        self.assertEqual(resp.status_code, 429)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_lock_is_per_username(self):
        self.bad_login("ama", settings.LOGIN_MAX_FAILURES)
        resp = self.client.post(reverse("login"), {"username": "kofi", "password": GOOD})
        self.assertEqual(resp.status_code, 302)

    def test_success_resets_counter(self):
        self.bad_login(n=settings.LOGIN_MAX_FAILURES - 1)
        self.client.post(reverse("login"), {"username": "ama", "password": GOOD})
        self.client.logout()
        self.bad_login(n=settings.LOGIN_MAX_FAILURES - 1)
        resp = self.client.post(reverse("login"), {"username": "ama", "password": GOOD})
        self.assertEqual(resp.status_code, 302)

    def test_failure_message_does_not_reveal_which_part_is_wrong(self):
        a = self.client.post(reverse("login"), {"username": "ama", "password": "x"})
        b = self.client.post(reverse("login"), {"username": "inconnu", "password": "x"})
        err = lambda r: [str(e) for e in r.context["form"].non_field_errors()]
        self.assertEqual(err(a), err(b))

    def test_login_does_not_redirect_to_other_site(self):
        resp = self.client.post(reverse("login") + "?next=https://evil.example/",
                                {"username": "ama", "password": GOOD})
        self.assertEqual(resp.status_code, 302)
        self.assertNotIn("evil.example", resp["Location"])

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertEqual(self.client.post(reverse("logout")).status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_signup_is_rate_limited_per_ip(self):
        for i in range(settings.SIGNUP_MAX_PER_HOUR):
            r = self.client.post(reverse("signup"), {
                "username": f"nouveau{i}", "password1": GOOD, "password2": GOOD})
            self.assertEqual(r.status_code, 302)
            self.client.logout()
        r = self.client.post(reverse("signup"), {
            "username": "trop", "password1": GOOD, "password2": GOOD})
        self.assertEqual(r.status_code, 429)
        self.assertFalse(User.objects.filter(username="trop").exists())

    def test_short_password_refused_at_signup(self):
        r = self.client.post(reverse("signup"), {
            "username": "court", "password1": "Ab-1xyz9", "password2": "Ab-1xyz9"})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username="court").exists())

    def test_password_change_keeps_session(self):
        self.client.force_login(self.user)
        new = "Autre-Mdp-2026!"
        r = self.client.post(reverse("password_change"), {
            "old_password": GOOD, "new_password1": new, "new_password2": new})
        self.assertRedirects(r, reverse("password_change_done"))
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        self.assertIn("_auth_user_id", self.client.session)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new))


class CookieAndHeaderTests(TestCase):
    def setUp(self):
        cache.clear()
        User.objects.create_user("ama", password=GOOD)

    def test_session_cookie_flags(self):
        resp = self.client.post(reverse("login"), {"username": "ama", "password": GOOD})
        cookie = resp.cookies[settings.SESSION_COOKIE_NAME]
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Lax")

    def test_csrf_cookie_flags(self):
        resp = self.client.get(reverse("login"))
        cookie = resp.cookies[settings.CSRF_COOKIE_NAME]
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Lax")

    def test_no_cookie_for_anonymous_home_page(self):
        resp = self.client.get(reverse("home"))
        self.assertNotIn(settings.SESSION_COOKIE_NAME, resp.cookies)

    def test_csp_and_headers_on_site_not_on_admin(self):
        resp = self.client.get(reverse("home"))
        csp = resp["Content-Security-Policy"]
        self.assertIn("default-src 'self'", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertEqual(resp["X-Frame-Options"], "DENY")
        self.assertEqual(resp["X-Content-Type-Options"], "nosniff")
        self.assertEqual(resp["Referrer-Policy"], "strict-origin-when-cross-origin")
        self.assertNotIn("Content-Security-Policy", self.client.get("/admin/login/"))

    def test_pages_seen_while_logged_in_are_private(self):
        self.client.login(username="ama", password=GOOD)
        self.assertIn("private", self.client.get(reverse("home"))["Cache-Control"])


class EmbedTests(TestCase):
    def embed(self, url):
        return Lesson(video_url=url).embed_url()

    def test_youtube_links_become_nocookie_embeds(self):
        good = "https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ"
        self.assertEqual(self.embed("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=5"), good)
        self.assertEqual(self.embed("https://youtu.be/dQw4w9WgXcQ?si=abc"), good)

    def test_other_links_are_refused(self):
        self.assertEqual(self.embed("https://evil.example/watch?v=abc"), "")
        self.assertEqual(self.embed("https://www.youtube.com/watch?v=\"><script>"), "")
        self.assertEqual(self.embed(""), "")
