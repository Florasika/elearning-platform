"""Python, branche « développeur » : cours 3 (fichiers, erreurs, tests), 4 (objets), 5 (applications et API).

Mêmes conventions que python_core.py. Tous les projets sont déterministes : les données sont données
dans l'énoncé (texte, JSON simulé…), aucun accès au réseau ni fichier à télécharger.
"""

COURSE_3 = dict(
    number=3, track="dev", art="files",
    title="Fichiers, erreurs et tests",
    summary="Lire et écrire des fichiers, gérer les erreurs sans planter, vérifier ton code avec des tests, trouver un bug.",
    lessons=[
        dict(title="Lire et écrire des fichiers (texte, CSV, JSON)", minutes=35, level="intermediaire",
             objectives="Ouvrir un fichier avec with open\nLire et écrire du CSV avec le module csv\nSauvegarder et recharger des données en JSON",
             body=r"""Un programme qui oublie tout quand on le ferme n'est pas très utile. Les fichiers sont le moyen le plus simple de garder des données d'une exécution à l'autre.

**Quelques mots avant de commencer**

- **Chemin** : l'adresse d'un fichier sur le disque (`donnees/ventes.csv`).
- **Mode d'ouverture** : `"r"` pour lire, `"w"` pour écrire (en effaçant), `"a"` pour ajouter à la fin.
- **JSON** : un format texte qui ressemble aux dictionnaires et listes de Python. Il sert à échanger des données entre programmes.

## Ouvrir un fichier texte

```python
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("première ligne\n")
    f.write("deuxième ligne\n")

with open("notes.txt", encoding="utf-8") as f:
    for ligne in f:
        print(ligne.strip())
```

Le mot `with` ferme le fichier tout seul à la fin du bloc, même en cas d'erreur. Précise toujours `encoding="utf-8"` : sinon les accents peuvent mal s'afficher selon l'ordinateur.

## pathlib : des chemins qui marchent partout

```python
from pathlib import Path

dossier = Path("donnees")
dossier.mkdir(exist_ok=True)
fichier = dossier / "notes.txt"
fichier.write_text("bonjour", encoding="utf-8")
print(fichier.read_text(encoding="utf-8"))
print(fichier.exists(), fichier.suffix)   # True .txt
```

L'opérateur `/` assemble les morceaux de chemin, que tu sois sous Windows ou Linux.

## Le CSV

Un CSV est un tableau écrit en texte, une ligne par enregistrement, des valeurs séparées par des virgules.

```python
import csv

with open("ventes.csv", "w", newline="", encoding="utf-8") as f:
    ecrivain = csv.writer(f)
    ecrivain.writerow(["produit", "quantite"])
    ecrivain.writerow(["riz", 4])

with open("ventes.csv", newline="", encoding="utf-8") as f:
    for ligne in csv.DictReader(f):
        print(ligne["produit"], int(ligne["quantite"]))
```

`DictReader` lit chaque ligne comme un dictionnaire dont les clés sont les en-têtes. Toutes les valeurs arrivent en **texte** : convertis-les avec `int()` ou `float()`.

## Le JSON

```python
import json

donnees = {"nom": "Amina", "langues": ["fr", "ee"], "actif": True}

with open("profil.json", "w", encoding="utf-8") as f:
    json.dump(donnees, f, ensure_ascii=False, indent=2)

with open("profil.json", encoding="utf-8") as f:
    relu = json.load(f)
print(relu["langues"])
```

`dump` écrit dans un fichier, `dumps` renvoie un texte. À l'inverse, `load` lit un fichier et `loads` lit un texte. Un truc à retenir : le **s** veut dire *string*.

## Essaie toi-même

Écris un petit carnet : une fonction `ajouter(nom)` qui lit `carnet.json` (ou démarre avec une liste vide si le fichier n'existe pas), ajoute le nom et réécrit le fichier.

```python
import json
from pathlib import Path

def ajouter(nom, chemin="carnet.json"):
    fichier = Path(chemin)
    noms = json.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else []
    noms.append(nom)
    fichier.write_text(json.dumps(noms, ensure_ascii=False), encoding="utf-8")
    return noms

print(ajouter("Amina"))
print(ajouter("Kofi"))
```

Lance le programme deux fois : les noms s'accumulent, preuve que les données survivent.""" ),
        dict(title="Gérer les erreurs avec les exceptions", minutes=30, level="intermediaire",
             objectives="Lire un message d'erreur (traceback)\nIntercepter une erreur avec try et except\nLever ses propres erreurs avec raise",
             body=r"""Les erreurs font partie du métier. La question n'est pas « comment n'en avoir aucune » mais « que fait mon programme quand ça arrive ». Un bon programme explique le problème au lieu de planter en silence.

**Quelques mots avant de commencer**

- **Exception** : le signal que Python émet quand quelque chose ne va pas (`ValueError`, `KeyError`, `FileNotFoundError`…).
- **Traceback** : le message qui montre où l'erreur s'est produite, de la plus ancienne à la plus récente.
- **Intercepter** : attraper l'exception pour décider quoi faire.

## Lire un traceback

```text
Traceback (most recent call last):
  File "calcul.py", line 5, in <module>
    print(diviser(10, 0))
  File "calcul.py", line 2, in diviser
    return a / b
ZeroDivisionError: division by zero
```

Lis de bas en haut : la dernière ligne donne le **type** et la **cause**, et les lignes au-dessus montrent le chemin qui y mène. Presque tous les problèmes se résolvent en lisant cette dernière ligne attentivement.

## try et except

```python
def lire_age(texte):
    try:
        return int(texte)
    except ValueError:
        print(f"« {texte} » n'est pas un nombre")
        return None

print(lire_age("25"))
print(lire_age("abc"))
```

Précise toujours le **type** d'erreur attendu. Un `except:` sans type attrape tout, y compris des erreurs que tu n'avais pas prévues, et cache les vrais bugs.

## else, finally, plusieurs except

```python
try:
    f = open("config.json", encoding="utf-8")
except FileNotFoundError:
    print("Fichier de configuration absent")
except PermissionError:
    print("Accès refusé")
else:
    print("Ouverture réussie")   # seulement s'il n'y a eu aucune erreur
    f.close()
finally:
    print("Terminé")             # dans tous les cas
```

## Lever sa propre erreur

C'est à toi de refuser une valeur absurde avec `raise` :

```python
def retirer(solde, montant):
    if montant <= 0:
        raise ValueError("Le montant doit être positif")
    if montant > solde:
        raise ValueError("Fonds insuffisants")
    return solde - montant

try:
    retirer(100, 500)
except ValueError as erreur:
    print(erreur)        # Fonds insuffisants
```

`as erreur` donne accès au message. Tu peux aussi créer ton propre type d'erreur :

```python
class StockInsuffisant(Exception):
    pass
```

## Demander pardon plutôt que la permission ?

En Python, on préfère souvent essayer et gérer l'échec, plutôt que tout vérifier à l'avance. C'est plus court et ça évite les cas où l'état change entre la vérification et l'action.

```python
try:
    valeur = donnees["prix"]
except KeyError:
    valeur = 0
```

Mais ne cache pas tout : si tu interceptes une erreur, fais quelque chose d'utile (message, valeur par défaut, nouvel essai) ou laisse-la remonter.

## Essaie toi-même

Écris `diviser(a, b)` qui renvoie `None` et affiche « Division impossible » si `b` vaut 0. Teste avec `(10, 2)`, `(1, 0)` et `("a", 2)`. Quel type d'erreur le dernier cas provoque-t-il ? Ajoute le `except` correspondant.""" ),
        dict(title="Tester son code avec assert et pytest", minutes=35, level="intermediaire",
             objectives="Écrire des tests avec assert\nInstaller et lancer pytest\nTester aussi les cas limites et les erreurs",
             body=r"""Comment savoir que ta fonction marche ? Tu l'essaies à la main, une fois. Puis tu la modifies, et tu ne sais plus si elle marche encore. Un test, c'est cette vérification écrite une fois pour toutes et rejouable en une seconde.

**Quelques mots avant de commencer**

- **Test** : un petit programme qui appelle ton code et vérifie le résultat.
- **assert** : l'instruction qui dit « ceci doit être vrai, sinon c'est une erreur ».
- **Cas limite** : une valeur à la frontière du comportement normal (liste vide, zéro, texte vide…).

## assert

```python
def est_pair(n):
    return n % 2 == 0

assert est_pair(4) is True
assert est_pair(7) is False
assert est_pair(0) is True
print("Tests OK")
```

Si une affirmation est fausse, Python lève `AssertionError`. Tu peux ajouter un message : `assert est_pair(3), "3 n'est pas pair"`.

## pytest

Écrire des `assert` au milieu d'un fichier devient vite brouillon. L'outil **pytest** les range et les lance pour toi.

```bash
pip install pytest
```

Crée `calcul.py` :

```python
def moyenne(valeurs):
    if not valeurs:
        raise ValueError("liste vide")
    return sum(valeurs) / len(valeurs)
```

Puis `test_calcul.py` (le nom doit commencer par `test_`) :

```python
import pytest
from calcul import moyenne

def test_moyenne_simple():
    assert moyenne([10, 20]) == 15

def test_moyenne_un_seul_element():
    assert moyenne([7]) == 7

def test_liste_vide():
    with pytest.raises(ValueError):
        moyenne([])
```

Lance simplement :

```bash
pytest
```

Les points verts te disent que tout passe. En cas d'échec, pytest montre la valeur attendue et la valeur obtenue.

## Que tester ?

- le cas normal ;
- les **cas limites** (vide, zéro, négatif, très grand) ;
- les **erreurs** attendues (avec `pytest.raises`) ;
- chaque bug que tu corriges : écris d'abord le test qui le reproduit, puis corrige.

Évite de tester dix choses dans un même test : un test échoue pour une seule raison, et son nom dit laquelle.

## Plusieurs cas d'un coup

```python
@pytest.mark.parametrize("n, attendu", [(2, True), (3, False), (0, True), (-4, True)])
def test_est_pair(n, attendu):
    assert est_pair(n) is attendu
```

## Essaie toi-même

Écris `est_palindrome(mot)` (même mot lu à l'envers, sans tenir compte des majuscules), puis quatre tests : un palindrome, un non-palindrome, un mot avec majuscules, et la chaîne vide. Décide toi-même ce que doit renvoyer la chaîne vide, et écris-le dans le test : c'est comme ça qu'on documente une règle.""" ),
        dict(title="Déboguer et journaliser avec logging", minutes=30, level="intermediaire",
             objectives="Suivre une méthode pour trouver un bug\nUtiliser logging à la place de print\nChoisir le bon niveau de journal",
             body=r"""Tu écris du code, il ne fait pas ce que tu attends. Normal. La différence entre un débutant et quelqu'un d'efficace, c'est surtout la méthode pour comprendre pourquoi.

**Quelques mots avant de commencer**

- **Bug** : un comportement différent de celui qu'on voulait.
- **Débogueur** : un outil qui exécute le code ligne par ligne et montre les variables.
- **Journal (log)** : des messages datés et classés que le programme écrit pour raconter ce qu'il fait.

## Une méthode en cinq temps

1. **Reproduis** le bug avec le plus petit exemple possible.
2. **Lis** le message d'erreur, en entier, en commençant par la dernière ligne.
3. **Formule** une hypothèse (« la liste est vide à cet endroit »).
4. **Vérifie** l'hypothèse : affiche la valeur, ou utilise le débogueur.
5. **Corrige**, puis ajoute un test pour qu'il ne revienne pas.

Évite de modifier le code au hasard en espérant que ça passe : on perd du temps, et on ajoute de nouveaux bugs.

## print pour comprendre

```python
def moyenne(valeurs):
    print("valeurs reçues :", valeurs)
    total = sum(valeurs)
    print("total :", total)
    return total / len(valeurs)
```

C'est rapide et efficace pour un test. Mais il ne faut pas laisser ces `print` dans le code final : ils polluent la sortie.

## Le débogueur de VS Code

Clique à gauche d'un numéro de ligne pour poser un **point d'arrêt** (un rond rouge), puis lance le fichier avec « Run and Debug » (F5). Le programme s'arrête sur cette ligne. Tu peux alors lire les variables, avancer ligne par ligne (F10) ou entrer dans une fonction (F11). Prends l'habitude de l'utiliser dès qu'un `print` ne suffit plus.

## logging : écrire un journal

```python
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

logging.debug("détail très fin")          # caché au niveau INFO
logging.info("Démarrage du programme")
logging.warning("Stock bas : 3 unités")
logging.error("Paiement refusé")
```

Les niveaux, du moins grave au plus grave : `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`. En choisissant le niveau au démarrage, tu décides quels messages sortent, sans toucher au reste du code. En production on met `INFO` ou `WARNING` ; pendant le développement, `DEBUG`.

## Écrire dans un fichier

```python
logging.basicConfig(filename="app.log", level=logging.INFO)
```

Pour consigner une erreur avec tout son détail :

```python
try:
    1 / 0
except ZeroDivisionError:
    logging.exception("Calcul impossible")
```

## Essaie toi-même

Ajoute du logging à une fonction `traiter_commande(commande)` : un message `INFO` au début, un `WARNING` si la quantité est supérieure au stock, et un `ERROR` (avec `logging.exception`) si une exception survient. Relance avec `level=logging.DEBUG`, puis `level=logging.ERROR`, et compare ce que tu vois.""" ),
    ],
    projects=[
        dict(title="Lire un CSV de ventes",
             brief="""## Mission

Une boutique exporte ses ventes en CSV. Pour que le résultat soit identique chez tout le monde, le contenu est donné directement dans le notebook :

```python
donnees = '''produit,quantite,prix
riz,4,500
maïs,2,300
haricot,5,400'''
```

## Ce que tu dois faire

1. Lis ce texte avec `csv.DictReader` (aide-toi de `io.StringIO(donnees)`, qui fait passer un texte pour un fichier).
2. Pour chaque ligne, calcule `quantite * prix` (pense à convertir les valeurs en nombres).
3. Affiche le total général sous la forme `Total : 4600`.

## Ce que tu rends

Un notebook dont la sortie contient `Total : 4600`.""",
             checks=[{"type": "call", "name": "DictReader", "label": "Tu lis le CSV avec DictReader", "hint": "`csv.DictReader(io.StringIO(donnees))` te donne un dictionnaire par ligne."},
                     {"type": "output", "contains": "Total : 4600", "label": "Le total général est 4600", "hint": "4×500 + 2×300 + 5×400 = 4600. Les valeurs lues sont du texte : convertis-les avec int()."}],
             solution='''import csv, io

donnees = """produit,quantite,prix
riz,4,500
maïs,2,300
haricot,5,400"""

total = 0
for ligne in csv.DictReader(io.StringIO(donnees)):
    total += int(ligne["quantite"]) * int(ligne["prix"])
print(f"Total : {total}")
'''),
        dict(title="Sauvegarde en JSON",
             brief="""## Mission

Sauvegarde un profil utilisateur dans un fichier JSON, puis relis-le pour vérifier que rien ne s'est perdu.

## Ce que tu dois faire

1. Crée le dictionnaire `{"nom": "Amina", "langues": ["fr", "ee"], "actif": True}`.
2. Écris-le dans un fichier temporaire avec `json.dump` (utilise `tempfile.TemporaryDirectory()` ou `pathlib.Path`).
3. Relis le fichier avec `json.load`, puis affiche `relu["nom"]`, `relu["langues"]` et le résultat de `relu == original`.

## Ce que tu rends

Un notebook dont la sortie contient `Amina`, `['fr', 'ee']` et `True`.""",
             checks=[{"type": "call", "name": "dump", "label": "Tu écris avec json.dump", "hint": "`json.dump(donnees, fichier)` écrit dans un fichier ouvert en mode \"w\"."},
                     {"type": "call", "name": "load", "label": "Tu relis avec json.load"},
                     {"type": "output", "contains": "Amina\n['fr', 'ee']\nTrue", "label": "Le profil relu est identique à l'original", "hint": "Affiche le nom, la liste des langues, puis la comparaison `relu == original`."}],
             solution='''import json, tempfile
from pathlib import Path

original = {"nom": "Amina", "langues": ["fr", "ee"], "actif": True}
with tempfile.TemporaryDirectory() as dossier:
    chemin = Path(dossier) / "profil.json"
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(original, f, ensure_ascii=False)
    with open(chemin, encoding="utf-8") as f:
        relu = json.load(f)
print(relu["nom"])
print(relu["langues"])
print(relu == original)
'''),
        dict(title="Saisie sécurisée",
             brief="""## Mission

Un formulaire reçoit des textes qui devraient être des nombres entiers. Il ne doit jamais planter.

## Ce que tu dois faire

1. Écris `lire_entier(texte)` : elle renvoie l'entier correspondant, ou `None` si le texte n'est pas un entier valide (utilise `try` et `except ValueError`).
2. Appelle-la sur `["12", "abc", "7.5", "-3"]` et affiche chaque résultat sur sa ligne.

## Ce que tu rends

Un notebook dont la sortie contient, dans l'ordre : `12`, `None`, `None`, `-3`.""",
             checks=[{"type": "call", "name": "lire_entier", "label": "La fonction lire_entier est appelée"},
                     {"type": "output", "contains": "12\nNone\nNone\n-3", "label": "Les quatre résultats sont corrects", "hint": "« 7.5 » n'est pas un entier : `int(\"7.5\")` lève bien une ValueError."}],
             solution='''def lire_entier(texte):
    try:
        return int(texte)
    except ValueError:
        return None

for t in ["12", "abc", "7.5", "-3"]:
    print(lire_entier(t))
'''),
        dict(title="Tester un palindrome",
             brief="""## Mission

Écris une fonction et prouve qu'elle marche avec des tests.

## Ce que tu dois faire

1. Écris `est_palindrome(mot)` : vrai si le mot se lit pareil à l'endroit et à l'envers, sans tenir compte des majuscules.
2. Vérifie avec des `assert` : `"kayak"` est un palindrome, `"Python"` non, `"Radar"` oui.
3. Affiche le résultat de chacun des trois mots (un par ligne), puis la phrase `Tous les tests passent`.

## Ce que tu rends

Un notebook dont la sortie contient `True`, `False`, `True` puis `Tous les tests passent`.""",
             checks=[{"type": "call", "name": "est_palindrome", "label": "La fonction est_palindrome est appelée"},
                     {"type": "output", "contains": "True\nFalse\nTrue\nTous les tests passent", "label": "Les trois résultats et le message final sont affichés", "hint": "Compare `mot.lower()` avec `mot.lower()[::-1]`."}],
             solution='''def est_palindrome(mot):
    mot = mot.lower()
    return mot == mot[::-1]

assert est_palindrome("kayak") is True
assert est_palindrome("Python") is False
assert est_palindrome("Radar") is True
for m in ["kayak", "Python", "Radar"]:
    print(est_palindrome(m))
print("Tous les tests passent")
'''),
        dict(title="Journal d'événements",
             brief="""## Mission

Une application doit raconter ce qu'elle fait. Configure `logging` pour qu'il écrive à l'écran (et non dans un fichier), au format `NIVEAU:message`.

## Ce que tu dois faire

1. Configure avec `logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(levelname)s:%(message)s", force=True)`.
2. Écris quatre messages : un `debug("détail")`, un `info("Démarrage")`, un `warning("Stock bas")` et un `error("Paiement refusé")`.

Le message `debug` ne doit pas apparaître (le niveau est `INFO`).

## Ce que tu rends

Un notebook dont la sortie contient `INFO:Démarrage`, `WARNING:Stock bas` et `ERROR:Paiement refusé`, dans cet ordre.""",
             checks=[{"type": "call", "name": "basicConfig", "label": "Tu configures logging avec basicConfig"},
                     {"type": "call", "name": "warning", "label": "Tu écris un avertissement avec warning"},
                     {"type": "output", "contains": "INFO:Démarrage\nWARNING:Stock bas\nERROR:Paiement refusé", "label": "Les trois messages sont dans le bon ordre", "hint": "Utilise `format=\"%(levelname)s:%(message)s\"`."}],
             solution='''import logging, sys

logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(levelname)s:%(message)s", force=True)
logging.debug("détail")
logging.info("Démarrage")
logging.warning("Stock bas")
logging.error("Paiement refusé")
'''),
    ],
    quiz=[
        ("Pourquoi écrit-on `with open(...) as f` plutôt que `open(...)` seul ?", "`with` ferme automatiquement le fichier à la fin du bloc, même si une erreur survient.",
         [("Le fichier est fermé automatiquement", True), ("Le fichier s'ouvre plus vite", False), ("Le fichier est chiffré", False), ("Python l'exige pour lire du texte", False)]),
        ("Quelle valeur lit `csv.DictReader` pour la colonne `quantite` ?", "Un fichier CSV ne contient que du texte : il faut convertir avec `int()` ou `float()` pour calculer.",
         [("Du texte (str)", True), ("Un entier (int)", False), ("Un nombre à virgule (float)", False), ("Un booléen", False)]),
        ("Que fait `json.loads(texte)` ?", "Le `s` signifie *string* : `loads` transforme un texte JSON en objet Python, alors que `load` lit un fichier.",
         [("Transforme un texte JSON en dictionnaire ou liste", True), ("Écrit un dictionnaire dans un fichier", False), ("Ouvre un fichier JSON", False), ("Vérifie qu'un fichier existe", False)]),
        ("Pourquoi éviter un `except:` sans type d'erreur ?", "Il attrape aussi des erreurs inattendues et cache les vrais bugs : on précise le type attendu.",
         [("Il cache des bugs imprévus", True), ("Il ralentit le programme", False), ("Il n'est pas autorisé en Python", False), ("Il change le type de l'erreur", False)]),
        ("Que fait `logging.warning(\"Stock bas\")` si le niveau configuré est `ERROR` ?", "Un message n'est écrit que si son niveau est au moins égal à celui configuré : WARNING est moins grave qu'ERROR, il est donc ignoré.",
         [("Rien : le message est ignoré", True), ("Il s'affiche normalement", False), ("Il lève une exception", False), ("Il est enregistré dans un fichier", False)]),
    ],
)

COURSE_4 = dict(
    number=4, track="dev", art="objects",
    title="Programmation orientée objet",
    summary="Classes, héritage, méthodes spéciales, dataclasses et composition : organiser un programme qui grandit.",
    lessons=[
        dict(title="Classes et objets", minutes=35, level="intermediaire",
             objectives="Définir une classe avec __init__\nDistinguer attributs et méthodes\nCréer plusieurs objets indépendants",
             body=r"""Quand un programme manipule des choses qui ont des données *et* des comportements (un compte bancaire, un produit, un élève), il devient pratique de les regrouper dans une classe.

**Quelques mots avant de commencer**

- **Classe** : le plan, le modèle d'un type d'objet.
- **Objet** (ou **instance**) : un exemplaire concret construit à partir de la classe.
- **Attribut** : une donnée qui appartient à l'objet.
- **Méthode** : une fonction qui appartient à l'objet.

## Une première classe

```python
class Compte:
    def __init__(self, titulaire, solde=0):
        self.titulaire = titulaire
        self.solde = solde

    def deposer(self, montant):
        self.solde += montant

    def resume(self):
        return f"{self.titulaire} : {self.solde} €"

amina = Compte("Amina", 100)
kofi = Compte("Kofi")
amina.deposer(50)
print(amina.resume())   # Amina : 150 €
print(kofi.resume())    # Kofi : 0 €
```

Quelques points qui déroutent au début :

- `__init__` est appelée automatiquement à la création : c'est le **constructeur**.
- `self` désigne *l'objet courant*. Python le passe tout seul en premier argument : quand tu écris `amina.deposer(50)`, la méthode reçoit `self=amina` et `montant=50`.
- Chaque objet a **ses propres** attributs : modifier `amina` ne change pas `kofi`.

## Attributs de classe et d'instance

```python
class Produit:
    tva = 0.18                  # attribut de classe : partagé par tous

    def __init__(self, nom, prix_ht):
        self.nom = nom          # attribut d'instance : propre à chaque objet
        self.prix_ht = prix_ht

    def prix_ttc(self):
        return self.prix_ht * (1 + self.tva)
```

## Protéger ses données

Python n'interdit rien, mais une convention dit : un nom qui commence par `_` est interne, « n'y touche pas depuis l'extérieur ».

```python
class Compte:
    def __init__(self, solde):
        self._solde = solde

    @property
    def solde(self):
        return self._solde        # lecture seule depuis l'extérieur
```

Avec `@property`, on lit `compte.solde` comme un attribut, mais on ne peut pas l'écraser par erreur.

## Pourquoi des classes ?

Elles ne rendent pas le code magique. Elles servent à garder ensemble ce qui va ensemble, et à donner un nom clair aux concepts de ton programme. Si une classe n'a qu'une méthode, une simple fonction suffit souvent.

## Essaie toi-même

Écris une classe `Rectangle` (largeur, hauteur) avec les méthodes `aire()` et `perimetre()`. Crée-en deux, affiche leurs aires, puis ajoute une méthode `est_carre()`.""" ),
        dict(title="Héritage et polymorphisme", minutes=35, level="intermediaire",
             objectives="Créer une classe fille avec super()\nRedéfinir une méthode\nProfiter du polymorphisme pour écrire un code général",
             body=r"""Un carré est un rectangle particulier, un salarié est une personne particulière. L'héritage permet de reprendre une classe existante et de la spécialiser, sans tout réécrire.

**Quelques mots avant de commencer**

- **Classe mère** (ou de base) : celle qu'on reprend.
- **Classe fille** : celle qui hérite et ajoute ou modifie des choses.
- **Redéfinition** : une méthode de la fille remplace celle de la mère.
- **Polymorphisme** : des objets différents répondent au même appel, chacun à sa façon.

## Hériter

```python
class Forme:
    def __init__(self, nom):
        self.nom = nom

    def aire(self):
        return 0

    def decrire(self):
        return f"{self.nom} d'aire {self.aire()}"

class Rectangle(Forme):
    def __init__(self, largeur, hauteur):
        super().__init__("Rectangle")
        self.largeur = largeur
        self.hauteur = hauteur

    def aire(self):
        return self.largeur * self.hauteur

class Carre(Rectangle):
    def __init__(self, cote):
        super().__init__(cote, cote)
        self.nom = "Carré"
```

`class Rectangle(Forme)` signifie « Rectangle hérite de Forme ». `super()` donne accès à la classe mère, ce qui permet de réutiliser son `__init__`.

## Le polymorphisme en action

```python
import math

class Cercle(Forme):
    def __init__(self, rayon):
        super().__init__("Cercle")
        self.rayon = rayon

    def aire(self):
        return round(math.pi * self.rayon ** 2, 2)

formes = [Rectangle(3, 4), Carre(5), Cercle(1)]
for f in formes:
    print(f.decrire())
```

La boucle ne sait pas quelle forme elle manipule : elle appelle `decrire()`, et chaque objet fait ce qu'il faut. Ajouter une nouvelle forme ne demande pas de toucher à la boucle. C'est tout l'intérêt.

## Tester le type

```python
print(isinstance(Carre(2), Rectangle))   # True
print(isinstance(Carre(2), Cercle))      # False
print(issubclass(Carre, Forme))          # True
```

## Quand ne pas hériter

L'héritage exprime « **est un** ». Un carré *est un* rectangle : bien. Un moteur n'est pas une voiture : une voiture *a un* moteur, et on utilise alors la composition (leçon 4). Une hiérarchie de plus de deux ou trois niveaux devient difficile à suivre.

## Essaie toi-même

Crée une classe mère `Employe` (nom, salaire_base) avec une méthode `salaire()`, puis une classe `Commercial` qui ajoute une commission à son salaire. Affiche les salaires d'une liste mixte d'employés avec une seule boucle.""" ),
        dict(title="Méthodes spéciales et dataclasses", minutes=30, level="intermediaire",
             objectives="Personnaliser l'affichage et la comparaison d'un objet\nRedéfinir des opérateurs comme +\nGagner du temps avec @dataclass",
             body=r"""Quand tu fais `print(objet)` sur une de tes classes, tu obtiens souvent quelque chose comme `<__main__.Compte object at 0x7f...>`. Pas très parlant. Les méthodes spéciales permettent d'expliquer à Python comment afficher, comparer ou additionner tes objets.

**Quelques mots avant de commencer**

- **Méthode spéciale** (ou « dunder ») : une méthode dont le nom est entouré de doubles tirets bas, comme `__init__`. Python les appelle lui-même.
- **dataclass** : un décorateur qui fabrique automatiquement le constructeur et l'affichage d'une classe qui sert surtout à stocker des données.

## Afficher : __repr__ et __str__

```python
class Vecteur:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Vecteur({self.x}, {self.y})"

v = Vecteur(1, 2)
print(v)        # Vecteur(1, 2)
```

`__repr__` est pensée pour le programmeur (idéalement, du code qui recrée l'objet). `__str__` est pensée pour l'utilisateur final. Si seule `__repr__` existe, Python l'utilise aussi pour `print`.

## Comparer et calculer

```python
class Vecteur:
    # ... __init__ et __repr__ comme ci-dessus

    def __eq__(self, autre):
        return self.x == autre.x and self.y == autre.y

    def __add__(self, autre):
        return Vecteur(self.x + autre.x, self.y + autre.y)

print(Vecteur(1, 2) + Vecteur(3, 4))        # Vecteur(4, 6)
print(Vecteur(1, 2) == Vecteur(1, 2))       # True
```

Quelques autres : `__len__` (pour `len(objet)`), `__lt__` (pour `<` et `sorted`), `__getitem__` (pour `objet[0]`), `__contains__` (pour `in`).

## @dataclass : moins de code répété

Une classe qui ne fait que porter des données demande d'écrire un `__init__`, un `__repr__` et un `__eq__` identiques à chaque fois. `@dataclass` les écrit pour toi :

```python
from dataclasses import dataclass, field

@dataclass
class Produit:
    nom: str
    prix: float
    stock: int = 0
    tags: list = field(default_factory=list)

    def valeur_stock(self):
        return self.prix * self.stock

riz = Produit("riz", 500, stock=10)
print(riz)                     # Produit(nom='riz', prix=500, stock=10, tags=[])
print(riz.valeur_stock())      # 5000
print(riz == Produit("riz", 500, 10))   # True
```

Les annotations (`nom: str`) définissent les champs, dans l'ordre. Pour une valeur par défaut qui est une liste ou un dictionnaire, utilise `field(default_factory=list)` : sinon tous les objets partageraient la même liste.

Option pratique : `@dataclass(frozen=True)` rend l'objet non modifiable, et `@dataclass(order=True)` permet de les trier.

## Essaie toi-même

Crée une dataclass `Etudiant` (nom, notes: list) avec une méthode `moyenne()`. Mets trois étudiants dans une liste et affiche-les triés par moyenne décroissante avec `sorted(..., key=...)`.""" ),
        dict(title="Composition et bonnes pratiques", minutes=35, level="intermediaire",
             objectives="Assembler des objets plutôt que tout faire hériter\nSéparer les responsabilités\nAppliquer quelques principes simples de conception",
             body=r"""Quand on découvre l'héritage, on a tendance à tout faire hériter de tout. En pratique, on assemble plus souvent des objets entre eux. On appelle ça la composition.

**Quelques mots avant de commencer**

- **Composition** : un objet en contient d'autres (« a un »).
- **Responsabilité** : le travail dont une classe s'occupe. Une classe, une responsabilité.
- **Couplage** : le degré de dépendance entre deux morceaux de code. On le veut faible.

## Composer des objets

Une bibliothèque *a des* livres. Elle ne *est* pas un livre.

```python
from dataclasses import dataclass

@dataclass
class Livre:
    titre: str
    disponible: bool = True

class Bibliotheque:
    def __init__(self):
        self.livres = []

    def ajouter(self, titre):
        self.livres.append(Livre(titre))

    def emprunter(self, titre):
        for livre in self.livres:
            if livre.titre == titre and livre.disponible:
                livre.disponible = False
                return True
        return False

    def disponibles(self):
        return [l.titre for l in self.livres if l.disponible]
```

`Bibliotheque` s'appuie sur `Livre` sans en hériter. Si demain un livre a un auteur et un ISBN, seule la classe `Livre` change.

## Une classe, une responsabilité

Une classe `Commande` qui calcule le total, envoie des e-mails, écrit dans la base et génère un PDF fait trop de choses. À la moindre modification, tu risques de casser les trois autres. Découpe :

- `Commande` : les lignes et le total ;
- `Mailer` : l'envoi des e-mails ;
- `CommandeRepository` : la sauvegarde.

Chacune se teste séparément.

## Donner ce dont on a besoin

```python
class Notificateur:
    def __init__(self, envoyer):
        self.envoyer = envoyer            # une fonction qu'on nous fournit

    def prevenir(self, message):
        self.envoyer(message)

notif = Notificateur(print)               # en vrai : un envoi d'e-mail
notif.prevenir("Commande reçue")
```

Au lieu de créer elle-même l'outil dont elle dépend, la classe le **reçoit**. En test, on lui passe un faux outil. C'est une idée simple (on parle d'*injection de dépendance*), mais elle change tout à la facilité de test.

## Quelques réflexes

- Des noms clairs : `Facture`, `calculer_total`, pas `Obj1`, `faire()`.
- Des méthodes courtes, qui font une chose.
- Préfère la composition à l'héritage quand tu hésites.
- Ne crée pas de classe « au cas où » : une fonction suffit souvent.
- Valide tôt : refuse un montant négatif dans `__init__`, pas trois appels plus loin.

## Essaie toi-même

Modélise un panier : une classe `LignePanier` (produit, prix, quantité) et une classe `Panier` qui contient des lignes, avec `ajouter(...)`, `total()` et `nombre_articles()`. Écris ensuite trois tests avec `assert`.""" ),
    ],
    projects=[
        dict(title="Compte bancaire",
             brief="""## Mission

Modélise un compte bancaire simple avec une classe.

## Ce que tu dois faire

1. Crée la classe `CompteBancaire` avec un `solde` de départ à 0, une méthode `deposer(montant)` et une méthode `retirer(montant)`. Un retrait supérieur au solde doit lever `ValueError("Fonds insuffisants")`.
2. Dépose 1000, retire 300, puis tente de retirer 2000 : intercepte l'erreur et affiche son message.
3. Affiche enfin le solde.

## Ce que tu rends

Un notebook dont la sortie contient `Fonds insuffisants` puis `700`.""",
             checks=[{"type": "call", "name": "CompteBancaire", "label": "Tu crées un CompteBancaire"},
                     {"type": "call", "name": "retirer", "label": "Tu appelles retirer"},
                     {"type": "output", "contains": "Fonds insuffisants\n700", "label": "L'erreur est gérée et le solde final est 700", "hint": "Le retrait refusé ne doit pas modifier le solde."}],
             solution='''class CompteBancaire:
    def __init__(self):
        self.solde = 0

    def deposer(self, montant):
        self.solde += montant

    def retirer(self, montant):
        if montant > self.solde:
            raise ValueError("Fonds insuffisants")
        self.solde -= montant

compte = CompteBancaire()
compte.deposer(1000)
compte.retirer(300)
try:
    compte.retirer(2000)
except ValueError as e:
    print(e)
print(compte.solde)
'''),
        dict(title="Hiérarchie de formes",
             brief="""## Mission

Calcule des aires avec une petite hiérarchie de classes.

## Ce que tu dois faire

1. Une classe `Forme` avec une méthode `aire()` qui renvoie 0.
2. `Rectangle(largeur, hauteur)` hérite de `Forme`. `Carre(cote)` hérite de `Rectangle` en appelant `super().__init__`.
3. `Cercle(rayon)` hérite de `Forme` et renvoie `round(math.pi * rayon ** 2, 2)`.
4. Affiche, dans une boucle sur la liste `[Rectangle(3, 4), Carre(5), Cercle(1)]`, l'aire de chaque forme.

## Ce que tu rends

Un notebook dont la sortie contient `12`, `25` et `3.14`, dans cet ordre.""",
             checks=[{"type": "call", "name": "super", "label": "Tu utilises super()"},
                     {"type": "call", "name": "Cercle", "label": "Tu crées un Cercle"},
                     {"type": "output", "contains": "12\n25\n3.14", "label": "Les trois aires sont correctes", "hint": "3×4 = 12, 5×5 = 25 et π×1² arrondi à 2 décimales = 3.14."}],
             solution='''import math

class Forme:
    def aire(self):
        return 0

class Rectangle(Forme):
    def __init__(self, largeur, hauteur):
        self.largeur = largeur
        self.hauteur = hauteur

    def aire(self):
        return self.largeur * self.hauteur

class Carre(Rectangle):
    def __init__(self, cote):
        super().__init__(cote, cote)

class Cercle(Forme):
    def __init__(self, rayon):
        self.rayon = rayon

    def aire(self):
        return round(math.pi * self.rayon ** 2, 2)

for forme in [Rectangle(3, 4), Carre(5), Cercle(1)]:
    print(forme.aire())
'''),
        dict(title="Inventaire avec dataclass",
             brief="""## Mission

Gère un petit stock avec une `dataclass`.

## Ce que tu dois faire

1. Crée `@dataclass class Produit` avec `nom`, `prix` et `stock` (0 par défaut), et une méthode `valeur_stock()` qui renvoie `prix * stock`.
2. Crée la liste : riz (500, 10), huile (1200, 3), sel (150, 20).
3. Affiche la valeur totale du stock, puis le nom du produit le plus cher (avec `max(..., key=...)` ou `sorted`).

## Ce que tu rends

Un notebook dont la sortie contient `11600` puis `huile`.""",
             checks=[{"type": "call", "name": "Produit", "label": "Tu crées des Produit"},
                     {"type": "call", "name": ["max", "sorted"], "label": "Tu cherches le produit le plus cher avec max ou sorted"},
                     {"type": "output", "contains": "11600\nhuile", "label": "La valeur du stock et le produit le plus cher sont corrects", "hint": "5000 + 3600 + 3000 = 11600."}],
             solution='''from dataclasses import dataclass

@dataclass
class Produit:
    nom: str
    prix: float
    stock: int = 0

    def valeur_stock(self):
        return self.prix * self.stock

produits = [Produit("riz", 500, 10), Produit("huile", 1200, 3), Produit("sel", 150, 20)]
print(sum(p.valeur_stock() for p in produits))
print(max(produits, key=lambda p: p.prix).nom)
'''),
        dict(title="Vecteurs et opérateurs",
             brief="""## Mission

Apprends à Python à additionner et comparer tes propres objets.

## Ce que tu dois faire

1. Crée la classe `Vecteur(x, y)` avec `__repr__` (qui affiche `Vecteur(4, 6)`), `__add__` (addition composante par composante) et `__eq__`.
2. Affiche `Vecteur(1, 2) + Vecteur(3, 4)`.
3. Affiche ensuite le résultat de `Vecteur(1, 2) + Vecteur(3, 4) == Vecteur(4, 6)`.

## Ce que tu rends

Un notebook dont la sortie contient `Vecteur(4, 6)` puis `True`.""",
             checks=[{"type": "call", "name": "Vecteur", "label": "Tu crées des Vecteur"},
                     {"type": "output", "contains": "Vecteur(4, 6)\nTrue", "label": "L'addition et la comparaison fonctionnent", "hint": "Pense à renvoyer un nouveau `Vecteur` dans `__add__`."}],
             solution='''class Vecteur:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Vecteur({self.x}, {self.y})"

    def __add__(self, autre):
        return Vecteur(self.x + autre.x, self.y + autre.y)

    def __eq__(self, autre):
        return self.x == autre.x and self.y == autre.y

print(Vecteur(1, 2) + Vecteur(3, 4))
print(Vecteur(1, 2) + Vecteur(3, 4) == Vecteur(4, 6))
'''),
        dict(title="Bibliothèque de prêts",
             brief="""## Mission

Modélise une bibliothèque qui prête des livres, avec de la composition.

## Ce que tu dois faire

1. Une classe `Livre` (titre, disponible=True).
2. Une classe `Bibliotheque` qui contient une liste de livres, avec `ajouter(titre)`, `emprunter(titre)` (renvoie `True` si le livre était disponible, `False` sinon) et `disponibles()` (liste des titres disponibles).
3. Ajoute « Python pour tous », « Les Misérables » et « Algèbre ». Emprunte deux fois « Python pour tous » en affichant le résultat de chaque appel, puis affiche le nombre de livres disponibles.

## Ce que tu rends

Un notebook dont la sortie contient `True`, `False` puis `2`.""",
             checks=[{"type": "call", "name": "Bibliotheque", "label": "Tu crées une Bibliotheque"},
                     {"type": "call", "name": "emprunter", "label": "Tu appelles emprunter"},
                     {"type": "output", "contains": "True\nFalse\n2", "label": "Premier prêt accepté, second refusé, 2 livres restants", "hint": "Un livre emprunté passe à `disponible = False`."}],
             solution='''class Livre:
    def __init__(self, titre):
        self.titre = titre
        self.disponible = True

class Bibliotheque:
    def __init__(self):
        self.livres = []

    def ajouter(self, titre):
        self.livres.append(Livre(titre))

    def emprunter(self, titre):
        for livre in self.livres:
            if livre.titre == titre and livre.disponible:
                livre.disponible = False
                return True
        return False

    def disponibles(self):
        return [l.titre for l in self.livres if l.disponible]

b = Bibliotheque()
for t in ["Python pour tous", "Les Misérables", "Algèbre"]:
    b.ajouter(t)
print(b.emprunter("Python pour tous"))
print(b.emprunter("Python pour tous"))
print(len(b.disponibles()))
'''),
    ],
    quiz=[
        ("À quoi sert `self` dans une méthode ?", "`self` désigne l'objet sur lequel la méthode est appelée ; Python le passe automatiquement en premier argument.",
         [("À désigner l'objet courant", True), ("À désigner la classe mère", False), ("À créer une variable globale", False), ("C'est un mot réservé sans effet", False)]),
        ("Que fait `super().__init__(...)` dans une classe fille ?", "Il appelle le constructeur de la classe mère, pour réutiliser son initialisation au lieu de la recopier.",
         [("Il appelle le constructeur de la classe mère", True), ("Il crée une deuxième instance", False), ("Il supprime la classe mère", False), ("Il copie tous les attributs", False)]),
        ("Quelle méthode spéciale définit ce qu'affiche `print(objet)` quand il n'y a pas de `__str__` ?", "`print` retombe sur `__repr__` si `__str__` n'est pas définie.",
         [("__repr__", True), ("__init__", False), ("__print__", False), ("__show__", False)]),
        ("Pourquoi écrire `field(default_factory=list)` dans une dataclass ?", "Une valeur par défaut modifiable (liste, dictionnaire) serait partagée par tous les objets ; la fabrique crée une nouvelle liste pour chacun.",
         [("Pour que chaque objet ait sa propre liste", True), ("Pour rendre la liste non modifiable", False), ("Pour trier la liste", False), ("C'est obligatoire pour toute valeur par défaut", False)]),
        ("Une voiture contient un moteur. Quelle relation choisir ?", "Une voiture *a un* moteur : c'est de la composition. L'héritage exprime « est un ».",
         [("La composition : la voiture a un moteur", True), ("L'héritage : la voiture hérite de Moteur", False), ("L'héritage : le moteur hérite de Voiture", False), ("Aucune des deux ne convient", False)]),
    ],
)

COURSE_5 = dict(
    number=5, track="dev", art="api",
    title="Applications et API",
    summary="Construire un outil en ligne de commande, consommer une API, versionner avec Git, puis assembler un vrai projet.",
    lessons=[
        dict(title="Écrire un outil en ligne de commande", minutes=30, level="intermediaire",
             objectives="Recevoir des arguments avec argparse\nDéfinir des options et des valeurs par défaut\nRendre un script exécutable proprement",
             body=r"""Beaucoup d'outils du quotidien sont des commandes qu'on lance depuis le terminal : `git`, `pip`, `python`. Savoir en écrire une, c'est transformer un script en vrai outil que tu peux relancer avec des paramètres différents.

**Quelques mots avant de commencer**

- **Argument** : une valeur donnée sur la ligne de commande (`python outil.py 3 4`).
- **Option** : un argument nommé, qui commence par `--` (`--op produit`).
- **CLI** (*Command Line Interface*) : un programme qu'on utilise en ligne de commande.

## Les arguments bruts

```python
import sys
print(sys.argv)
```

`python outil.py a b` affiche `['outil.py', 'a', 'b']`. C'est limité : pas d'aide, pas de vérification. Le module `argparse` fait mieux.

## argparse

```python
import argparse

parser = argparse.ArgumentParser(description="Additionne ou multiplie des nombres")
parser.add_argument("nombres", nargs="+", type=int, help="les nombres à traiter")
parser.add_argument("--op", choices=["somme", "produit"], default="somme",
                    help="l'opération (par défaut : somme)")

args = parser.parse_args()
if args.op == "somme":
    print(sum(args.nombres))
else:
    resultat = 1
    for n in args.nombres:
        resultat *= n
    print(resultat)
```

Essaie dans le terminal :

```bash
python calcul.py 2 3 4
python calcul.py 2 3 4 --op produit
python calcul.py --help
```

`argparse` fabrique le `--help` tout seul, convertit les types (`type=int`) et refuse une valeur hors `choices` avec un message clair.

## Les trois sortes d'arguments

| Sorte | Exemple | Définition |
|---|---|---|
| Positionnel | `3 4` | `add_argument("nombres")` |
| Option avec valeur | `--op produit` | `add_argument("--op")` |
| Interrupteur | `--verbeux` | `add_argument("--verbeux", action="store_true")` |

## Tester sans terminal

Pour tester, `parse_args` accepte une liste, comme si c'était la ligne de commande :

```python
args = parser.parse_args(["2", "3", "--op", "produit"])
print(args.nombres, args.op)    # [2, 3] produit
```

## Une structure propre

```python
def principal(argv=None):
    args = parser.parse_args(argv)
    ...

if __name__ == "__main__":
    principal()
```

Séparer la logique de `argparse` rend ton code testable, comme vu dans le cours précédent.

## Essaie toi-même

Écris `salutation.py` qui prend un `nom`, une option `--langue` (`fr` ou `en`, `fr` par défaut) et un interrupteur `--cri` qui met le message en majuscules. Teste les quatre combinaisons.""" ),
        dict(title="Consommer une API avec requests et JSON", minutes=35, level="intermediaire",
             objectives="Comprendre ce qu'est une API HTTP\nFaire une requête GET avec requests\nGérer les codes d'état et les erreurs réseau",
             body=r"""Une grande partie du web moderne repose sur des API : des services qu'un programme interroge pour obtenir des données (météo, taux de change, résultats…). Toi, côté Python, tu envoies une requête et tu reçois du JSON.

**Quelques mots avant de commencer**

- **API** : une interface par laquelle un programme parle à un autre.
- **HTTP** : le protocole du web. Une **requête** (GET pour lire, POST pour envoyer) reçoit une **réponse**.
- **Code d'état** : un nombre qui résume la réponse : `200` OK, `404` introuvable, `500` erreur du serveur.
- **JSON** : le format de texte dans lequel la plupart des API répondent.

## Installer requests

```bash
pip install requests
```

## Une requête GET

```python
import requests

reponse = requests.get("https://api.exemple.com/utilisateurs", timeout=10)
print(reponse.status_code)     # 200
donnees = reponse.json()       # transforme le JSON en dictionnaires et listes
print(donnees[0]["nom"])
```

Ne fais **jamais** une requête sans `timeout` : sans lui, ton programme peut attendre indéfiniment si le serveur ne répond pas.

## Paramètres et en-têtes

```python
reponse = requests.get(
    "https://api.exemple.com/recherche",
    params={"ville": "Lomé", "limite": 5},       # devient ?ville=Lomé&limite=5
    headers={"Authorization": "Bearer MON_JETON"},
    timeout=10,
)
```

Les clés d'API ne se mettent jamais directement dans le code : lis-les depuis une variable d'environnement avec `os.environ["MA_CLE"]`.

## Envoyer des données

```python
reponse = requests.post(
    "https://api.exemple.com/taches",
    json={"titre": "Écrire le rapport", "faite": False},
    timeout=10,
)
```

L'argument `json=` convertit le dictionnaire et ajoute lui-même les bons en-têtes.

## Gérer les échecs

```python
import requests

def recuperer(url):
    try:
        reponse = requests.get(url, timeout=10)
        reponse.raise_for_status()      # lève une erreur si le code est 4xx ou 5xx
        return reponse.json()
    except requests.Timeout:
        print("Le serveur met trop de temps à répondre")
    except requests.HTTPError as e:
        print(f"Erreur HTTP : {e}")
    except requests.RequestException as e:
        print(f"Problème réseau : {e}")
    return None
```

Un réseau n'est jamais fiable. Un programme sérieux prévoit les trois cas : trop lent, refusé, coupé.

## Lire un JSON imbriqué

```python
meteo = {"ville": "Lomé", "prevision": [{"jour": "lundi", "temp": 31}, {"jour": "mardi", "temp": 29}]}
for p in meteo["prevision"]:
    print(p["jour"], p["temp"])
```

Pour t'entraîner sans réseau, un `json.loads(texte)` sur une réponse copiée suffit, et c'est ce que feront les projets de ce cours.

## Essaie toi-même

Trouve une API publique gratuite sans clé (par exemple celle d'un service de blagues ou de jours fériés), affiche une information de sa réponse et gère le cas où le service est injoignable en coupant ta connexion.""" ),
        dict(title="Versionner son code avec Git et GitHub", minutes=35, level="intermediaire",
             objectives="Créer un dépôt et enregistrer des commits\nTravailler avec des branches\nPublier son code sur GitHub",
             body=r"""Tu as sûrement déjà eu des fichiers `projet_final.py`, `projet_final2.py` et `projet_vraiment_final.py`. Git remplace cette pratique : il garde toute l'histoire de ton projet, te permet d'y revenir, et de travailler à plusieurs sans s'écraser.

**Quelques mots avant de commencer**

- **Dépôt** (*repository*) : le dossier du projet avec son historique.
- **Commit** : une photo de ton projet à un instant donné, avec un message qui explique ce qui change.
- **Branche** : une ligne de travail parallèle, pour essayer sans risque.
- **GitHub** : un site qui héberge des dépôts Git et permet de collaborer.

## Installer et configurer

Installe Git depuis git-scm.com, puis dis-lui qui tu es (une seule fois) :

```bash
git config --global user.name "Amina Kodjo"
git config --global user.email "amina@exemple.com"
```

## Le cycle de base

```bash
git init                      # transforme le dossier en dépôt
git status                    # que s'est-il passé ?
git add main.py               # prépare ce fichier pour le commit
git commit -m "Ajoute la lecture du CSV"
git log --oneline             # l'historique
```

Retiens la logique en trois zones : tu **modifies** un fichier, tu le **prépares** avec `add`, tu l'**enregistres** avec `commit`. Fais des commits petits et fréquents, avec des messages qui expliquent le *pourquoi* : « Corrige le calcul de la TVA » vaut mieux que « modif ».

## Ignorer des fichiers

Certains fichiers ne doivent jamais être versionnés : environnement virtuel, clés secrètes, fichiers temporaires. Liste-les dans un fichier `.gitignore` :

```text
.venv/
__pycache__/
.env
*.log
```

## Les branches

```bash
git switch -c ajout-export      # crée et change de branche
# ... tu travailles, tu fais des commits ...
git switch main
git merge ajout-export          # ramène le travail dans main
```

Une branche par fonctionnalité te laisse tester sans abîmer la version qui marche.

## GitHub

Crée un dépôt vide sur github.com, puis :

```bash
git remote add origin https://github.com/ton-compte/mon-projet.git
git push -u origin main
```

Pour récupérer le travail des autres : `git pull`. Pour copier un dépôt existant : `git clone <adresse>`.

## Les conflits

Si deux personnes modifient la même ligne, Git ne devine pas : il marque le fichier avec des repères `<<<<<<<` / `>>>>>>>`. Ouvre le fichier, garde la bonne version, supprime les repères, puis refais un `add` et un `commit`. C'est normal et ça arrive à tout le monde.

## Un conseil de portfolio

Ton profil GitHub est ta vitrine. Un dépôt avec un README clair (ce que fait le projet, comment le lancer, une capture d'écran) vaut plus qu'un code brillant que personne ne comprend.

## Essaie toi-même

Dans un dossier vide : crée un dépôt, ajoute un `bonjour.py`, fais un premier commit, crée une branche, modifie le fichier, fais un second commit, fusionne dans `main`, puis lis l'historique avec `git log --oneline --graph`.""" ),
        dict(title="Projet fil rouge : un gestionnaire de tâches", minutes=45, level="intermediaire",
             objectives="Assembler classes, fichiers JSON, erreurs et tests dans un seul projet\nStructurer un projet en plusieurs fichiers\nPréparer un dépôt propre pour ton portfolio",
             body=r"""Tout ce que tu as vu dans les cinq cours se rejoint ici. Tu vas construire un gestionnaire de tâches en ligne de commande, de A à Z, avec la méthode qu'on utilise en vrai : on avance par petites étapes, et chaque étape fonctionne avant la suivante.

**Ce que fera l'outil**

```bash
python taches.py ajouter "Écrire le rapport"
python taches.py liste
python taches.py terminer 1
```

## Étape 1 : le modèle

Une dataclass pour la tâche, une classe pour la collection.

```python
from dataclasses import dataclass, asdict

@dataclass
class Tache:
    id: int
    titre: str
    faite: bool = False

class Gestionnaire:
    def __init__(self):
        self.taches = []

    def ajouter(self, titre):
        tache = Tache(id=len(self.taches) + 1, titre=titre)
        self.taches.append(tache)
        return tache

    def terminer(self, id):
        for t in self.taches:
            if t.id == id:
                t.faite = True
                return
        raise KeyError(f"Tâche {id} introuvable")

    def en_cours(self):
        return [t for t in self.taches if not t.faite]
```

Avant d'aller plus loin, écris les tests : ajouter deux tâches, en terminer une, vérifier que `en_cours()` en renvoie une, vérifier que terminer un numéro inconnu lève `KeyError`.

## Étape 2 : la sauvegarde

```python
import json
from pathlib import Path

class Gestionnaire:
    # ... méthodes précédentes ...

    def sauvegarder(self, chemin):
        donnees = [asdict(t) for t in self.taches]
        Path(chemin).write_text(json.dumps(donnees, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def charger(cls, chemin):
        g = cls()
        fichier = Path(chemin)
        if fichier.exists():
            g.taches = [Tache(**d) for d in json.loads(fichier.read_text(encoding="utf-8"))]
        return g
```

`asdict` transforme une dataclass en dictionnaire ; `Tache(**d)` fait l'inverse. Le premier lancement, sans fichier, démarre avec une liste vide.

## Étape 3 : la ligne de commande

```python
import argparse

def principal(argv=None):
    parser = argparse.ArgumentParser(description="Gestionnaire de tâches")
    sous = parser.add_subparsers(dest="commande", required=True)
    sous.add_parser("liste")
    p = sous.add_parser("ajouter"); p.add_argument("titre")
    p = sous.add_parser("terminer"); p.add_argument("id", type=int)

    args = parser.parse_args(argv)
    g = Gestionnaire.charger("taches.json")
    if args.commande == "ajouter":
        g.ajouter(args.titre)
    elif args.commande == "terminer":
        try:
            g.terminer(args.id)
        except KeyError as e:
            print(e)
    else:
        for t in g.taches:
            print(f"[{'x' if t.faite else ' '}] {t.id}. {t.titre}")
    g.sauvegarder("taches.json")

if __name__ == "__main__":
    principal()
```

## Étape 4 : ranger le projet

```text
gestionnaire-taches/
  taches.py           # point d'entrée
  modele.py           # Tache et Gestionnaire
  test_modele.py      # les tests
  requirements.txt    # pytest
  README.md           # à quoi ça sert, comment le lancer
  .gitignore
```

Fais un commit à chaque étape, puis publie sur GitHub. Dans le README, écris trois lignes : ce que fait l'outil, comment l'installer, un exemple d'utilisation.

## Pour aller plus loin

Ajoute une date d'échéance, une priorité, la commande `supprimer`, ou un filtre `liste --en-cours`. Chaque ajout est l'occasion de pratiquer : un test d'abord, puis le code.

## Essaie toi-même

Construis le projet complet à partir de cette trame, en l'écrivant toi-même plutôt qu'en le recopiant. Quand il marche, montre-le : un dépôt GitHub propre est une excellente pièce pour un portfolio de développeur.""" ),
    ],
    projects=[
        dict(title="Calculatrice en ligne de commande",
             brief="""## Mission

Construis le parseur d'arguments d'un petit outil de calcul, et teste-le sans terminal en lui passant des listes d'arguments.

## Ce que tu dois faire

1. Crée un `argparse.ArgumentParser`, un argument positionnel `nombres` (`nargs="+"`, `type=int`) et une option `--op` (`choices=["somme", "produit"]`, `default="somme"`).
2. Écris `calculer(argv)` qui analyse la liste avec `parse_args(argv)` et renvoie la somme ou le produit.
3. Affiche `calculer(["2", "3", "4", "--op", "produit"])`, puis `calculer(["2", "3"])`.

## Ce que tu rends

Un notebook dont la sortie contient `24` puis `5`.""",
             checks=[{"type": "call", "name": "ArgumentParser", "label": "Tu crées un ArgumentParser"},
                     {"type": "call", "name": "add_argument", "label": "Tu définis des arguments"},
                     {"type": "call", "name": "parse_args", "label": "Tu analyses la liste avec parse_args"},
                     {"type": "output", "contains": "24\n5", "label": "Produit = 24 et somme = 5", "hint": "2×3×4 = 24. Sans option, l'opération par défaut est la somme."}],
             solution='''import argparse

parser = argparse.ArgumentParser(description="Calcul")
parser.add_argument("nombres", nargs="+", type=int)
parser.add_argument("--op", choices=["somme", "produit"], default="somme")

def calculer(argv):
    args = parser.parse_args(argv)
    if args.op == "somme":
        return sum(args.nombres)
    resultat = 1
    for n in args.nombres:
        resultat *= n
    return resultat

print(calculer(["2", "3", "4", "--op", "produit"]))
print(calculer(["2", "3"]))
'''),
        dict(title="Lire une réponse d'API",
             brief="""## Mission

Une API d'annuaire a répondu avec ce texte JSON (donné ici pour que le résultat soit identique chez tous) :

```python
reponse = '''{"total": 3, "resultats": [
  {"nom": "Amina", "ville": "Lomé"},
  {"nom": "Kofi", "ville": "Kara"},
  {"nom": "Abla", "ville": "Lomé"}]}'''
```

## Ce que tu dois faire

1. Transforme le texte en dictionnaire avec `json.loads`.
2. Garde les personnes qui habitent à Lomé et affiche leurs noms triés, un par ligne.
3. Affiche ensuite leur nombre.

## Ce que tu rends

Un notebook dont la sortie contient `Abla`, `Amina` puis `2`.""",
             checks=[{"type": "call", "name": "loads", "label": "Tu lis le JSON avec json.loads"},
                     {"type": "output", "contains": "Abla\nAmina\n2", "label": "Les deux noms triés puis leur nombre", "hint": "Parcours `donnees[\"resultats\"]` et filtre sur la ville."}],
             solution='''import json

reponse = """{"total": 3, "resultats": [
  {"nom": "Amina", "ville": "Lomé"},
  {"nom": "Kofi", "ville": "Kara"},
  {"nom": "Abla", "ville": "Lomé"}]}"""

donnees = json.loads(reponse)
noms = sorted(p["nom"] for p in donnees["resultats"] if p["ville"] == "Lomé")
for nom in noms:
    print(nom)
print(len(noms))
'''),
        dict(title="Client d'API robuste",
             brief="""## Mission

Un client d'API doit réagir correctement aux réponses du serveur. Voici trois réponses simulées :

```python
reponses = [
    {"status": 200, "corps": '{"temperature": 31}'},
    {"status": 404, "corps": ""},
    {"status": 500, "corps": ""},
]
```

## Ce que tu dois faire

1. Écris `recuperer(reponse)` : si `status` vaut 200, elle renvoie la valeur de `temperature` lue dans le corps JSON ; sinon elle renvoie le texte `Erreur 404`, `Erreur 500`… selon le code.
2. Affiche le résultat pour chaque réponse, une par ligne.

## Ce que tu rends

Un notebook dont la sortie contient `31`, `Erreur 404` puis `Erreur 500`.""",
             checks=[{"type": "call", "name": "recuperer", "label": "La fonction recuperer est appelée"},
                     {"type": "call", "name": "loads", "label": "Tu lis le corps avec json.loads"},
                     {"type": "output", "contains": "31\nErreur 404\nErreur 500", "label": "Les trois réponses sont traitées correctement", "hint": "N'essaie de lire le JSON que si le statut est 200."}],
             solution='''import json

def recuperer(reponse):
    if reponse["status"] == 200:
        return json.loads(reponse["corps"])["temperature"]
    return f"Erreur {reponse['status']}"

reponses = [
    {"status": 200, "corps": '{"temperature": 31}'},
    {"status": 404, "corps": ""},
    {"status": 500, "corps": ""},
]
for r in reponses:
    print(recuperer(r))
'''),
        dict(title="Lire un historique Git",
             brief="""## Mission

`git log --oneline` produit des lignes comme celles-ci. Analyse-les pour compter les types de modifications :

```python
journal = '''a1b2c3 feat: ajout de la connexion
d4e5f6 fix: corrige le calcul de TVA
a7b8c9 feat: page de profil
b1c2d3 docs: met à jour le README
e4f5a6 fix: erreur sur le panier vide
c7d8e9 feat: export CSV'''
```

## Ce que tu dois faire

1. Découpe le texte en lignes (`splitlines`).
2. Pour chaque ligne, récupère le type (le mot qui précède `:`, par exemple `feat`).
3. Compte-les dans un dictionnaire et affiche le dictionnaire.

## Ce que tu rends

Un notebook dont la sortie contient `'feat': 3`, `'fix': 2` et `'docs': 1`.""",
             checks=[{"type": "call", "name": "splitlines", "label": "Tu découpes le journal avec splitlines"},
                     {"type": "output", "contains": "'feat': 3", "label": "3 commits de type feat"},
                     {"type": "output", "contains": "'fix': 2", "label": "2 commits de type fix"},
                     {"type": "output", "contains": "'docs': 1", "label": "1 commit de type docs", "hint": "Le type est le premier mot après le code du commit, sans les deux-points."}],
             solution='''journal = """a1b2c3 feat: ajout de la connexion
d4e5f6 fix: corrige le calcul de TVA
a7b8c9 feat: page de profil
b1c2d3 docs: met à jour le README
e4f5a6 fix: erreur sur le panier vide
c7d8e9 feat: export CSV"""

compte = {}
for ligne in journal.splitlines():
    type_commit = ligne.split()[1].rstrip(":")
    compte[type_commit] = compte.get(type_commit, 0) + 1
print(compte)
'''),
        dict(title="Gestionnaire de tâches (fil rouge)",
             brief="""## Mission

Réalise le cœur du projet fil rouge, avec sauvegarde en JSON dans un texte (sans fichier, pour garder un résultat identique chez tous).

## Ce que tu dois faire

1. Une dataclass `Tache` (`id`, `titre`, `faite=False`) et une classe `Gestionnaire` avec `ajouter(titre)`, `terminer(id)` et `en_cours()`.
2. Ajoute « Écrire le rapport », « Appeler Kofi » et « Envoyer la facture », puis termine la tâche 2.
3. Affiche le nombre de tâches en cours.
4. Sauvegarde les tâches en texte JSON (`json.dumps` + `asdict`), recharge-les dans un **nouveau** gestionnaire (`json.loads`), puis affiche le nombre de tâches rechargées et la valeur de `faite` de la tâche 2.

## Ce que tu rends

Un notebook dont la sortie contient `2`, `3` puis `True`.""",
             checks=[{"type": "call", "name": "Gestionnaire", "label": "Tu crées un Gestionnaire"},
                     {"type": "call", "name": "terminer", "label": "Tu appelles terminer"},
                     {"type": "call", "name": ["dump", "dumps"], "label": "Tu sauvegardes en JSON"},
                     {"type": "call", "name": ["load", "loads"], "label": "Tu recharges depuis le JSON"},
                     {"type": "output", "contains": "2\n3\nTrue", "label": "2 en cours, 3 rechargées, la tâche 2 est terminée", "hint": "Après le rechargement, la tâche 2 doit toujours avoir `faite = True`."}],
             solution='''import json
from dataclasses import dataclass, asdict

@dataclass
class Tache:
    id: int
    titre: str
    faite: bool = False

class Gestionnaire:
    def __init__(self):
        self.taches = []

    def ajouter(self, titre):
        self.taches.append(Tache(len(self.taches) + 1, titre))

    def terminer(self, id):
        for t in self.taches:
            if t.id == id:
                t.faite = True

    def en_cours(self):
        return [t for t in self.taches if not t.faite]

g = Gestionnaire()
for titre in ["Écrire le rapport", "Appeler Kofi", "Envoyer la facture"]:
    g.ajouter(titre)
g.terminer(2)
print(len(g.en_cours()))

texte = json.dumps([asdict(t) for t in g.taches])
g2 = Gestionnaire()
g2.taches = [Tache(**d) for d in json.loads(texte)]
print(len(g2.taches))
print(g2.taches[1].faite)
'''),
    ],
    quiz=[
        ("Que renvoie `parser.parse_args([\"2\", \"3\"])` avec un argument `nombres` de type `int` et `nargs=\"+\"` ?", "On peut passer une liste à `parse_args` pour tester sans terminal ; `nombres` vaut alors `[2, 3]` après conversion.",
         [("Un objet dont `nombres` vaut [2, 3]", True), ("Une erreur : il faut un terminal", False), ("Le texte \"2 3\"", False), ("Un tuple (2, 3)", False)]),
        ("Pourquoi toujours préciser `timeout` dans `requests.get` ?", "Sans `timeout`, le programme peut attendre indéfiniment un serveur qui ne répond pas.",
         [("Pour ne pas attendre indéfiniment", True), ("Pour accélérer la réponse", False), ("Pour chiffrer la requête", False), ("C'est exigé par le protocole HTTP", False)]),
        ("Que signifie le code d'état HTTP 404 ?", "404 veut dire que la ressource demandée est introuvable ; 200 signifie que tout va bien et 500 une erreur du serveur.",
         [("Ressource introuvable", True), ("Succès", False), ("Erreur interne du serveur", False), ("Accès refusé par mot de passe", False)]),
        ("Dans quel ordre fait-on : `commit`, `add` et modification d'un fichier ?", "On modifie le fichier, on le prépare avec `git add`, puis on l'enregistre avec `git commit`.",
         [("Modifier, add, commit", True), ("Commit, add, modifier", False), ("Add, modifier, commit", False), ("Modifier, commit, add", False)]),
        ("Que contient un fichier `.gitignore` ?", "La liste des fichiers et dossiers que Git ne doit pas suivre : environnement virtuel, clés secrètes, fichiers temporaires.",
         [("Les fichiers que Git doit ignorer", True), ("La liste des contributeurs", False), ("Les mots de passe chiffrés du projet", False), ("L'historique des commits", False)]),
    ],
)
