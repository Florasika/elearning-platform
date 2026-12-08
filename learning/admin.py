from django.contrib import admin

from .models import (Choice, Cohort, Course, Enrollment, Lesson, Order, Progress, Project,
                     Question, QuizAttempt, Subject, Submission, Unlock)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "published")
    list_editable = ("order", "published")
    prepopulated_fields = {"slug": ("name",)}


class LessonInline(admin.StackedInline):
    model = Lesson
    extra = 0


class ProjectInline(admin.StackedInline):
    model = Project
    extra = 0


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("subject", "number", "title", "price")
    list_filter = ("subject",)
    inlines = [LessonInline, ProjectInline]


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "course")
    list_filter = ("course__subject",)
    inlines = [ChoiceInline]


@admin.register(Cohort)
class CohortAdmin(admin.ModelAdmin):
    list_display = ("name", "subject", "capacity", "seats_taken", "status", "start_date")
    list_filter = ("subject", "status")


@admin.register(Unlock)
class UnlockAdmin(admin.ModelAdmin):
    """Pour débloquer un cours payant après un paiement : ajouter une ligne ici."""

    list_display = ("user", "course", "payment_note", "created")
    search_fields = ("user__username", "user__email", "payment_note")
    autocomplete_fields = ()
    raw_id_fields = ("user",)


admin.site.register(Enrollment)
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
    list_display = ("user", "course", "amount", "status", "created", "paid_at")
    list_filter = ("status",)
    search_fields = ("user__username", "reference", "provider_id")
    readonly_fields = ("reference", "provider_id", "provider_url", "created", "paid_at")
