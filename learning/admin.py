from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.db.models import Count

from . import admin_dashboard
from .models import (Choice, Cohort, Course, Enrollment, Lesson, Order, Progress, Project,
                     Question, QuizAttempt, Subject, SubjectPass, Submission, Unlock)

# Habillage et tableau de bord de l'admin (distincts de l'espace élève)
admin.site.site_header = "Elearning · administration"
admin.site.site_title = "Administration Elearning"
admin.site.index_title = "Tableau de bord"

_each_context = admin.site.each_context


def _each_context_with_dashboard(request):
    context = _each_context(request)
    context["dashboard"] = admin_dashboard.build  # appelé seulement par la page d'accueil de l'admin
    return context


admin.site.each_context = _each_context_with_dashboard

User = get_user_model()
admin.site.unregister(User)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Liste des comptes avec la progression de chacun."""

    list_display = ("username", "email", "role", "lessons_done", "date_joined", "last_login", "is_active")
    list_filter = ("is_staff", "is_active", "date_joined")
    search_fields = ("username", "email")
    date_hierarchy = "date_joined"
    actions = ["deactivate", "activate"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_done=Count("progress", distinct=True))

    @admin.display(description="Rôle")
    def role(self, user):
        return "Administrateur" if user.is_staff or user.is_superuser else "Élève"

    @admin.display(description="Leçons terminées", ordering="_done")
    def lessons_done(self, user):
        return user._done

    @admin.action(description="Désactiver les comptes sélectionnés")
    def deactivate(self, request, queryset):
        queryset.exclude(pk=request.user.pk).update(is_active=False)

    @admin.action(description="Réactiver les comptes sélectionnés")
    def activate(self, request, queryset):
        queryset.update(is_active=True)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "published", "pack_price")
    list_editable = ("order", "published", "pack_price")
    prepopulated_fields = {"slug": ("name",)}


class LessonInline(admin.StackedInline):
    model = Lesson
    extra = 0


class ProjectInline(admin.StackedInline):
    model = Project
    extra = 0


class QuestionInline(admin.StackedInline):
    """Les questions du quiz se modifient ici ; les choix de réponse, dans « Questions de quiz »."""

    model = Question
    extra = 0
    show_change_link = True


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("subject", "number", "title", "track", "price", "lesson_count", "question_count")
    list_filter = ("subject", "track")
    search_fields = ("title",)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_lessons=Count("lessons", distinct=True), _questions=Count("questions", distinct=True))

    @admin.display(description="Leçons", ordering="_lessons")
    def lesson_count(self, course):
        return course._lessons

    @admin.display(description="Questions", ordering="_questions")
    def question_count(self, course):
        return course._questions
    inlines = [LessonInline, ProjectInline, QuestionInline]


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "course")
    list_filter = ("course__subject",)
    inlines = [ChoiceInline]


class EnrollmentInline(admin.TabularInline):
    model = Enrollment
    extra = 0
    raw_id_fields = ("user",)
    readonly_fields = ("created",)


@admin.register(Cohort)
class CohortAdmin(admin.ModelAdmin):
    list_display = ("name", "subject", "remplissage", "status", "start_date")
    list_filter = ("subject", "status")
    inlines = [EnrollmentInline]

    @admin.display(description="Inscrits")
    def remplissage(self, cohort):
        return f"{cohort.seats_taken} sur {cohort.capacity}"


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("user", "cohort", "created")
    list_filter = ("cohort__subject", "cohort")
    search_fields = ("user__username", "user__email")
    raw_id_fields = ("user",)


@admin.register(SubjectPass)
class SubjectPassAdmin(admin.ModelAdmin):
    """Pack d'un sujet : se crée tout seul après un paiement PayPal. Tu peux aussi en offrir un à la main."""

    list_display = ("user", "subject", "payment_note", "created")
    list_filter = ("subject",)
    search_fields = ("user__username", "user__email", "payment_note")
    raw_id_fields = ("user",)


@admin.register(Unlock)
class UnlockAdmin(admin.ModelAdmin):
    """Pour débloquer un cours payant après un paiement : ajouter une ligne ici."""

    list_display = ("user", "course", "payment_note", "created")
    search_fields = ("user__username", "user__email", "payment_note")
    autocomplete_fields = ()
    raw_id_fields = ("user",)


admin.site.register(Progress)
admin.site.register(QuizAttempt)


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    """Rendus des élèves. Pour un projet corrigé par toi : ouvre le rendu, change le statut en
    « Validé » (ou « À revoir ») et enregistre ; l'élève passe alors au projet suivant."""

    list_display = ("user", "project", "status", "created")
    list_filter = ("status", "project__course__subject")
    list_editable = ("status",)
    search_fields = ("user__username", "project__title")
    raw_id_fields = ("user", "project")
    readonly_fields = ("feedback", "created")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("user", "achat", "amount", "status", "created", "paid_at")
    list_filter = ("status",)
    search_fields = ("user__username", "reference", "provider_id")
    readonly_fields = ("reference", "provider_id", "provider_url", "created", "paid_at")

    @admin.display(description="Achat")
    def achat(self, order):
        return order.label
