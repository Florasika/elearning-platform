"""Charge les 20 sujets du plan et le sujet pilote Python (5 cours).

Usage : python manage.py seed_pilot
Peut être relancée sans risque : elle ne crée que ce qui manque.
"""
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from learning.catalog import CATALOG
from learning.models import Choice, Cohort, Course, Lesson, Project, Question, Subject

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

        for slug, courses in plan.items():
            subject = Subject.objects.get(slug=slug)
            was_empty = not subject.courses.exists()
            for number, (title, summary, lessons, projects) in enumerate(courses, start=1):
                course, _ = Course.objects.get_or_create(
                    subject=subject, number=number, defaults={"title": title, "summary": summary})
                for i, ltitle in enumerate(lessons, start=1):
                    body = SAMPLE_LESSON if (slug == "python" and number == 1 and i == 1) else TODO
                    Lesson.objects.get_or_create(course=course, order=i, defaults={"title": ltitle, "body": body})
                for i, (ptitle, brief) in enumerate(projects, start=1):
                    Project.objects.get_or_create(course=course, order=i, defaults={"title": ptitle, "brief": brief})
            if was_empty and not subject.published:
                subject.published = True
                subject.save(update_fields=["published"])

        python = Subject.objects.get(slug="python")
        course1 = Course.objects.get(subject=python, number=1)
        if not course1.questions.exists():
            for text, expl, choices in QUIZ_COURS_1:
                q = Question.objects.create(course=course1, text=text, explanation=expl)
                for ctext, ok in choices:
                    Choice.objects.create(question=q, text=ctext, is_correct=ok)

        Cohort.objects.get_or_create(subject=python, name="Python – Cohorte 1")
        self.stdout.write(self.style.SUCCESS("Sujets, cours et pilote Python chargés."))
