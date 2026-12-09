import json

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout, update_session_auth_hash
from django.contrib.auth.views import PasswordResetView
from django.contrib.sessions.models import Session
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db.models import Count
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from django.utils import timezone

from . import grading, payments, security
from .forms import (AvatarForm, ClientAuthenticationForm, PreferencesForm, ProfileForm, SignupForm,
                    TuPasswordChangeForm)
from .ui import PARCOURS, TRACKS, badge_for, group_for
from .models import (Cohort, CohortFull, Course, Enrollment, Lesson, Order, Progress, Project,
                     Profile, QuizAttempt, Subject, SubjectPass, Submission, Unlock)


User = get_user_model()

# Regroupement des sujets sur la page d'accueil : (clé CSS, titre de l'onglet, slugs).
# Un sujet ajouté plus tard dans l'admin et absent d'ici apparaît dans le groupe « Autres ».
SUBJECT_GROUPS = [
    ("data", "Data", ["python", "sql", "excel", "power-bi", "tableau", "orange", "dataiku"]),
    ("web", "Web et design", ["html", "css", "javascript", "react", "figma", "design-system"]),
    ("logiciel", "Logiciel et objets", ["java", "arduino"]),
    ("infra", "Infrastructure", ["linux", "docker", "etl", "airflow", "terraform"]),
]

def _tiles():
    """Tous les sujets sous forme de tuiles, dans l'ordre des familles."""
    subjects = {s.slug: s for s in Subject.objects.annotate(n_courses=Count("courses"))}
    tiles = []
    for key, _title, slugs in SUBJECT_GROUPS:
        for slug in slugs:
            if slug in subjects:
                tiles.append({"subject": subjects[slug], "group": key, "badge": badge_for(subjects[slug])})
    grouped = {slug for _k, _t, slugs in SUBJECT_GROUPS for slug in slugs}
    for slug, subject in subjects.items():
        if slug not in grouped:
            tiles.append({"subject": subject, "group": "autres", "badge": subject.name[:2]})
    tabs = [(key, title) for key, title, _ in SUBJECT_GROUPS]
    if any(t["group"] == "autres" for t in tiles):
        tabs.append(("autres", "Autres"))
    return tiles, tabs


def home(request):
    tiles, _tabs = _tiles()
    published = [t for t in tiles if t["subject"].published]
    by_slug = {t["subject"].slug: t for t in published}
    featured = [by_slug[s] for s in settings.FEATURED_SUBJECTS if s in by_slug]
    featured = (featured + [t for t in published if t not in featured])[:settings.FEATURED_COUNT]
    cohorts = (Cohort.objects.filter(status=Cohort.OPEN, subject__published=True)
               .select_related("subject"))
    stats = {
        "courses": Course.objects.filter(subject__published=True).count(),
        "free": Course.objects.filter(subject__published=True,
                                      number__lte=settings.FREE_COURSES_PER_SUBJECT).count(),
        "capacity": settings.DEFAULT_COHORT_CAPACITY,
    }
    cohort = cohorts.first()
    pips = []
    if cohort:
        taken = min(cohort.seats_taken, cohort.capacity)
        pips = [True] * taken + [False] * (cohort.capacity - taken)
    return render(request, "learning/home.html", {
        "tiles": featured, "n_subjects": len(tiles), "cohort": cohort, "pips": pips, "stats": stats,
    })


def subject_list(request):
    tiles, tabs = _tiles()
    return render(request, "learning/subjects.html", {"tiles": tiles, "tabs": tabs})


def _locked(request, course):
    """Réponse « cours payant » (403) avec le bouton de paiement du pack."""
    subject = course.subject
    paid = Course.objects.filter(subject=subject).exclude(number__lte=getattr(settings, "FREE_COURSES_PER_SUBJECT", 2))
    return render(request, "learning/locked.html", {
        "course": course, "subject": subject, "contact": settings.CONTACT_PAYMENT, "discord": settings.DISCORD_INVITE_URL,
        "can_pay": payments.is_configured(), "price": subject.pack_price_eur, "n_paid": paid.count(),
    }, status=403)


def subject_detail(request, slug):
    subject = get_object_or_404(Subject, slug=slug, published=True)
    courses = []
    done = {}
    if request.user.is_authenticated:
        done = dict(Progress.objects.filter(user=request.user, lesson__course__subject=subject)
                    .values("lesson__course").annotate(n=Count("id")).values_list("lesson__course", "n"))
    for c in subject.courses.annotate(n_lessons=Count("lessons", distinct=True),
                                      n_projects=Count("projects", distinct=True),
                                      n_questions=Count("questions", distinct=True)).order_by("number"):
        courses.append({"course": c, "ok": c.user_can_access(request.user),
                        "done": done.get(c.pk, 0)})
    groups = track_groups(courses)
    cohorts = subject.cohorts.filter(status=Cohort.OPEN)
    enrolled = set()
    if request.user.is_authenticated:
        enrolled = set(request.user.enrollments.values_list("cohort_id", flat=True))
    return render(request, "learning/subject.html", {
        "subject": subject, "courses": courses, "groups": groups, "cohorts": cohorts, "enrolled": enrolled,
        "art_courses": [i["course"] for i in courses if i["course"].art],
        "free_count": settings.FREE_COURSES_PER_SUBJECT,
        "pack": _pack_offer(request.user, subject, courses),
    })


def _pack_offer(user, subject, items):
    """L'offre « tout débloquer » d'un sujet. None s'il n'y a aucun cours payant."""
    n_paid = sum(1 for i in items if not i["course"].is_free)
    if not n_paid:
        return None
    return {"price": subject.pack_price_eur, "n_paid": n_paid, "owned": subject.user_has_pack(user),
            "can_pay": payments.is_configured(), "contact": settings.CONTACT_PAYMENT}


def track_groups(items):
    """Range les cours d'un sujet par parcours. Un sujet sans parcours (tous « tronc commun ») reste en liste simple.

    Chaque groupe donne ses totaux ; les branches ajoutent aussi ceux du tronc commun, car on suit les deux.
    """
    if not any(i["course"].track != Course.CORE for i in items):
        return []

    def totals(rows):
        return {"courses": len(rows),
                "lessons": sum(r["course"].n_lessons for r in rows),
                "projects": sum(r["course"].n_projects for r in rows),
                "questions": sum(r["course"].n_questions for r in rows)}

    core = [i for i in items if i["course"].track == Course.CORE]
    groups = []
    for key, title, intro in TRACKS:
        rows = [i for i in items if i["course"].track == key]
        group = {"key": key, "title": title, "intro": intro, "items": rows, "totals": totals(rows), "soon": not rows}
        if key != Course.CORE and rows:
            group["with_core"] = totals(core + rows)
        groups.append(group)
    return groups


def project_states(user, course):
    """Pour chaque projet du cours : son état pour cet élève.

    passed = validé, pending = rendu en attente du formateur, failed = dernier rendu à revoir,
    open = à faire maintenant, locked = on doit d'abord valider le projet précédent.
    """
    latest, passed = {}, set()
    for sub in Submission.objects.filter(user=user, project__course=course):  # du plus récent au plus ancien
        latest.setdefault(sub.project_id, sub)
        if sub.status == Submission.PASSED:
            passed.add(sub.project_id)
    states, previous_ok = [], True
    for p in course.projects.all():
        if p.pk in passed:
            state = "passed"
        elif not previous_ok:
            state = "locked"
        else:
            last = latest.get(p.pk)
            state = last.status if last else "open"
        states.append({"project": p, "state": state, "last": latest.get(p.pk)})
        previous_ok = p.pk in passed
    return states


@login_required
def course_detail(request, slug, number):
    course = get_object_or_404(Course.objects.select_related("subject"), subject__slug=slug, number=number)
    if not course.user_can_access(request.user):
        return _locked(request, course)
    lessons = list(course.lessons.all())
    done = set(Progress.objects.filter(user=request.user, lesson__course=course)
               .values_list("lesson_id", flat=True))
    projects = project_states(request.user, course)
    last_attempt = QuizAttempt.objects.filter(user=request.user, course=course).first()
    return render(request, "learning/course.html", {
        "course": course, "lessons": lessons, "done": done, "projects": projects,
        "projects_passed": sum(1 for p in projects if p["state"] == "passed"),
        "last_attempt": last_attempt, "has_quiz": course.questions.exists(),
    })


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project.objects.select_related("course__subject"), pk=pk)
    course = project.course
    if not course.user_can_access(request.user):
        return _locked(request, course)
    states = project_states(request.user, course)
    current = next(st for st in states if st["project"].pk == project.pk)
    if current["state"] == "locked":
        messages.error(request, "Valide d'abord le projet précédent pour ouvrir celui-ci.")
        return redirect(course)
    idx = states.index(current)
    next_project = states[idx + 1]["project"] if idx + 1 < len(states) else None
    history = list(project.submissions.filter(user=request.user)[:5])

    if request.method == "POST":
        return _handle_submission(request, project, history, current, next_project)
    return render(request, "learning/project.html", {
        "project": project, "course": course, "state": current["state"], "history": history,
        "next_project": next_project, "latest": history[0] if history else None,
    })


def _handle_submission(request, project, history, current, next_project):
    course = project.course
    if current["state"] == "passed":
        messages.info(request, "Ce projet est déjà validé.")
        return redirect(project)
    if security.hits("submit", str(request.user.pk)) >= settings.SUBMISSIONS_MAX_PER_HOUR:
        messages.error(request, "Trop de rendus en peu de temps. Réessaie dans un moment.")
        return redirect(project)

    note = request.POST.get("note", "").strip()[:2000]
    upload = request.FILES.get("notebook")
    raw = ""

    def again(error):
        messages.error(request, error)
        return render(request, "learning/project.html", {
            "project": project, "course": course, "state": current["state"], "history": history,
            "next_project": next_project, "latest": history[0] if history else None, "note": note,
        }, status=400)

    if upload:
        if upload.size > settings.MAX_NOTEBOOK_BYTES:
            return again("Le fichier dépasse 2 Mo. Garde seulement les résultats utiles.")
        if not upload.name.lower().endswith(".ipynb"):
            return again("Dépose un fichier de notebook, qui se termine par .ipynb.")
        try:
            raw = upload.read().decode("utf-8")
        except UnicodeDecodeError:
            return again("Ce fichier n'est pas un notebook valide (.ipynb).")
    elif project.is_auto:
        return again("Choisis ton notebook (.ipynb) avant de l'envoyer.")
    elif not note:
        return again("Ajoute un fichier ou un lien vers ton travail.")

    status, feedback = Submission.PENDING, []
    if project.is_auto:
        try:
            ok, feedback = grading.grade_notebook(raw, project.checks)
        except grading.NotebookError as exc:
            return again(str(exc))
        status = Submission.PASSED if ok else Submission.FAILED

    security.add_hit("submit", str(request.user.pk), 60 * 60)
    Submission.objects.create(user=request.user, project=project, notebook=raw, note=note,
                              status=status, feedback=feedback)
    if status == Submission.PASSED:
        messages.success(request, "Bravo, projet validé !")
    elif status == Submission.FAILED:
        messages.error(request, "Pas encore : regarde les points à corriger ci-dessous.")
    else:
        messages.success(request, "Rendu reçu. Il sera relu et validé par le formateur.")
    return redirect(project)


@login_required
def lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related("course__subject"), pk=pk)
    course = lesson.course
    if not course.user_can_access(request.user):
        return _locked(request, course)
    lessons = list(course.lessons.all())
    idx = lessons.index(lesson)
    nxt = lessons[idx + 1] if idx < len(lessons) - 1 else None
    if request.method == "POST":
        Progress.objects.get_or_create(user=request.user, lesson=lesson)
        messages.success(request, "Leçon terminée. Bravo !")
        return redirect(nxt if nxt else course)
    done_ids = set(Progress.objects.filter(user=request.user, lesson__course=course)
                   .values_list("lesson_id", flat=True))
    return render(request, "learning/lesson.html", {
        "lesson": lesson, "course": course, "next": nxt,
        "prev": lessons[idx - 1] if idx > 0 else None,
        "objectives": lesson.objective_list(),
        "is_done": lesson.pk in done_ids,
        "menu": [{"lesson": l, "done": l.pk in done_ids, "current": l.pk == lesson.pk} for l in lessons],
        "done_count": len(done_ids), "total": len(lessons),
    })


@login_required
def quiz(request, slug, number):
    course = get_object_or_404(Course, subject__slug=slug, number=number)
    if not course.user_can_access(request.user):
        return _locked(request, course)
    questions = list(course.questions.prefetch_related("choices"))
    if request.method == "POST":
        results, score = [], 0
        for q in questions:
            picked = request.POST.get(f"q{q.pk}")
            correct = [c for c in q.choices.all() if c.is_correct]
            ok = bool(picked) and any(str(c.pk) == picked for c in correct)
            score += ok
            results.append({"question": q, "picked": picked, "ok": ok, "correct": correct})
        QuizAttempt.objects.create(user=request.user, course=course, score=score, total=len(questions))
        return render(request, "learning/quiz_result.html", {
            "course": course, "results": results, "score": score, "total": len(questions),
        })
    return render(request, "learning/quiz.html", {"course": course, "questions": questions})


@login_required
@require_POST
def enroll(request, pk):
    cohort = get_object_or_404(Cohort, pk=pk)
    try:
        created = cohort.enroll(request.user)
    except CohortFull as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, "Tu es inscrit(e) à la cohorte." if created else "Tu es déjà inscrit(e).")
    return redirect(cohort.subject)


class ThrottledLoginView(LoginView):
    """Connexion avec blocage temporaire après trop d'échecs (voir security.py)."""

    authentication_form = ClientAuthenticationForm

    def post(self, request, *args, **kwargs):
        if security.login_locked(request, request.POST.get("username", "")):
            messages.error(request, "Trop de tentatives. Réessaie dans quelques minutes.")
            form = self.get_form_class()(request)
            return self.render_to_response(self.get_context_data(form=form), status=429)
        return super().post(request, *args, **kwargs)


def signup(request):
    ip = security.client_ip(request)
    if request.method == "POST" and security.hits("signup", ip) >= settings.SIGNUP_MAX_PER_HOUR:
        messages.error(request, "Trop d'inscriptions depuis cette connexion. Réessaie plus tard.")
        return render(request, "registration/signup.html", {"form": SignupForm()}, status=429)
    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        security.add_hit("signup", ip, 60 * 60)
        login(request, user)
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})


# ---------- Paiement ----------

@login_required
@require_POST
def checkout(request, slug, number):
    course = get_object_or_404(Course.objects.select_related("subject"), subject__slug=slug, number=number)
    if course.user_can_access(request.user):
        return redirect(course)
    if not payments.is_configured():
        messages.error(request, "Le paiement en ligne n'est pas encore ouvert. " + settings.CONTACT_PAYMENT)
        return redirect(course.subject)
    order = (Order.objects.filter(user=request.user, course=course, status=Order.PENDING)
             .exclude(provider_url="").first())
    if order is None:
        order = Order.objects.create(user=request.user, course=course, amount=course.price_eur)
        try:
            payments.start_checkout(order)
        except payments.PaymentError as exc:
            order.status = Order.FAILED
            order.save(update_fields=["status"])
            messages.error(request, str(exc))
            return redirect(course.subject)
    # Page intermédiaire : la politique de sécurité (form-action 'self') interdit qu'un formulaire
    # nous renvoie directement vers un site externe, alors on affiche un simple lien.
    return redirect("payment_page", reference=order.reference)


@login_required
@require_POST
def checkout_pack(request, slug):
    """Achat du pack d'un sujet : un seul paiement pour tous ses cours payants."""
    subject = get_object_or_404(Subject, slug=slug, published=True)
    if subject.user_has_pack(request.user):
        return redirect(subject)
    if not payments.is_configured():
        messages.error(request, "Le paiement en ligne n'est pas encore ouvert. " + settings.CONTACT_PAYMENT)
        return redirect(subject)
    order = (Order.objects.filter(user=request.user, subject=subject, course=None, status=Order.PENDING)
             .exclude(provider_url="").first())
    if order is None:
        order = Order.objects.create(user=request.user, subject=subject, amount=subject.pack_price_eur)
        try:
            payments.start_checkout(order)
        except payments.PaymentError as exc:
            order.status = Order.FAILED
            order.save(update_fields=["status"])
            messages.error(request, str(exc))
            return redirect(subject)
    return redirect("payment_page", reference=order.reference)


_ORDER_RELATED = ("course__subject", "subject")


@login_required
def payment_page(request, reference):
    order = get_object_or_404(Order.objects.select_related(*_ORDER_RELATED), reference=reference,
                              user=request.user)
    if order.status == Order.PAID:
        return redirect(order.get_target_url())
    return render(request, "learning/payment.html", {"order": order, "course": order.course})


@login_required
def payment_return(request):
    """Retour du client après le paiement : on vérifie auprès de PayPal, pas dans l'adresse."""
    order = get_object_or_404(Order.objects.select_related(*_ORDER_RELATED),
                              reference=request.GET.get("order", ""), user=request.user)
    try:
        status = payments.settle(order)
    except payments.PaymentError as exc:
        messages.error(request, str(exc))
        return redirect("payment_page", reference=order.reference)
    if status == Order.PAID:
        messages.success(request, "Paiement reçu. Tous les cours du pack sont débloqués, bon apprentissage !"
                         if order.is_pack else "Paiement reçu. Le cours est débloqué, bon apprentissage !")
        return redirect(order.get_target_url())
    if status == Order.FAILED:
        messages.error(request, "Le paiement n'a pas abouti. Tu peux réessayer.")
        return redirect(order.target_subject)
    messages.info(request, "Ton paiement n'est pas encore confirmé. Patiente un instant puis actualise la page.")
    return redirect("payment_page", reference=order.reference)


def _webhook_order_id(event):
    """Identifiant de la commande PayPal visée par la notification (ou chaîne vide)."""
    if not isinstance(event, dict):
        return ""
    resource = event.get("resource")
    if not isinstance(resource, dict):
        return ""
    if str(event.get("event_type", "")).startswith("PAYMENT.CAPTURE"):
        related = (resource.get("supplementary_data") or {}).get("related_ids") or {}
        return str(related.get("order_id", "")) if isinstance(related, dict) else ""
    return str(resource.get("id", ""))


@csrf_exempt
@require_POST
def payment_webhook(request):
    """Notification de PayPal. Elle sert seulement de signal : la vraie vérification se fait
    en interrogeant PayPal (voir payments.settle), donc une fausse notification est sans effet."""
    if len(request.body) > 100_000:
        return HttpResponseBadRequest()
    try:
        event = json.loads(request.body)
    except ValueError:
        return HttpResponseBadRequest()
    provider_id = _webhook_order_id(event)
    order = Order.objects.filter(provider_id=provider_id, status=Order.PENDING).first() if provider_id else None
    if order:
        try:
            payments.settle(order)
        except payments.PaymentError:
            return HttpResponse(status=503)  # PayPal réessaiera plus tard
    return HttpResponse("ok")


def subject_progress(user):
    """slug du sujet -> {done, total}, en leçons terminées par l'élève (0 si anonyme)."""
    totals = dict(Lesson.objects.values_list("course__subject__slug").annotate(n=Count("pk")))
    done = {}
    if user.is_authenticated:
        done = dict(Progress.objects.filter(user=user)
                    .values_list("lesson__course__subject__slug").annotate(n=Count("pk")))
    return {slug: {"done": done.get(slug, 0), "total": total} for slug, total in totals.items()}


def roadmap(request):
    subjects = {s.slug: s for s in Subject.objects.filter(published=True)}
    prog = subject_progress(request.user)
    tracks = []
    for key, title, goal, slugs in PARCOURS:
        steps = []
        for slug in slugs:
            if slug not in subjects:
                continue
            p = prog.get(slug, {"done": 0, "total": 0})
            steps.append({"subject": subjects[slug], "badge": badge_for(subjects[slug]),
                          "group": group_for(subjects[slug]), **p})
        done = sum(1 for st in steps if st["total"] and st["done"] >= st["total"])
        tracks.append({"key": key, "title": title, "goal": goal, "steps": steps, "finished": done})
    return render(request, "learning/roadmap.html", {"tracks": tracks})


@login_required
def my_space(request):
    user = request.user
    prog = subject_progress(user)
    subjects = {s.slug: s for s in Subject.objects.filter(published=True)}
    started = []
    for slug, p in prog.items():
        if p["done"] and slug in subjects:
            started.append({"subject": subjects[slug], "badge": badge_for(subjects[slug]),
                            "group": group_for(subjects[slug]), **p})
    started.sort(key=lambda x: x["subject"].order)

    # « Reprendre là où tu t'es arrêté » : première leçon non terminée du dernier cours travaillé.
    resume = None
    last = (Progress.objects.filter(user=user).select_related("lesson__course__subject")
            .order_by("-done_at").first())
    if last:
        course = last.lesson.course
        done_ids = set(Progress.objects.filter(user=user, lesson__course=course).values_list("lesson_id", flat=True))
        for lesson in course.lessons.all():
            if lesson.pk not in done_ids and course.user_can_access(user):
                resume = lesson
                break

    projects = (Submission.objects.filter(user=user).select_related("project__course__subject")
                .order_by("-created"))
    passed, waiting, seen = [], [], set()
    for sub in projects:
        if sub.project_id in seen:
            continue
        seen.add(sub.project_id)
        if sub.status == Submission.PASSED:
            passed.append(sub)
        elif sub.status == Submission.PENDING:
            waiting.append(sub)
    cohorts = Enrollment.objects.filter(user=user).select_related("cohort__subject")
    unlocked = Unlock.objects.filter(user=user).select_related("course__subject")
    packs = SubjectPass.objects.filter(user=user).select_related("subject")
    return _account(request, "account/dashboard.html", "my_space",
                    started=started, resume=resume, passed=passed, waiting=waiting,
                    cohorts=cohorts, unlocked=unlocked, packs=packs,
                    lessons_done=Progress.objects.filter(user=user).count())


# ---------- Cookies ----------

COOKIE_CHOICES = {"all", "essential"}


def cookies(request):
    """Page « Confidentialité et cookies » + enregistrement du choix (accepter / refuser)."""
    if request.method == "POST":
        choice = request.POST.get("choice")
        if choice not in COOKIE_CHOICES:
            return HttpResponseBadRequest("Choix inconnu.")
        target = request.POST.get("next", "")
        if not url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()},
                                               require_https=request.is_secure()):
            target = reverse("cookies")
        response = redirect(target)
        response.set_cookie(settings.COOKIE_CONSENT_NAME, choice, max_age=settings.COOKIE_CONSENT_MAX_AGE,
                            samesite="Lax", secure=not settings.DEBUG, httponly=True)
        return response
    return render(request, "learning/cookies.html")


# ---------- Mon espace ----------

ACCOUNT_SECTIONS = [
    ("my_space", "Tableau de bord"),
    ("account_profile", "Informations personnelles"),
    ("account_security", "Sécurité"),
    ("account_preferences", "Préférences"),
]


def _account(request, template, active, **context):
    return render(request, template, {"sections": ACCOUNT_SECTIONS, "active": active, **context})


@login_required
def account_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST" and request.POST.get("action") in ("avatar", "avatar_remove"):
        avatar_form = AvatarForm(request.POST, request.FILES) if request.POST["action"] == "avatar" else AvatarForm()
        if request.POST["action"] == "avatar_remove":
            if profile.avatar:
                profile.avatar.delete(save=True)
            messages.success(request, "Ta photo a été retirée.")
            return redirect("account_profile")
        if avatar_form.is_valid():
            avatar_form.save(profile)
            messages.success(request, "Ta photo est à jour.")
            return redirect("account_profile")
        form = ProfileForm(instance=User.objects.get(pk=request.user.pk))
        return _account(request, "account/profile.html", "account_profile", form=form, avatar_form=avatar_form)
    user = User.objects.get(pk=request.user.pk)  # copie : la barre du haut garde l'ancien nom tant que ce n'est pas validé
    form = ProfileForm(request.POST or None, instance=user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Tes informations sont à jour.")
        return redirect("account_profile")
    return _account(request, "account/profile.html", "account_profile", form=form, avatar_form=AvatarForm())


@login_required
def account_security(request):
    if request.method == "POST" and request.POST.get("action") == "logout_all":
        mine = str(request.user.pk)
        for session in Session.objects.filter(expire_date__gte=timezone.now()):
            if session.get_decoded().get("_auth_user_id") == mine:
                session.delete()
        logout(request)
        messages.success(request, "Tu es déconnecté de tous tes appareils. Reconnecte-toi pour continuer.")
        return redirect("login")
    form = TuPasswordChangeForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        update_session_auth_hash(request, form.user)  # on reste connecté ici, les autres appareils sont déconnectés
        messages.success(request, "Ton mot de passe a changé.")
        return redirect("account_security")
    return _account(request, "account/security.html", "account_security", form=form)


@login_required
def account_preferences(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    form = PreferencesForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Préférences enregistrées.")
        return redirect("account_preferences")
    return _account(request, "account/preferences.html", "account_preferences", form=form)


# ---------- Mot de passe oublié ----------

class ThrottledPasswordResetView(PasswordResetView):
    """Limite les demandes par adresse IP pour éviter qu'on utilise le site pour inonder une boîte mail."""

    template_name = "registration/password_reset_form.html"
    email_template_name = "registration/password_reset_email.txt"
    subject_template_name = "registration/password_reset_subject.txt"
    success_url = reverse_lazy("password_reset_done")

    def post(self, request, *args, **kwargs):
        if security.hits("reset", security.client_ip(request)) >= settings.PASSWORD_RESET_MAX_PER_HOUR:
            messages.error(request, "Trop de demandes. Réessaie dans une heure.")
            return self.render_to_response(self.get_context_data(form=self.get_form_class()()), status=429)
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        security.add_hit("reset", security.client_ip(self.request), 60 * 60)
        return super().form_valid(form)
