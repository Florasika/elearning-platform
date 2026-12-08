"""Petites choses d'affichage partagées par les vues et les gabarits."""

# Texte de la pastille ronde de chaque sujet (2 à 3 caractères)
BADGES = {
    "python": "Py", "sql": "SQL", "excel": "Xl", "power-bi": "BI", "tableau": "Tb", "orange": "Or",
    "dataiku": "Dk", "html": "</>", "css": "CSS", "javascript": "JS", "react": "Re", "figma": "Fg",
    "design-system": "DS", "java": "Jv", "arduino": "Ar", "linux": "Lx", "docker": "Dc",
    "etl": "ETL", "airflow": "Af", "terraform": "Tf",
}

# Famille (donc couleur) de chaque sujet
GROUP_OF = {
    **dict.fromkeys(["python", "sql", "excel", "power-bi", "tableau", "orange", "dataiku"], "data"),
    **dict.fromkeys(["html", "css", "javascript", "react", "figma", "design-system"], "web"),
    **dict.fromkeys(["java", "arduino"], "logiciel"),
    **dict.fromkeys(["linux", "docker", "etl", "airflow", "terraform"], "infra"),
}


def badge_for(subject):
    return BADGES.get(subject.slug, subject.name[:2])


def group_for(subject):
    return GROUP_OF.get(subject.slug, "autres")


# Parcours proposés sur la page « Parcours » : (clé, titre, métier visé, sujets dans l'ordre conseillé)
PARCOURS = [
    ("analyste", "Analyste de données", "Transformer des chiffres bruts en tableaux de bord que l'on comprend.",
     ["excel", "sql", "power-bi", "tableau", "python"]),
    ("data-eng", "Ingénieur data", "Construire et faire tourner les pipelines qui alimentent les analyses.",
     ["linux", "python", "sql", "docker", "etl", "airflow", "terraform"]),
    ("sans-code", "Data sans code", "Explorer et modéliser des données avec des outils visuels.",
     ["excel", "orange", "dataiku"]),
    ("web", "Développeur web", "Créer des sites et des interfaces, de la page statique à l'application.",
     ["html", "css", "javascript", "react"]),
    ("design", "Design d'interface", "Concevoir, prototyper puis intégrer des maquettes propres.",
     ["figma", "design-system", "html", "css"]),
    ("logiciel", "Logiciel et objets", "Programmer des applications Java et des circuits Arduino.",
     ["java", "arduino"]),
]


# Parcours d'un sujet découpé en branches : (clé, titre, phrase d'accroche)
TRACKS = [
    ("core", "Tronc commun", "Les bases à connaître avant de choisir ta voie. Elles servent à tous les parcours."),
    ("dev", "Branche développeur", "Écrire des programmes solides : fichiers, erreurs, tests, objets et API."),
    ("data", "Branche data analyst", "Lire, nettoyer, visualiser et présenter des données."),
    ("eng", "Branche data engineer", "Construire des pipelines de données fiables et automatisés."),
]
