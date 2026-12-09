"""Télécharge Pyodide (Python dans le navigateur) dans static/vendor/pyodide.

Usage : python manage.py fetch_pyodide

À faire une seule fois (environ 13 Mo). Les fichiers viennent du registre npm officiel et sont
vérifiés par leur empreinte avant d'être écrits : si le fichier était modifié, rien n'est installé.
Ensuite, le site les sert lui-même : aucun site externe n'est contacté par l'élève.
"""
import base64
import hashlib
import io
import tarfile
import urllib.request
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

VERSION = "314.0.8"
URL = f"https://registry.npmjs.org/pyodide/-/pyodide-{VERSION}.tgz"
INTEGRITY = "sha512-74Wq1kXOC+CCEzAfxuRAO701nAcCMLjf8NrwvWpu8S41dVMXwXmLQ05dYB+F4e46AdnGo0oq7YHSVUpHsoarLQ=="
FILES = ["pyodide.js", "pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]


def target_dir():
    return Path(settings.BASE_DIR) / "static" / "vendor" / "pyodide"


class Command(BaseCommand):
    help = "Installe Pyodide dans static/vendor/pyodide (nécessaire pour le notebook des mini-projets)."

    def add_arguments(self, parser):
        parser.add_argument("--url", default=URL, help="adresse de l'archive (pour un miroir interne)")

    def handle(self, *args, **options):
        folder = target_dir()
        if all((folder / name).exists() for name in FILES):
            self.stdout.write(self.style.SUCCESS(f"Pyodide {VERSION} est déjà installé dans {folder}."))
            return
        self.stdout.write(f"Téléchargement de Pyodide {VERSION} (environ 13 Mo)…")
        try:
            with urllib.request.urlopen(options["url"], timeout=120) as resp:  # noqa: S310
                data = resp.read()
        except OSError as exc:
            raise CommandError(f"Téléchargement impossible : {exc}") from exc
        digest = "sha512-" + base64.b64encode(hashlib.sha512(data).digest()).decode()
        if digest != INTEGRITY:
            raise CommandError("L'empreinte du fichier ne correspond pas : installation annulée.")
        folder.mkdir(parents=True, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            for name in FILES:
                member = tar.getmember(f"package/{name}")
                (folder / name).write_bytes(tar.extractfile(member).read())
        self.stdout.write(self.style.SUCCESS(f"Pyodide {VERSION} installé dans {folder}."))
