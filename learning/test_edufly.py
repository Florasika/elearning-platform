from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from learning.models import Course, Lesson, Progress, Submission


class EduflyPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)

    def setUp(self):
        self.user = get_user_model().objects.create_user("eleve", password="x-Long-pass-123")
        self.client.force_login(self.user)
        self.course = Course.objects.get(subject__slug="linux", number=1)
        self.lessons = list(self.course.lessons.all())

    def test_linux_course_has_real_content(self):
        for lesson in self.lessons:
            self.assertGreater(len(lesson.body), 1500, lesson.title)
            self.assertEqual(len(lesson.objective_list()), 3)
            self.assertNotIn("à rédiger", lesson.body)
        self.assertEqual(self.course.questions.count(), 5)
        for p in self.course.projects.all():
            self.assertNotIn("à rédiger", p.brief)

    def test_seed_does_not_overwrite_edits(self):
        lesson = self.lessons[0]
        lesson.body = "Mon texte"
        lesson.save()
        call_command("seed_pilot", verbosity=0)
        lesson.refresh_from_db()
        self.assertEqual(lesson.body, "Mon texte")

    def test_lesson_page_shows_header_sidebar_and_copy_script(self):
        html = self.client.get(self.lessons[1].get_absolute_url()).content.decode()
        self.assertIn("30 min de lecture", html)
        self.assertIn("Débutant", html)
        self.assertIn("3 objectifs", html)
        self.assertIn("Pas encore terminée", html)
        self.assertIn('id="essaie-toi-meme"', html)
        self.assertIn("js/lesson.js", html)
        for other in self.lessons:
            self.assertIn(other.title, html)
        self.assertNotIn("<script>", html)  # la CSP interdit les scripts dans la page

    def test_marking_done_goes_to_next_lesson(self):
        first = self.lessons[0]
        r = self.client.post(first.get_absolute_url())
        self.assertRedirects(r, self.lessons[1].get_absolute_url())
        self.assertTrue(Progress.objects.filter(user=self.user, lesson=first).exists())
        self.assertIn("Terminée", self.client.get(first.get_absolute_url()).content.decode())

    def test_last_lesson_returns_to_course(self):
        r = self.client.post(self.lessons[-1].get_absolute_url())
        self.assertRedirects(r, self.course.get_absolute_url())

    def test_roadmap_is_public(self):
        self.client.logout()
        r = self.client.get(reverse("roadmap"))
        self.assertContains(r, "Ingénieur data")
        self.assertContains(r, "Analyste de données")

    def test_roadmap_shows_progress(self):
        Progress.objects.create(user=self.user, lesson=self.lessons[0])
        self.assertContains(self.client.get(reverse("roadmap")), "1/15 leçons")

    def test_my_space_requires_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("my_space")).status_code, 302)

    def test_my_space_empty_then_resume(self):
        self.assertContains(self.client.get(reverse("my_space")), "pas encore terminé de leçon")
        Progress.objects.create(user=self.user, lesson=self.lessons[0])
        r = self.client.get(reverse("my_space"))
        self.assertContains(r, self.lessons[1].title)
        self.assertContains(r, "Continuer la leçon")

    def test_my_space_lists_projects(self):
        project = self.course.projects.first()
        Submission.objects.create(user=self.user, project=project, note="ok", status=Submission.PASSED)
        self.assertContains(self.client.get(reverse("my_space")), project.title)

    def test_no_gamification(self):
        html = self.client.get(reverse("my_space")).content.decode().lower()
        for word in ("xp", "streak", "classement", "leaderboard"):
            self.assertNotIn(f" {word} ", html)
