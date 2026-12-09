from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Cohort, Subject

User = get_user_model()


class HomePageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)

    def test_visitor_is_pushed_to_signup_and_login(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn("Créer mon compte gratuit", html)
        self.assertIn(reverse("signup"), html)
        self.assertIn(reverse("login"), html)

    def test_logged_in_user_sees_courses_instead_of_signup(self):
        self.client.force_login(User.objects.create_user("ama", password="Zx-9fT!kq2mW-ok"))
        html = self.client.get(reverse("home")).content.decode()
        self.assertNotIn("Créer mon compte gratuit", html)
        self.assertIn("Choisir un sujet", html)

    def test_home_shows_four_subjects_and_a_link_to_all(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertEqual(html.count('class="tile g-'), 4)
        self.assertIn(reverse("subject_list"), html)
        self.assertNotIn("Commence par un cours gratuit", html)
        self.assertNotIn("cours-gratuits", html)

    def test_subject_list_page_shows_every_subject(self):
        html = self.client.get(reverse("subject_list")).content.decode()
        self.assertEqual(html.count('class="tile g-'), 20)
        self.assertIn("css/home.css", html)

    def test_unpublished_subject_is_not_a_link(self):
        Subject.objects.filter(slug="sql").update(published=False)
        html = self.client.get(reverse("subject_list")).content.decode()
        self.assertIn("bientôt", html)
        self.assertNotIn(reverse("subject", args=["sql"]), html)

    def test_stats_are_styled_cards(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn('class="stats"', html)

    def test_all_subjects_are_published_after_seed(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertEqual(Subject.objects.filter(published=True).count(), 20)
        self.assertIn(reverse("subject", args=["sql"]), self.client.get(reverse("subject_list")).content.decode())

    def test_cohort_seats_are_real(self):
        Cohort.objects.filter(subject__slug="python").update(capacity=4)
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn("0 sur 4 inscrits", html)
        cohort = Cohort.objects.get(subject__slug="python")
        cohort.enroll(User.objects.create_user("ama", password="Zx-9fT!kq2mW-ok"))
        self.assertIn("1 sur 4 inscrit", self.client.get(reverse("home")).content.decode())
        self.assertIn("1 sur 4 inscrit", self.client.get(reverse("subject", args=["python"])).content.decode())

    def test_page_has_no_inline_style_that_the_csp_would_block(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertNotIn('style="', html)
        self.assertNotIn("<style", html)
        self.assertNotIn("<script", html)


class CatalogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)

    def test_every_subject_has_five_courses_with_three_lessons_and_two_projects(self):
        self.assertEqual(Subject.objects.count(), 20)
        for subject in Subject.objects.exclude(slug="python"):
            courses = list(subject.courses.all())
            self.assertEqual(len(courses), 5, subject.slug)
            for c in courses:
                self.assertEqual(c.lessons.count(), 3, f"{subject.slug} {c.number}")
                self.assertEqual(c.projects.count(), 2, f"{subject.slug} {c.number}")

    def test_python_has_ten_courses_in_tracks(self):
        courses = list(Subject.objects.get(slug="python").courses.all())
        self.assertEqual([c.number for c in courses], list(range(1, 11)))
        self.assertEqual([c.track for c in courses], ["core"] * 2 + ["dev"] * 3 + ["data"] * 5)

    def test_seed_is_idempotent(self):
        from .models import Course
        before = Course.objects.count()
        call_command("seed_pilot", verbosity=0)
        self.assertEqual(Course.objects.count(), before)


class AuthPagesTests(TestCase):
    def test_login_and_signup_use_the_site_theme_without_inline_style(self):
        for name in ("login", "signup"):
            html = self.client.get(reverse(name)).content.decode()
            self.assertIn("css/auth.css", html)
            self.assertIn('class="auth-submit"', html)
            self.assertNotIn('style="', html)
            self.assertNotIn("<script", html)

    def test_errors_are_shown_next_to_the_field(self):
        r = self.client.post(reverse("signup"), {"username": "ama", "email": "a@example.com", "password1": "a", "password2": "b"})
        self.assertContains(r, "field-error")

    def test_password_pages_use_the_theme(self):
        for name in ("password_reset", "password_reset_done", "password_reset_complete"):
            self.assertContains(self.client.get(reverse(name)), "css/auth.css")
