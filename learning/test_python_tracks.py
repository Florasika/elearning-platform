"""Le sujet Python rangé en parcours : structure, volumes, et projets réellement faisables."""
import json
import subprocess
import sys
import tempfile

from django.core.management import call_command
from django.test import TestCase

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
