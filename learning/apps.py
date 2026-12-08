from django.apps import AppConfig


class LearningConfig(AppConfig):
    name = "learning"
    verbose_name = "Formation"

    def ready(self):
        from . import security  # noqa: F401  (branche les signaux de connexion)
