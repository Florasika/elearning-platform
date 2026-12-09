"""Tableau de bord de l'admin : chiffres clés, inscriptions des 14 derniers jours, raccourcis."""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Count, F, Sum
from django.db.models.functions import TruncDate
from django.urls import reverse
from django.utils import timezone

from .models import (Cohort, Course, Enrollment, Lesson, Order, Progress, Question, QuizAttempt,
                     Subject, Submission)


def build():
    User = get_user_model()
    now = timezone.now()
    students = User.objects.filter(is_staff=False, is_superuser=False)
    week = now - timedelta(days=7)

    per_day = {row["day"]: row["n"] for row in
               students.filter(date_joined__gte=now - timedelta(days=13)).annotate(day=TruncDate("date_joined"))
               .values("day").annotate(n=Count("id"))}
    days = [(now - timedelta(days=i)).date() for i in range(13, -1, -1)]
    counts = [per_day.get(d, 0) for d in days]
    top = max(counts) or 1
    chart = [{"label": d.strftime("%d/%m"), "n": n, "height": round(8 + 92 * n / top) if n else 4}
             for d, n in zip(days, counts)]

    paid = Order.objects.filter(status=Order.PAID)
    revenue = paid.aggregate(total=Sum("amount"))["total"] or 0
    pending = Submission.objects.filter(status=Submission.PENDING).count()
    full = sum(1 for c in Cohort.objects.filter(status=Cohort.OPEN) if c.is_full)

    attempts = QuizAttempt.objects.filter(total__gt=0)
    avg = attempts.aggregate(a=Sum("score"), b=Sum("total"))
    success = round(100 * avg["a"] / avg["b"]) if avg["b"] else None
    open_cohorts = Cohort.objects.filter(status=Cohort.OPEN)
    registered = sum(c.seats_taken for c in open_cohorts)
    places = sum(c.capacity for c in open_cohorts)

    # Leçons terminées par sujet (les 6 plus suivis)
    by_subject = list(Subject.objects.annotate(n=Count("courses__lessons__progress"))
                      .filter(n__gt=0).order_by("-n").values("name", "n")[:6])
    most = max((row["n"] for row in by_subject), default=1)
    popular = [{"name": row["name"], "n": row["n"], "width": max(6, round(100 * row["n"] / most))} for row in by_subject]

    def link(name, *args):
        return reverse(name, args=args)

    return {
        "cards": [
            {"label": "Élèves inscrits", "value": students.count(), "note": f"+{students.filter(date_joined__gte=week).count()} cette semaine"},
            {"label": "Actifs sur 7 jours", "value": students.filter(last_login__gte=week).count(), "note": "connectés récemment"},
            {"label": "Inscrits en cohorte", "value": Enrollment.objects.count(), "note": f"{full} cohorte(s) complète(s)"},
            {"label": "Rendus à corriger", "value": pending, "note": "projets en attente", "alert": pending > 0},
            {"label": "Ventes", "value": f"{revenue:.2f} €", "note": f"{paid.count()} paiement(s) confirmé(s)"},
            {"label": "Réussite aux quiz", "value": f"{success} %" if success is not None else "—", "note": "moyenne de tous les quiz"},
            {"label": "Cohortes ouvertes", "value": open_cohorts.count(), "note": f"{registered} inscrit(s) sur {places} places"},
            {"label": "Quiz passés", "value": QuizAttempt.objects.count(), "note": f"{Progress.objects.count()} leçons terminées"},
        ],
        "content": [
            ("Sujets", Subject.objects.count()), ("Cours", Course.objects.count()),
            ("Leçons", Lesson.objects.count()), ("Questions de quiz", Question.objects.count()),
        ],
        "chart": chart,
        "popular": popular,
        "chart_total": sum(counts),
        "shortcuts": [
            {"label": "Voir les utilisateurs", "url": link("admin:auth_user_changelist"), "hint": "Comptes, progression, accès"},
            {"label": "Ajouter un cours", "url": link("admin:learning_course_add"), "hint": "Avec leçons et projets"},
            {"label": "Ajouter une question de quiz", "url": link("admin:learning_question_add"), "hint": "Choix et bonne réponse"},
            {"label": "Corriger les rendus", "url": link("admin:learning_submission_changelist") + "?status__exact=pending", "hint": f"{pending} en attente"},
            {"label": "Gérer les cohortes", "url": link("admin:learning_cohort_changelist"), "hint": "Places et dates de début"},
            {"label": "Débloquer un cours payant", "url": link("admin:learning_unlock_add"), "hint": "Après un paiement hors PayPal"},
        ],
    }
