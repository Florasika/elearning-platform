from decimal import Decimal

from django.conf import settings
from django.db import models, transaction
from django.urls import reverse


class CohortFull(Exception):
    """La cohorte a atteint son quota de places."""


class Subject(models.Model):
    name = models.CharField("nom", max_length=80)
    slug = models.SlugField(unique=True)
    description = models.TextField("description", blank=True)
    order = models.PositiveSmallIntegerField("ordre", default=0)
    published = models.BooleanField("publié", default=False)

    class Meta:
        verbose_name = "sujet"
        verbose_name_plural = "sujets"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("subject", args=[self.slug])


class Course(models.Model):
    """Un cours = un module d'un sujet (Python – Cours 1, Cours 2…)."""

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="courses")
    CORE, DEV, DATA, ENG = "core", "dev", "data", "eng"
    TRACKS = [(CORE, "Tronc commun"), (DEV, "Développeur"), (DATA, "Data analyst"), (ENG, "Data engineer")]

    number = models.PositiveSmallIntegerField("numéro")
    title = models.CharField("titre", max_length=150)
    summary = models.TextField("résumé", blank=True)
    track = models.CharField("parcours", max_length=8, choices=TRACKS, default=CORE)
    art = models.CharField("illustration", max_length=20, blank=True,
                           help_text="Nom de l'illustration affichée avec le cours (voir templates/learning/art/).")
    price = models.DecimalField(
        "prix en euros", max_digits=6, decimal_places=2, null=True, blank=True,
        help_text="Laisse vide pour utiliser le prix prévu pour ce numéro de cours (voir COURSE_PRICES_EUR).")

    class Meta:
        verbose_name = "cours"
        verbose_name_plural = "cours"
        ordering = ["subject", "number"]
        unique_together = [("subject", "number")]

    def __str__(self):
        return f"{self.subject.name} – cours {self.number} : {self.title}"

    @property
    def is_free(self):
        return self.number <= settings.FREE_COURSES_PER_SUBJECT

    @property
    def price_eur(self):
        """Prix du cours en euros : celui de l'admin, sinon le prix prévu pour son numéro."""
        if self.price is not None:
            return self.price
        return Decimal(settings.COURSE_PRICES_EUR.get(self.number, settings.COURSE_PRICE_DEFAULT_EUR))

    def get_absolute_url(self):
        return reverse("course", args=[self.subject.slug, self.number])

    def user_can_access(self, user):
        if self.is_free:
            return True
        if not user.is_authenticated:
            return False
        if user.is_staff:
            return True
        return Unlock.objects.filter(user=user, course=self).exists()


class Lesson(models.Model):
    VIDEO, TEXT, BOTH = "video", "texte", "both"
    KINDS = [(VIDEO, "Vidéo"), (TEXT, "Texte"), (BOTH, "Vidéo + texte")]
    BEGINNER, INTERMEDIATE, ADVANCED = "debutant", "intermediaire", "avance"
    LEVELS = [(BEGINNER, "Débutant"), (INTERMEDIATE, "Intermédiaire"), (ADVANCED, "Avancé")]

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    order = models.PositiveSmallIntegerField("ordre", default=1)
    title = models.CharField("titre", max_length=150)
    kind = models.CharField("format", max_length=10, choices=KINDS, default=BOTH)
    video_url = models.URLField("lien vidéo (YouTube non répertorié…)", blank=True)
    body = models.TextField("contenu (Markdown)", blank=True)
    minutes = models.PositiveSmallIntegerField("durée de lecture (min)", default=10)
    level = models.CharField("niveau", max_length=14, choices=LEVELS, default=BEGINNER)
    objectives = models.TextField("objectifs (un par ligne)", blank=True)

    class Meta:
        verbose_name = "leçon"
        verbose_name_plural = "leçons"
        ordering = ["course", "order"]

    def objective_list(self):
        return [line.strip() for line in self.objectives.splitlines() if line.strip()]

    def __str__(self):
        return f"{self.course} / leçon {self.order} : {self.title}"

    def get_absolute_url(self):
        return reverse("lesson", args=[self.pk])

    def embed_url(self):
        """Transforme un lien YouTube en lien d'intégration sans cookies de suivi.

        Seuls les liens YouTube sont acceptés : tout autre lien renvoie une chaîne vide
        (la page d'une leçon n'intègre donc jamais un site arbitraire).
        """
        url = self.video_url
        video_id = ""
        if "youtube.com/watch?v=" in url:
            video_id = url.split("watch?v=")[1].split("&")[0]
        elif "youtu.be/" in url:
            video_id = url.split("youtu.be/")[1].split("?")[0]
        elif "youtube.com/embed/" in url or "youtube-nocookie.com/embed/" in url:
            video_id = url.split("/embed/")[1].split("?")[0]
        if not video_id or not all(c.isalnum() or c in "-_" for c in video_id):
            return ""
        return f"https://www.youtube-nocookie.com/embed/{video_id}"


class Project(models.Model):
    """Un mini-projet. S'il a des `checks`, le notebook déposé est corrigé automatiquement ;
    sinon, il attend la validation du formateur (admin)."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="projects")
    order = models.PositiveSmallIntegerField("ordre", default=1)
    title = models.CharField("titre", max_length=150)
    brief = models.TextField("énoncé (Markdown)", blank=True)
    dataset_url = models.CharField("jeu de données (lien ou chemin /static/…)", max_length=300, blank=True)
    solution_url = models.URLField("corrigé", blank=True)
    checks = models.JSONField(
        "règles de correction automatique", default=list, blank=True,
        help_text='Liste de règles, voir learning/grading.py. Vide = correction par le formateur.')

    class Meta:
        verbose_name = "projet"
        verbose_name_plural = "projets"
        ordering = ["course", "order"]

    def __str__(self):
        return f"{self.course.subject.name} – projet : {self.title}"

    @property
    def is_auto(self):
        return bool(self.checks)

    def get_absolute_url(self):
        return reverse("project", args=[self.pk])


class Submission(models.Model):
    """Un rendu d'élève pour un projet (notebook .ipynb et/ou lien ou note)."""

    PENDING, PASSED, FAILED = "pending", "passed", "failed"
    STATUSES = [(PENDING, "En attente du formateur"), (PASSED, "Validé"), (FAILED, "À revoir")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="submissions")
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="submissions")
    notebook = models.TextField("notebook (JSON)", blank=True)
    note = models.TextField("lien ou message", blank=True)
    status = models.CharField("statut", max_length=10, choices=STATUSES, default=PENDING)
    feedback = models.JSONField("résultat des vérifications", default=list, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "rendu"
        verbose_name_plural = "rendus"
        ordering = ["-created"]

    def __str__(self):
        return f"{self.user} → {self.project} ({self.get_status_display()})"


class Question(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="questions")
    text = models.CharField("question", max_length=300)
    explanation = models.TextField("explication", blank=True)

    def __str__(self):
        return self.text

    class Meta:
        verbose_name = "question de quiz"
        verbose_name_plural = "questions de quiz"


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="choices")
    text = models.CharField("réponse", max_length=200)
    is_correct = models.BooleanField("correcte", default=False)

    def __str__(self):
        return self.text

    class Meta:
        verbose_name = "choix"
        verbose_name_plural = "choix"


class Cohort(models.Model):
    OPEN, CLOSED = "open", "closed"
    STATUSES = [(OPEN, "Ouverte"), (CLOSED, "Fermée")]

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="cohorts")
    name = models.CharField("nom", max_length=100)
    capacity = models.PositiveSmallIntegerField("places", default=settings.DEFAULT_COHORT_CAPACITY)
    start_date = models.DateField("début", null=True, blank=True)
    status = models.CharField("statut", max_length=10, choices=STATUSES, default=OPEN)

    class Meta:
        verbose_name = "cohorte"
        verbose_name_plural = "cohortes"
        ordering = ["-start_date", "name"]

    def __str__(self):
        return self.name

    @property
    def seats_taken(self):
        return self.enrollments.count()

    @property
    def seats_left(self):
        return max(self.capacity - self.seats_taken, 0)

    @property
    def is_full(self):
        return self.seats_left == 0

    def enroll(self, user):
        """Inscrit l'utilisateur sans jamais dépasser le quota.

        Retourne False si l'utilisateur était déjà inscrit, True sinon.
        Lève CohortFull quand il ne reste plus de place. Le verrou de ligne
        (select_for_update, effectif sur PostgreSQL) évite que deux personnes
        prennent la dernière place en même temps.
        """
        with transaction.atomic():
            cohort = Cohort.objects.select_for_update().get(pk=self.pk)
            if cohort.status != self.OPEN:
                raise CohortFull("Cette cohorte est fermée.")
            if Enrollment.objects.filter(cohort=cohort, user=user).exists():
                return False
            if cohort.enrollments.count() >= cohort.capacity:
                raise CohortFull("Cette cohorte est complète.")
            Enrollment.objects.create(cohort=cohort, user=user)
            return True


class Enrollment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    cohort = models.ForeignKey(Cohort, on_delete=models.CASCADE, related_name="enrollments")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "inscription"
        verbose_name_plural = "inscriptions"
        unique_together = [("user", "cohort")]

    def __str__(self):
        return f"{self.user} → {self.cohort}"


class Unlock(models.Model):
    """Un cours payant débloqué pour un élève (paiement validé à la main)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="unlocks")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="unlocks")
    payment_note = models.CharField("référence du paiement", max_length=200, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "accès débloqué"
        verbose_name_plural = "accès débloqués"
        unique_together = [("user", "course")]

    def __str__(self):
        return f"{self.user} a débloqué {self.course}"


class Progress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="progress")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="progress")
    done_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "progression"
        verbose_name_plural = "progressions"
        unique_together = [("user", "lesson")]


class QuizAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quiz_attempts")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="attempts")
    score = models.PositiveSmallIntegerField()
    total = models.PositiveSmallIntegerField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "tentative de quiz"
        verbose_name_plural = "tentatives de quiz"
        ordering = ["-created"]


class Order(models.Model):
    """Une tentative de paiement d'un cours payant. Le cours n'est débloqué (Unlock) que
    lorsque le fournisseur de paiement confirme, côté serveur, que la transaction est approuvée."""

    PENDING, PAID, FAILED = "pending", "paid", "failed"
    STATUSES = [(PENDING, "En attente"), (PAID, "Payé"), (FAILED, "Échoué")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="orders")
    amount = models.DecimalField("montant (EUR)", max_digits=8, decimal_places=2)
    status = models.CharField("statut", max_length=10, choices=STATUSES, default=PENDING)
    reference = models.CharField(max_length=32, unique=True, editable=False)
    provider_id = models.CharField("identifiant PayPal", max_length=64, blank=True, db_index=True)
    provider_url = models.URLField("lien de paiement", max_length=500, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "commande"
        verbose_name_plural = "commandes"
        ordering = ["-created"]

    def save(self, *args, **kwargs):
        if not self.reference:
            import uuid
            self.reference = uuid.uuid4().hex
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user} – {self.course} – {self.amount} FCFA ({self.get_status_display()})"


class Profile(models.Model):
    """Préférences d'un compte client (le thème et la langue du site)."""

    LIGHT, DARK, AUTO = "light", "dark", "auto"
    THEMES = [(LIGHT, "Clair"), (DARK, "Sombre"), (AUTO, "Comme mon appareil")]
    FRENCH = "fr"
    LANGUAGES = [(FRENCH, "Français"), ("en", "English"), ("es", "Español"), ("pt", "Português")]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    theme = models.CharField("thème", max_length=8, choices=THEMES, default=LIGHT)
    language = models.CharField("langue", max_length=5, choices=LANGUAGES, default=FRENCH)
    avatar = models.ImageField("photo", upload_to="avatars/", blank=True)

    def __str__(self):
        return f"Préférences de {self.user}"

    class Meta:
        verbose_name = "profil"
        verbose_name_plural = "profils"


