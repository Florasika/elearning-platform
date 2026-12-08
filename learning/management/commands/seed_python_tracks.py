"""Range le sujet Python en parcours (tronc commun, développeur, data) et charge les cours rédigés.

Usage : python manage.py seed_python_tracks
Peut être relancée sans risque : elle ne crée que ce qui manque.
"""
from django.core.management.base import BaseCommand

from learning.models import Subject
from learning.python_tracks import seed_courses, shift_legacy, tag_legacy


class Command(BaseCommand):
    help = "Organise Python en parcours : tronc commun, développeur, data analyst."

    def handle(self, *args, **options):
        subject = Subject.objects.get(slug="python")
        moved = shift_legacy(subject)
        tag_legacy(subject)
        courses, lessons, projects = seed_courses(subject)
        self.stdout.write(self.style.SUCCESS(
            f"Python : {moved} ancien(s) cours déplacé(s) vers la branche data, "
            f"{courses} cours, {lessons} leçons et {projects} projets créés."))
