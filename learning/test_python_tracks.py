"""Le sujet Python rangé en parcours : structure, volumes, et projets réellement faisables."""
import json
import subprocess
import sys
import tempfile

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from . import grading
from .models import Course, Lesson, Project, Question, Subject
from .python_core import COURSE_1, COURSE_2
from .python_dev import COURSE_3, COURSE_4, COURSE_5
from .python_tracks import LEGACY_TITLES, shift_legacy

SPECS = [COURSE_1, COURSE_2, COURSE_3, COURSE_4, COURSE_5]


def notebook(code, output):
    return json.dumps({"cells": [{"cell_type": "code", "source": code, "outputs": [
        {"output_type": "stream", "name": "stdout", "text": output}]}]})


class PythonTracksTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)
        cls.python = Subject.objects.get(slug="python")

    def path(self, *tracks):
        return Course.objects.filter(subject=self.python, track__in=tracks).order_by("number")

    def test_each_path_has_twenty_lessons(self):
        """Tronc commun (8 leçons) + branche dev (12 leçons) = 20 leçons pour le parcours dev."""
        self.assertEqual(sum(c.lessons.count() for c in self.path("core", "dev")), 20)

    def test_each_new_course_has_five_projects_and_five_questions(self):
        for c in self.path("core", "dev"):
            self.assertEqual(c.lessons.count(), 4, c.title)
            self.assertEqual(c.projects.count(), 5, c.title)
            self.assertEqual(c.questions.count(), 5, c.title)
            self.assertTrue(all(p.checks for p in c.projects.all()), c.title)
            self.assertTrue(c.art, c.title)

    def test_lessons_are_fully_written(self):
        for c in self.path("core", "dev"):
            for lesson in c.lessons.all():
                self.assertGreater(len(lesson.body), 1500, lesson.title)
                self.assertIn("## Essaie toi-même", lesson.body, lesson.title)
                self.assertTrue(lesson.objective_list(), lesson.title)

    def test_every_question_has_exactly_one_right_answer(self):
        for q in Question.objects.filter(course__subject=self.python, course__number__lte=5):
            self.assertEqual(q.choices.filter(is_correct=True).count(), 1, q.text)
            self.assertEqual(q.choices.count(), 4, q.text)

    def test_core_is_free_and_the_rest_is_paid(self):
        self.assertEqual([c.is_free for c in self.python.courses.all()], [True] * 2 + [False] * 8)

    def test_reference_solutions_pass_and_empty_notebooks_fail(self):
        """Chaque projet est faisable : sa solution de référence, exécutée pour de vrai, réussit la correction."""
        for spec in SPECS:
            for data in spec["projects"]:
                with tempfile.TemporaryDirectory() as folder:
                    run = subprocess.run([sys.executable, "-I", "-c", data["solution"]], cwd=folder,
                                         capture_output=True, text=True, timeout=60)
                self.assertEqual(run.returncode, 0, f"{data['title']} : {run.stderr[-300:]}")
                ok, details = grading.grade_notebook(notebook(data["solution"], run.stdout), data["checks"])
                self.assertTrue(ok, f"{data['title']} : {[d['label'] for d in details if not d['ok']]}")
                ok, _ = grading.grade_notebook(notebook("print('rien')", "rien"), data["checks"])
                self.assertFalse(ok, f"{data['title']} accepte un notebook vide")

    def test_seed_is_idempotent_and_keeps_edits(self):
        lesson = Lesson.objects.get(course__subject=self.python, course__number=1, order=1)
        lesson.body = "Mon texte à moi"
        lesson.save()
        counts = (Course.objects.count(), Lesson.objects.count(), Project.objects.count(), Question.objects.count())
        call_command("seed_pilot", verbosity=0)
        call_command("seed_python_tracks", verbosity=0)
        self.assertEqual(counts, (Course.objects.count(), Lesson.objects.count(), Project.objects.count(),
                                  Question.objects.count()))
        lesson.refresh_from_db()
        self.assertEqual(lesson.body, "Mon texte à moi")


class LegacyDatabaseTests(TestCase):
    """Une base créée avant le découpage en parcours (cours 1 à 5 = pandas…) est migrée sans rien perdre."""

    def test_old_courses_move_to_the_data_branch(self):
        python = Subject.objects.create(name="Python", slug="python", published=True)
        old = [Course.objects.create(subject=python, number=i, title=t) for i, t in enumerate(LEGACY_TITLES, 1)]
        project = Project.objects.create(course=old[0], order=1, title="Mon projet", checks=[{"type": "output", "contains": "1"}])
        self.assertEqual(shift_legacy(python), 5)
        old[0].refresh_from_db()
        self.assertEqual((old[0].number, old[0].track), (6, "data"))
        project.refresh_from_db()
        self.assertEqual(project.course_id, old[0].pk)
        call_command("seed_python_tracks", verbosity=0)
        self.assertEqual(Course.objects.get(subject=python, number=1).title, "Python, premiers pas")
        self.assertEqual(python.courses.count(), 10)
        self.assertEqual(shift_legacy(python), 0)


class BrowserNotebookTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)

    def setUp(self):
        self.user = get_user_model().objects.create_user("ama", password="Zx-9fT!kq2mW-ok")
        self.client.force_login(self.user)

    def test_new_projects_open_the_notebook_with_their_starter_code(self):
        csv_project = Project.objects.get(course__subject__slug="python", course__number=2, order=2)
        self.assertTrue(csv_project.in_browser)
        self.assertIn("texte = ", csv_project.starter)
        html = self.client.get(csv_project.get_absolute_url() if csv_project.order == 1 else
                               Project.objects.get(course=csv_project.course, order=1).get_absolute_url()).content.decode()
        self.assertIn('id="notebook"', html)
        self.assertIn("js/notebook.js", html)
        self.assertIn('id="nb-file"', html)  # le dépôt d'un fichier reste possible
        self.assertNotRegex(html, r"<script(?![^>]*\bsrc=)")

    def test_old_data_projects_still_use_file_upload(self):
        old = Project.objects.filter(course__subject__slug="python", course__number=6).first()
        self.assertFalse(old.in_browser)

    def test_csp_allows_only_wasm_on_top_of_self(self):
        csp = self.client.get(reverse("home"))["Content-Security-Policy"]
        self.assertIn("script-src 'self' 'wasm-unsafe-eval'", csp)
        self.assertNotIn("unsafe-inline", csp)
        self.assertNotIn("https:", csp.replace("https://www.youtube-nocookie.com", ""))

    def test_a_notebook_built_in_the_page_is_graded_like_an_uploaded_one(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        project = Project.objects.get(course__subject__slug="python", course__number=1, order=1)
        code = COURSE_1["projects"][0]["solution"]
        run = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
        nb = json.dumps({"nbformat": 4, "nbformat_minor": 5, "metadata": {}, "cells": [
            {"cell_type": "code", "metadata": {}, "execution_count": 1, "source": code.splitlines(True),
             "outputs": [{"output_type": "stream", "name": "stdout", "text": run.stdout.splitlines(True)}]}]})
        r = self.client.post(project.get_absolute_url(), {"notebook": SimpleUploadedFile("rendu.ipynb", nb.encode())})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(project.submissions.get().status, "passed")


class CourseManagementTests(TestCase):
    """Seul l'admin ajoute ou modifie les cours : un élève n'a aucun moyen d'y toucher."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)

    def test_student_cannot_reach_the_admin_or_edit_courses(self):
        from django.conf import settings
        student = get_user_model().objects.create_user("ama", password="Zx-9fT!kq2mW-ok")
        self.client.force_login(student)
        course = Course.objects.get(subject__slug="python", number=1)
        for path in (f"/{settings.ADMIN_URL}", f"/{settings.ADMIN_URL}learning/course/", f"/{settings.ADMIN_URL}learning/course/{course.pk}/change/"):
            r = self.client.get(path)
            self.assertIn(r.status_code, (302, 403, 404), path)
            self.assertNotIn(b"Modifier cours", r.content)
        before = course.title
        self.client.post(f"/{settings.ADMIN_URL}learning/course/{course.pk}/change/", {"title": "Piraté"})
        course.refresh_from_db()
        self.assertEqual(course.title, before)


class CohortAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_pilot", verbosity=0)

    def test_admin_sees_how_many_are_registered(self):
        from django.contrib import admin as dj_admin
        from . import admin_dashboard
        from .models import Cohort
        cohort = Cohort.objects.get(subject__slug="python")
        model_admin = dj_admin.site._registry[Cohort]
        self.assertEqual(model_admin.remplissage(cohort), "0 sur 15")
        cohort.enroll(get_user_model().objects.create_user("ama", password="Zx-9fT!kq2mW-ok"))
        self.assertEqual(model_admin.remplissage(cohort), "1 sur 15")
        card = next(c for c in admin_dashboard.build()["cards"] if c["label"] == "Cohortes ouvertes")
        self.assertEqual(card["note"], "1 inscrit(s) sur 15 places")
