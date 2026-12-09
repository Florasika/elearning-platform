"""Organisation du sujet Python en parcours : tronc commun, développeur, data analyst, data engineer.

- cours 1 et 2 : tronc commun (gratuits) ;
- cours 3 à 5 : branche développeur ;
- cours 6 à 10 : branche data analyst (les anciens cours 1 à 5 « pandas, visualiser… ») ;
- la branche data engineer viendra ensuite.

Tout est idempotent : on ne crée que ce qui manque et on ne remplace jamais un texte que tu as déjà modifié.
"""
from learning.models import Choice, Course, Lesson, Project, Question
from learning.python_core import COURSE_1, COURSE_2
from learning.python_dev import COURSE_3, COURSE_4, COURSE_5

import re

TODO = "*Contenu à rédiger.*"
PLACEHOLDER_BRIEFS = {"", "*Énoncé à rédiger.*"}

# Les anciens cours 1 à 5 (avant le découpage en parcours), reconnus par leur titre.
LEGACY_TITLES = ["Python et pandas", "Visualiser", "Collecter des données",
                 "Machine learning, les bases", "Segmenter et présenter"]
LEGACY_ART = ["tables", "charts", "scrape", "model", "segments"]
LEGACY_OFFSET = len(LEGACY_TITLES)

DEV_AND_CORE = [COURSE_1, COURSE_2, COURSE_3, COURSE_4, COURSE_5]


def shift_legacy(subject):
    """Pousse les anciens cours data (1 à 5) en 6 à 10. Retourne le nombre de cours déplacés."""
    old = list(subject.courses.filter(number__lte=LEGACY_OFFSET).order_by("-number"))
    legacy = [c for c in old if c.title == LEGACY_TITLES[c.number - 1]]
    moved = 0
    for course in legacy:  # du plus grand au plus petit : la place est toujours libre
        target = course.number + LEGACY_OFFSET
        if subject.courses.filter(number=target).exists():
            continue
        course.number = target
        course.track = Course.DATA
        course.art = LEGACY_ART[target - LEGACY_OFFSET - 1]
        course.save(update_fields=["number", "track", "art"])
        moved += 1
    return moved


def tag_legacy(subject):
    """Range les cours data (6 à 10) dans leur parcours et leur donne une illustration."""
    for i, art in enumerate(LEGACY_ART):
        Course.objects.filter(subject=subject, number=LEGACY_OFFSET + 1 + i, title=LEGACY_TITLES[i]).update(
            track=Course.DATA, art=art)


def starter_code(brief):
    """Le premier bloc ```python de l'énoncé (les données du projet), sinon une cellule vide."""
    found = re.search(r"```python\n(.*?)```", brief, re.S)
    return found.group(1) if found else "# Écris ton code ici\n"


def _fill_questions(course, quiz):
    if course.questions.exists():
        return
    for text, expl, choices in quiz:
        q = Question.objects.create(course=course, text=text, explanation=expl)
        for ctext, ok in choices:
            Choice.objects.create(question=q, text=ctext, is_correct=ok)


def seed_courses(subject):
    """Crée ou complète les cours du tronc commun et de la branche dev. Retourne (cours, leçons, projets)."""
    made = [0, 0, 0]
    for spec in DEV_AND_CORE:
        course, created = Course.objects.get_or_create(
            subject=subject, number=spec["number"],
            defaults={"title": spec["title"], "summary": spec["summary"], "track": spec["track"], "art": spec["art"]})
        made[0] += created
        if not created and course.title == spec["title"] and not course.art:
            course.track, course.art = spec["track"], spec["art"]
            course.save(update_fields=["track", "art"])
        for order, data in enumerate(spec["lessons"], start=1):
            lesson, new = Lesson.objects.get_or_create(
                course=course, order=order,
                defaults={"title": data["title"], "body": data["body"], "minutes": data["minutes"],
                          "level": data["level"], "objectives": data["objectives"]})
            made[1] += new
            if not new and lesson.body in ("", TODO):
                lesson.title, lesson.body, lesson.minutes = data["title"], data["body"], data["minutes"]
                lesson.level, lesson.objectives = data["level"], data["objectives"]
                lesson.save()
        for order, data in enumerate(spec["projects"], start=1):
            project, new = Project.objects.get_or_create(
                course=course, order=order,
                defaults={"title": data["title"], "brief": data["brief"], "checks": data["checks"],
                          "in_browser": True, "starter": starter_code(data["brief"])})
            made[2] += new
            if not new and not project.in_browser and not project.starter and project.checks == data["checks"]:
                project.in_browser, project.starter = True, starter_code(project.brief)  # projet resté tel quel
                project.save(update_fields=["in_browser", "starter"])
            if not new and project.brief in PLACEHOLDER_BRIEFS and not project.checks:
                project.title, project.brief, project.checks = data["title"], data["brief"], data["checks"]
                project.in_browser, project.starter = True, starter_code(data["brief"])
                project.save()
        _fill_questions(course, spec["quiz"])
    return tuple(made)
