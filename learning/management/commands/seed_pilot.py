"""Charge les 20 sujets du plan et le sujet pilote Python (5 cours).

Usage : python manage.py seed_pilot
Peut être relancée sans risque : elle ne crée que ce qui manque.
"""
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from learning.catalog import CATALOG
from learning.lessons_content import LINUX_1, LINUX_1_PROJECTS, LINUX_1_QUIZ
from learning.models import Choice, Cohort, Course, Lesson, Project, Question, Subject
from learning.python_tracks import LEGACY_OFFSET, seed_courses, shift_legacy, tag_legacy

TODO = "*Contenu à rédiger.*"

# (nom, description courte)
SUBJECTS = [
    ("Python", "Programmer, manipuler des données avec pandas, visualiser et faire du machine learning."),
    ("SQL", "Interroger des bases de données : jointures, agrégations, CTE, window functions."),
    ("Excel", "Formules, tableaux croisés dynamiques, Power Query et tableaux de bord."),
    ("Power BI", "Construire des rapports et des mesures DAX."),
    ("Tableau", "Créer des visualisations et des dashboards avec Tableau Public."),
    ("Orange", "Faire du data mining sans code avec Orange Data Mining."),
    ("Dataiku", "Préparer, modéliser et déployer des données dans Dataiku."),
    ("Linux", "Le terminal, les droits, les scripts bash et les services."),
    ("Docker", "Images, conteneurs, Compose et mise en production."),
    ("ETL", "Extraire, transformer, charger : dbt, qualité des données, streaming."),
    ("Airflow", "Orchestrer des pipelines de données avec Apache Airflow."),
    ("Terraform", "Décrire son infrastructure en code."),
    ("HTML", "Structurer une page web."),
    ("CSS", "Mettre en forme et rendre une page responsive."),
    ("Figma", "Concevoir des maquettes et des prototypes."),
    ("JavaScript", "Rendre une page interactive et appeler des API."),
    ("React", "Construire des interfaces avec des composants."),
    ("Design system", "Créer et documenter un système de design."),
    ("Java", "Les bases du langage et de la programmation orientée objet."),
    ("Arduino", "Prototyper des circuits et programmer des capteurs."),
]

PYTHON = [
    # (titre du cours, résumé, [3 leçons], [(projet, énoncé), (projet, énoncé)])
    ("Python et pandas",
     "Les bases du langage, puis lire, explorer et nettoyer un fichier CSV avec pandas.",
     ["Bases du langage (types, listes, boucles, fonctions)",
      "pandas : lire un CSV, groupby, describe",
      "Nettoyer : dropna, fillna, doublons"],
     [("Analyse de ventes CSV",
       "Charge un fichier CSV de ventes avec `pandas.read_csv`, calcule le total par produit avec `groupby` "
       "et résume les colonnes avec `describe()`.\n\n*Jeu de données à ajouter.*"),
      ("Nettoyage de données sales",
       "Repère les valeurs manquantes et les doublons d'un fichier clients, puis corrige-les avec `dropna`, "
       "`fillna`, `duplicated` et `astype`.\n\n*Jeu de données à ajouter.*")]),
    ("Visualiser",
     "Construire des graphiques lisibles avec Matplotlib et Seaborn.",
     ["Matplotlib : barres, camemberts, sous-graphiques",
      "Seaborn : heatmap, boxplot, pairplot",
      "Choisir le bon graphique"],
     [("Visualisation Matplotlib",
       "Produis un graphique en barres, un camembert et une figure à plusieurs graphiques à partir des ventes.\n\n*Jeu de données à ajouter.*"),
      ("Dashboard Seaborn",
       "Assemble une heatmap de corrélations, un pairplot et un boxplot pour résumer un jeu de données.\n\n*Jeu de données à ajouter.*")]),
    ("Collecter des données",
     "Récupérer des données sur le web et auprès d'API.",
     ["Requêtes HTTP et API REST",
      "BeautifulSoup et JSON",
      "Stocker et réutiliser les données"],
     [("Scraping d'offres d'emploi",
       "Récupère des offres d'emploi d'une page web avec `requests` et `BeautifulSoup`, puis enregistre-les en JSON."),
      ("Analyse d'une API publique",
       "Interroge une API publique gratuite, charge les données dans pandas et affiche un nuage de mots.")]),
    ("Machine learning, les bases",
     "Entraîner un premier modèle avec scikit-learn.",
     ["scikit-learn et train_test_split",
      "Régression linéaire",
      "Classification de texte (TF-IDF, régression logistique)"],
     [("Régression linéaire sur des maisons",
       "Prédis le prix de maisons avec une régression linéaire et mesure la qualité du modèle.\n\n*Jeu de données à ajouter.*"),
      ("Classification spam / ham",
       "Classe des messages en spam ou non avec `TfidfVectorizer` et `LogisticRegression`.\n\n*Jeu de données à ajouter.*")]),
    ("Segmenter et présenter",
     "Regrouper des clients et présenter les résultats dans un dashboard interactif.",
     ["StandardScaler et KMeans",
      "Évaluer un clustering (silhouette)",
      "Plotly et Dash"],
     [("Clustering clients RFM",
       "Segmente des clients selon récence, fréquence et montant avec KMeans.\n\n*Jeu de données à ajouter.*"),
      ("Dashboard Plotly interactif",
       "Construis un dashboard interactif avec `plotly.express` pour présenter les segments.")]),
]

SAMPLE_LESSON = """## Objectif

À la fin de cette leçon, tu sais créer des variables et utiliser les types de base de Python.

## Les variables

Une variable est un nom qui pointe vers une valeur.

```python
prenom = "Ama"
age = 28
prix = 12.5
est_inscrit = True
print(prenom, age)
```

## À toi de jouer

Crée trois variables sur toi-même et affiche-les avec `print`.

## Récap

- Une variable se crée avec `=`.
- Les types de base : texte (`str`), entier (`int`), décimal (`float`), booléen (`bool`).
"""

QUIZ_COURS_1 = [
    ("Quelle fonction affiche une valeur à l'écran ?",
     "`print()` envoie une valeur vers la sortie standard.",
     [("print()", True), ("show()", False), ("echo()", False)]),
    ("Quel est le type de la valeur 12.5 ?",
     "Un nombre à virgule est un `float`.",
     [("int", False), ("float", True), ("str", False)]),
    ("Quelle méthode pandas lit un fichier CSV ?",
     "`pandas.read_csv()` charge un CSV dans un DataFrame.",
     [("pandas.open_csv()", False), ("pandas.read_csv()", True), ("pandas.load()", False)]),
]

RENDU = ("\n\n**Pour rendre ton travail** : exécute tout le notebook (Kernel, puis Restart & Run All), "
         "enregistre-le, puis dépose le fichier .ipynb sur cette page.")


def _call(name, label, hint=""):
    return {"type": "call", "name": name, "label": label, "hint": hint}


def _out(text, label, hint=""):
    return {"type": "output", "contains": text, "label": label, "hint": hint}


# Projets corrigés automatiquement : (sujet, n° du cours, n° du projet) -> énoncé, données, règles.
# Tant qu'un projet n'est pas ici, il est relu à la main par le formateur (admin, table « Rendus »).
PROJECT_SPECS = {
    ("python", 1, 1): {
        "dataset_url": "/static/datasets/ventes.csv",
        "brief": (
            "Charge le fichier de ventes avec `pandas.read_csv`, calcule le **total du montant par produit** avec "
            "`groupby`, puis résume les colonnes avec `describe()`.\n\n"
            "Le fichier `ventes.csv` a les colonnes `date`, `produit`, `quantite`, `prix_unitaire` et `montant`. "
            "Affiche le total par produit (par exemple `ventes.groupby(\"produit\")[\"montant\"].sum()`)." + RENDU),
        "checks": [
            _call("read_csv", "Tu charges le fichier avec read_csv", "Utilise pd.read_csv(\"ventes.csv\")."),
            _call("groupby", "Tu regroupes les ventes avec groupby", "Regroupe par la colonne produit."),
            _call("describe", "Tu résumes les colonnes avec describe()", "Appelle .describe() sur ton tableau."),
            _out("184500", "Le total du Riz est affiché et correct", "Additionne la colonne montant pour chaque produit."),
            _out("129200", "Le total du Maïs est affiché et correct"),
            _out("96750", "Le total du Haricot est affiché et correct"),
        ],
    },
    ("python", 1, 2): {
        "dataset_url": "/static/datasets/clients_sales.csv",
        "brief": (
            "Le fichier `clients_sales.csv` est sale : il contient des **doublons** et des **valeurs manquantes** "
            "(des `age` et des `ville` vides).\n\n"
            "1. Repère les doublons avec `duplicated` et supprime-les.\n"
            "2. Traite les valeurs manquantes avec `fillna` ou `dropna`.\n"
            "3. Convertis `age` en entier avec `astype`.\n"
            "4. Termine par `print(len(df))` pour afficher le nombre de clients restants." + RENDU),
        "checks": [
            _call("read_csv", "Tu charges le fichier avec read_csv"),
            _call(["duplicated", "drop_duplicates"], "Tu repères ou supprimes les doublons",
                  "Utilise duplicated() ou drop_duplicates()."),
            _call(["fillna", "dropna"], "Tu traites les valeurs manquantes", "Utilise fillna() ou dropna()."),
            _call("astype", "Tu convertis la colonne age avec astype", "Un âge doit être un entier : astype(int)."),
            _out("37", "Il reste bien 37 clients", "Après suppression des doublons, tu dois garder 37 clients, sans en perdre."),
        ],
    },
    ("python", 2, 1): {
        "dataset_url": "/static/datasets/ventes.csv",
        "brief": (
            "À partir de `ventes.csv`, produis trois visuels avec Matplotlib : un **graphique en barres** des "
            "montants par produit, un **camembert** de leur répartition, puis une **figure à plusieurs graphiques** "
            "avec `plt.subplots`." + RENDU),
        "checks": [
            _call("read_csv", "Tu charges le fichier avec read_csv"),
            _call(["bar", "barh"], "Tu traces un graphique en barres", "Utilise plt.bar ou ax.bar."),
            _call("pie", "Tu traces un camembert", "Utilise plt.pie ou ax.pie."),
            _call("subplots", "Tu crées une figure à plusieurs graphiques", "Utilise plt.subplots(...)."),
        ],
    },
    ("python", 2, 2): {
        "dataset_url": "/static/datasets/ventes.csv",
        "brief": (
            "Résume `ventes.csv` avec Seaborn : une **heatmap** des corrélations (`corr()` sur les colonnes "
            "numériques), un **pairplot** et un **boxplot** des montants par produit." + RENDU),
        "checks": [
            _call("read_csv", "Tu charges le fichier avec read_csv"),
            _call("corr", "Tu calcules les corrélations avec corr()", "Appelle .corr(numeric_only=True)."),
            _call("heatmap", "Tu traces une heatmap"),
            _call("pairplot", "Tu traces un pairplot"),
            _call("boxplot", "Tu traces un boxplot"),
        ],
    },
}


class Command(BaseCommand):
    help = "Charge les sujets du plan, le pilote Python et le catalogue des autres sujets."

    def handle(self, *args, **options):
        for order, (name, desc) in enumerate(SUBJECTS, start=1):
            Subject.objects.get_or_create(
                slug=slugify(name),
                defaults={"name": name, "description": desc, "order": order, "published": False},
            )

        # Python garde son contenu détaillé ; les autres sujets viennent de catalog.py
        plan = {"python": PYTHON}
        for slug, courses in CATALOG.items():
            plan[slug] = [
                (title, "", lessons, [(p, "*Énoncé à rédiger.*") for p in projects])
                for title, lessons, projects in courses
            ]

        # Python est découpé en parcours : les anciens cours (pandas, visualiser…) sont la branche data, cours 6 à 10.
        shift_legacy(Subject.objects.get(slug="python"))

        for slug, courses in plan.items():
            subject = Subject.objects.get(slug=slug)
            was_empty = not subject.courses.exists()
            first = LEGACY_OFFSET + 1 if slug == "python" else 1
            for number, (title, summary, lessons, projects) in enumerate(courses, start=first):
                course, _ = Course.objects.get_or_create(
                    subject=subject, number=number, defaults={"title": title, "summary": summary})
                for i, ltitle in enumerate(lessons, start=1):
                    body = SAMPLE_LESSON if (slug == "python" and number == first and i == 1) else TODO
                    Lesson.objects.get_or_create(course=course, order=i, defaults={"title": ltitle, "body": body})
                for i, (ptitle, brief) in enumerate(projects, start=1):
                    Project.objects.get_or_create(course=course, order=i, defaults={"title": ptitle, "brief": brief})
            if was_empty and not subject.published:
                subject.published = True
                subject.save(update_fields=["published"])

        # Énoncés réels, jeux de données et règles de correction (sans écraser tes modifications :
        # un projet qui a déjà des règles n'est pas touché).
        for (slug, cnum, pnum), spec in PROJECT_SPECS.items():
            cnum += LEGACY_OFFSET if slug == "python" else 0
            project = Project.objects.get(course__subject__slug=slug, course__number=cnum, order=pnum)
            if not project.checks:
                project.brief, project.dataset_url, project.checks = spec["brief"], spec["dataset_url"], spec["checks"]
                project.save()

        # Cours rédigés en entier (Linux, cours 1) : on ne remplace que les textes encore vides.
        linux1 = Course.objects.get(subject__slug="linux", number=1)
        for order, data in LINUX_1.items():
            lesson = Lesson.objects.get(course=linux1, order=order)
            if lesson.body == TODO:
                lesson.body, lesson.minutes = data["body"], data["minutes"]
                lesson.level, lesson.objectives = data["level"], data["objectives"]
                lesson.save()
        for order, brief in LINUX_1_PROJECTS.items():
            project = Project.objects.get(course=linux1, order=order)
            if project.brief == "*Énoncé à rédiger.*":
                project.brief = brief
                project.save()
        if not linux1.questions.exists():
            for text, expl, choices in LINUX_1_QUIZ:
                q = Question.objects.create(course=linux1, text=text, explanation=expl)
                for ctext, ok in choices:
                    Choice.objects.create(question=q, text=ctext, is_correct=ok)

        python = Subject.objects.get(slug="python")
        tag_legacy(python)
        seed_courses(python)
        course1 = Course.objects.get(subject=python, number=LEGACY_OFFSET + 1)
        if not course1.questions.exists():
            for text, expl, choices in QUIZ_COURS_1:
                q = Question.objects.create(course=course1, text=text, explanation=expl)
                for ctext, ok in choices:
                    Choice.objects.create(question=q, text=ctext, is_correct=ok)

        Cohort.objects.get_or_create(subject=python, name="Python – Cohorte 1")
        self.stdout.write(self.style.SUCCESS("Sujets, cours et pilote Python chargés."))
