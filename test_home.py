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

    def test_only_free_courses_are_listed(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn("Cours 1 : Python et pandas", html)
        self.assertIn("Cours 2 : Visualiser", html)
        self.assertNotIn("Cours 3 : Collecter des données", html)

    def test_unpublished_subjects_show_as_soon_and_are_not_links(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn("bientôt", html)
        self.assertNotIn(reverse("subject", args=["sql"]), html)

    def test_published_subject_becomes_a_link(self):
        Subject.objects.filter(slug="sql").update(published=True)
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn(reverse("subject", args=["sql"]), html)

    def test_cohort_seats_are_real(self):
        Cohort.objects.filter(subject__slug="python").update(capacity=4)
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn("4 places sur 4", html)

    def test_page_has_no_inline_style_that_the_csp_would_block(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertNotIn('style="', html)
        self.assertNotIn("<style", html)
        self.assertNotIn("<script", html)
