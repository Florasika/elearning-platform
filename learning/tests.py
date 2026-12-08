from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Choice, Cohort, CohortFull, Course, Question, Subject, Unlock

User = get_user_model()


class BaseCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)
        cls.python = Subject.objects.get(slug="python")
        cls.user = User.objects.create_user("ama", password="x-secret-123")
        cls.other = User.objects.create_user("kofi", password="x-secret-123")


class QuotaTests(BaseCase):
    def test_cohort_never_exceeds_capacity(self):
        cohort = Cohort.objects.create(subject=self.python, name="Test", capacity=2)
        for i in range(2):
            self.assertTrue(cohort.enroll(User.objects.create_user(f"u{i}", password="x")))
        with self.assertRaises(CohortFull):
            cohort.enroll(self.user)
        self.assertEqual(cohort.enrollments.count(), 2)
        self.assertTrue(cohort.is_full)

    def test_double_enrollment_is_ignored(self):
        cohort = Cohort.objects.create(subject=self.python, name="Test", capacity=2)
        self.assertTrue(cohort.enroll(self.user))
        self.assertFalse(cohort.enroll(self.user))
        self.assertEqual(cohort.enrollments.count(), 1)

    def test_closed_cohort_refuses(self):
        cohort = Cohort.objects.create(subject=self.python, name="Test", status=Cohort.CLOSED)
        with self.assertRaises(CohortFull):
            cohort.enroll(self.user)

    def test_enroll_view_shows_full_message(self):
        cohort = Cohort.objects.create(subject=self.python, name="Test", capacity=1)
        cohort.enroll(self.other)
        self.client.force_login(self.user)
        resp = self.client.post(reverse("enroll", args=[cohort.pk]), follow=True)
        self.assertContains(resp, "complète")
        self.assertEqual(cohort.enrollments.count(), 1)


class AccessTests(BaseCase):
    def test_first_two_courses_free_others_locked(self):
        c = {n: Course.objects.get(subject=self.python, number=n) for n in range(1, 6)}
        self.assertTrue(c[1].is_free and c[2].is_free)
        self.assertFalse(c[3].is_free)
        self.assertTrue(c[2].user_can_access(self.user))
        self.assertFalse(c[3].user_can_access(self.user))

    def test_unlock_opens_only_that_course(self):
        c3 = Course.objects.get(subject=self.python, number=3)
        c4 = Course.objects.get(subject=self.python, number=4)
        Unlock.objects.create(user=self.user, course=c3)
        self.assertTrue(c3.user_can_access(self.user))
        self.assertFalse(c4.user_can_access(self.user))
        self.assertFalse(c3.user_can_access(self.other))

    def test_locked_course_page_returns_403(self):
        self.client.force_login(self.user)
        resp = self.client.get(reverse("course", args=["python", 3]))
        self.assertEqual(resp.status_code, 403)
        self.assertContains(resp, "payant", status_code=403)

    def test_free_course_requires_login(self):
        resp = self.client.get(reverse("course", args=["python", 1]))
        self.assertEqual(resp.status_code, 302)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("course", args=["python", 1])).status_code, 200)

    def test_lesson_of_locked_course_is_refused(self):
        lesson = Course.objects.get(subject=self.python, number=4).lessons.first()
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(lesson.get_absolute_url()).status_code, 403)


class QuizTests(BaseCase):
    def test_quiz_scoring(self):
        course = Course.objects.get(subject=self.python, number=1)
        self.client.force_login(self.user)
        data = {}
        for i, q in enumerate(Question.objects.filter(course=course)):
            good = Choice.objects.filter(question=q, is_correct=True).first()
            bad = Choice.objects.filter(question=q, is_correct=False).first()
            data[f"q{q.pk}"] = (good if i < 2 else bad).pk  # 2 bonnes réponses sur 5
        resp = self.client.post(reverse("quiz", args=["python", 1]), data)
        self.assertContains(resp, 'class="score">2<small> / 5')

    def test_progress_and_home(self):
        self.client.force_login(self.user)
        lesson = Course.objects.get(subject=self.python, number=1).lessons.first()
        self.assertEqual(self.client.get(lesson.get_absolute_url()).status_code, 200)
        self.client.post(lesson.get_absolute_url())
        self.assertEqual(lesson.progress.count(), 1)
        self.assertContains(self.client.get(reverse("home")), "Python")
        self.assertContains(self.client.get(reverse("subject", args=["python"])), "Cohorte 1")
