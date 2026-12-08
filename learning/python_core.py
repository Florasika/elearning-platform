"""Python, tronc commun : cours 1 « premiers pas » et cours 2 « structurer son code ».

Ces deux cours sont gratuits et servent de base aux trois parcours (dev, data analyst, data engineer).
Chaque projet a des règles de correction automatique (`checks`, voir grading.py) et une solution de
référence (`solution`) qui ne sert qu'aux tests : elle prouve que les règles acceptent bien un bon travail.
"""

COURSE_1 = dict(
    number=1, track="core", art="hello",
    title="Python, premiers pas",
    summary="Installer Python, écrire tes premières lignes, puis maîtriser variables, conditions, boucles et fonctions.",
    lessons=[
        dict(title="Installer Python et lancer ton premier programme", minutes=25, level="debutant",
             objectives="Installer Python et VS Code\nLancer du code dans le terminal et dans un fichier\nAfficher du texte avec print",
             body="""Python est un langage de programmation simple à lire, utilisé aussi bien pour faire des sites que pour analyser des données ou automatiser des tâches. C'est pour ça qu'on commence par lui : tu apprends une seule chose et elle te sert dans les trois parcours.

**Quelques mots avant de commencer**

- **Programme** : une suite d'instructions que l'ordinateur exécute dans l'ordre.
- **Interpréteur** : le logiciel qui lit ton code Python et l'exécute. On l'appelle simplement `python`.
- **Script** : un fichier texte qui contient du code Python, avec l'extension `.py`.

## Installer Python

Va sur python.org, onglet Downloads, et prends la dernière version stable. Sous Windows, **coche la case « Add python.exe to PATH »** avant de cliquer sur Install : sans ça, le terminal ne trouvera pas Python. Sous macOS et Linux, Python est souvent déjà là.

Vérifie l'installation dans un terminal :

```bash
python --version
```

Tu dois voir un numéro de version, par exemple `Python 3.13.1`. Si le terminal répond que la commande est introuvable, essaie `python3 --version`.

## Choisir un éditeur

Tu peux écrire du Python dans le Bloc-notes, mais un éditeur de code te colore les mots et repère les fautes. **VS Code** (gratuit) fait très bien l'affaire. Installe-le, puis ajoute l'extension « Python » de Microsoft depuis le panneau des extensions.

## Ton premier programme

Dans VS Code, crée un fichier `bonjour.py` et écris :

```python
print("Bonjour, je commence Python !")
```

`print` est une **fonction** : elle affiche ce que tu lui donnes entre parenthèses. Le texte entre guillemets s'appelle une **chaîne de caractères**. Lance le fichier depuis le terminal, dans le dossier où il se trouve :

```bash
python bonjour.py
```

## Le mode interactif

Tape `python` seul dans le terminal : tu obtiens une invite `>>>` où chaque ligne est exécutée tout de suite. C'est parfait pour tester une idée en dix secondes. Pour en sortir, tape `exit()`.

```python
>>> 2 + 3
5
>>> print("test")
test
```

## Les commentaires

Un `#` rend le reste de la ligne invisible pour Python. Les commentaires servent à t'expliquer à toi-même (ou aux autres) pourquoi tu as fait quelque chose.

```python
# Cette ligne affiche un message de bienvenue
print("Bienvenue")  # on peut aussi commenter en fin de ligne
```

## Essaie toi-même

Crée un fichier `presentation.py` qui affiche trois lignes : ton prénom, ta ville et ce que tu veux faire avec Python.

```python
print("Je m'appelle Amina")
print("J'habite à Lomé")
print("Je veux analyser des données")
```

Lance-le avec `python presentation.py`. Ensuite, supprime une parenthèse volontairement et relis le message d'erreur : apprendre à lire les erreurs est une compétence à part entière.""" ),
        dict(title="Variables, types et opérations", minutes=30, level="debutant",
             objectives="Stocker une valeur dans une variable\nReconnaître int, float, str et bool\nFaire des calculs et formater un texte avec une f-string",
             body="""Un programme qui affiche toujours le même texte n'est pas très utile. Pour qu'il travaille avec des données, il faut pouvoir les garder en mémoire : c'est le rôle des variables.

**Quelques mots avant de commencer**

- **Variable** : un nom qui désigne une valeur gardée en mémoire.
- **Type** : la nature d'une valeur (nombre entier, texte, vrai ou faux…).
- **Affectation** : l'action de ranger une valeur dans une variable, avec le signe `=`.

## Créer une variable

```python
prenom = "Amina"
age = 24
taille = 1.68
est_etudiante = True
```

Ici, `=` ne veut pas dire « égal » comme en maths. Il veut dire « range la valeur de droite dans le nom de gauche ». On peut changer la valeur plus tard :

```python
age = age + 1
print(age)   # 25
```

Quelques règles de nommage : des lettres minuscules, des chiffres, des `_`, jamais d'espace, et un nom qui dit ce qu'il contient (`prix_ht` plutôt que `x`).

## Les quatre types de base

| Type | Nom Python | Exemple |
|---|---|---|
| Entier | `int` | `42` |
| Nombre à virgule | `float` | `3.14` |
| Texte | `str` | `"bonjour"` |
| Vrai ou faux | `bool` | `True`, `False` |

La fonction `type()` te dit à quoi tu as affaire : `type(3.14)` renvoie `<class 'float'>`.

## Les opérations

```python
print(7 + 2)    # 9
print(7 - 2)    # 5
print(7 * 2)    # 14
print(7 / 2)    # 3.5  (la division donne toujours un float)
print(7 // 2)   # 3    (division entière)
print(7 % 2)    # 1    (le reste)
print(7 ** 2)   # 49   (puissance)
```

Le reste de la division (`%`) sert plus qu'on ne croit : savoir si un nombre est pair (`n % 2 == 0`), faire tourner des valeurs en cercle, etc.

## Le texte

On colle deux textes avec `+`, et on répète avec `*` :

```python
print("Py" + "thon")   # Python
print("ha" * 3)        # hahaha
```

Pour insérer des variables dans une phrase, utilise une **f-string** : un `f` devant les guillemets, et des accolades autour des variables.

```python
prenom = "Amina"
age = 24
print(f"{prenom} a {age} ans")           # Amina a 24 ans
print(f"Dans 10 ans : {age + 10} ans")   # on peut calculer dans les accolades
```

## Convertir un type en un autre

`input()` demande une saisie à l'utilisateur, mais renvoie toujours du **texte**. Pour calculer, il faut convertir :

```python
reponse = input("Ton âge ? ")
age = int(reponse)
print(age + 1)
```

`int()`, `float()` et `str()` convertissent. Si le texte n'est pas un nombre (`int("abc")`), Python lève une erreur : on verra comment la gérer dans le cours 3.

## Essaie toi-même

Calcule le prix TTC d'un article à 120 € avec une TVA de 18 % et affiche une phrase complète.

```python
prix_ht = 120
tva = 0.18
prix_ttc = prix_ht * (1 + tva)
print(f"Prix TTC : {prix_ttc} €")
```

Change le prix et le taux, relance, et vérifie à la main que le résultat est juste.""" ),
        dict(title="Conditions et boucles", minutes=35, level="debutant",
             objectives="Prendre une décision avec if, elif et else\nRépéter une action avec for et while\nUtiliser range, break et continue",
             body="""Jusqu'ici, ton programme exécute toutes ses lignes, dans l'ordre, une seule fois. Les conditions et les boucles lui permettent de choisir et de répéter. C'est à partir de là qu'un programme commence à ressembler à de la vraie logique.

**Quelques mots avant de commencer**

- **Condition** : une expression qui vaut vrai ou faux (`age >= 18`).
- **Bloc** : un groupe de lignes qui vont ensemble. En Python, il est marqué par l'**indentation** (le retrait de 4 espaces au début de la ligne) et par un `:` à la fin de la ligne précédente.
- **Itération** : un passage dans une boucle.

## Comparer

Les comparaisons donnent un booléen : `==` (égal), `!=` (différent), `<`, `>`, `<=`, `>=`. On les combine avec `and`, `or` et `not`.

```python
age = 17
print(age >= 18)                 # False
print(age > 12 and age < 18)     # True
```

Attention à la faute classique : `=` range une valeur, `==` compare.

## if, elif, else

```python
note = 14

if note >= 16:
    print("Très bien")
elif note >= 12:
    print("Bien")
elif note >= 10:
    print("Passable")
else:
    print("À retravailler")
```

Python teste les conditions de haut en bas et s'arrête à la première qui est vraie. Les lignes indentées sous le `if` ne s'exécutent que si la condition est vraie. Si tu oublies l'indentation, Python répond `IndentationError`.

## La boucle for

`for` répète un bloc pour chaque élément d'une suite. `range(5)` produit les nombres de 0 à 4.

```python
for i in range(5):
    print(i)          # 0, 1, 2, 3, 4

for mot in ["pomme", "poire", "kiwi"]:
    print(mot)
```

`range(1, 6)` va de 1 à 5, et `range(0, 10, 2)` avance de deux en deux. La borne de fin est toujours exclue.

## La boucle while

`while` répète tant qu'une condition reste vraie. C'est utile quand on ne sait pas à l'avance combien de tours il faudra.

```python
total = 0
n = 1
while total < 20:
    total = total + n
    n = n + 1
print(total, n)
```

Piège : si la condition ne devient jamais fausse, la boucle tourne sans fin. Dans ce cas, arrête le programme avec **Ctrl + C**.

## Sortir d'une boucle ou sauter un tour

```python
for n in range(1, 10):
    if n % 2 == 0:
        continue      # passe au tour suivant sans finir celui-ci
    if n > 7:
        break         # sort complètement de la boucle
    print(n)          # 1, 3, 5, 7
```

## Essaie toi-même

Affiche les nombres de 1 à 15, mais « Fizz » à la place des multiples de 3, « Buzz » pour les multiples de 5, et « FizzBuzz » pour les multiples des deux.

```python
for n in range(1, 16):
    if n % 15 == 0:
        print("FizzBuzz")
    elif n % 3 == 0:
        print("Fizz")
    elif n % 5 == 0:
        print("Buzz")
    else:
        print(n)
```

Pourquoi teste-t-on `n % 15` en premier ? Change l'ordre et regarde ce qui se passe.""" ),
        dict(title="Fonctions", minutes=30, level="debutant",
             objectives="Définir une fonction avec def\nUtiliser des paramètres, des valeurs par défaut et return\nComprendre la portée d'une variable",
             body="""Dès que tu recopies deux fois le même morceau de code, c'est le signe qu'il faut en faire une fonction. Une fonction, c'est un petit programme avec un nom, que tu peux appeler autant de fois que tu veux.

**Quelques mots avant de commencer**

- **Fonction** : un bloc de code nommé, réutilisable.
- **Paramètre** : une valeur que la fonction attend (la variable entre parenthèses dans `def`).
- **Argument** : la valeur réelle que tu donnes à l'appel.
- **Valeur de retour** : ce que la fonction renvoie avec `return`.

## Définir et appeler une fonction

```python
def dire_bonjour(prenom):
    print(f"Bonjour {prenom} !")

dire_bonjour("Amina")
dire_bonjour("Kofi")
```

`def` annonce la fonction, suivi de son nom, de ses paramètres et d'un `:`. Le corps est indenté. Rien ne s'exécute à la définition : le code ne tourne qu'à l'appel.

## return : renvoyer un résultat

`print` affiche, mais n'est pas utilisable ensuite. `return` renvoie une valeur à celui qui a appelé la fonction.

```python
def prix_ttc(prix_ht, taux=0.18):
    return prix_ht * (1 + taux)

total = prix_ttc(100)
print(total)              # 118.0
print(prix_ttc(100, 0.2)) # 120.0
```

Ici `taux=0.18` est une **valeur par défaut** : si tu n'indiques rien, elle s'applique. Dès qu'un `return` est atteint, la fonction s'arrête.

## Plusieurs paramètres, plusieurs retours

On peut passer les arguments par nom, dans n'importe quel ordre, ce qui rend l'appel plus lisible :

```python
def rectangle(largeur, hauteur):
    return largeur * hauteur, 2 * (largeur + hauteur)

surface, perimetre = rectangle(hauteur=3, largeur=5)
print(surface, perimetre)   # 15 16
```

Renvoyer deux valeurs sépare en réalité un **tuple** : on y revient au cours suivant.

## La portée des variables

Une variable créée dans une fonction n'existe que dans cette fonction.

```python
def calcul():
    resultat = 10
    return resultat

calcul()
print(resultat)   # NameError : resultat n'existe pas ici
```

C'est une bonne chose : chaque fonction travaille dans son coin, sans écraser les variables des autres. La règle d'or : une fonction reçoit ce qu'elle utilise par ses paramètres et renvoie son résultat par `return`.

## Documenter une fonction

Juste sous le `def`, une chaîne entre triples guillemets explique ce que fait la fonction. On l'appelle une **docstring**.

```python
def est_pair(n):
    \"\"\"Renvoie True si n est pair.\"\"\"
    return n % 2 == 0
```

## Essaie toi-même

Écris une fonction `convertir(celsius)` qui renvoie la température en Fahrenheit (`celsius * 9 / 5 + 32`), puis affiche la conversion de 0, 37 et 100 degrés.

```python
def convertir(celsius):
    return celsius * 9 / 5 + 32

for t in [0, 37, 100]:
    print(f"{t} °C = {convertir(t)} °F")
```

Ajoute une fonction `kelvin(celsius)` et appelle-la à son tour : tu viens de découper un problème en petites pièces.""" ),
    ],
    projects=[
        dict(title="Convertisseur de températures",
             brief="""## Mission

Une station météo veut afficher ses relevés en Fahrenheit. Écris une fonction `convertir(celsius)` qui renvoie la température en °F (formule : `celsius * 9 / 5 + 32`).

## Ce que tu dois faire

1. Définis la fonction `convertir`.
2. Appelle-la pour les relevés `[0, 37, 100]` avec une boucle.
3. Affiche chaque résultat sur sa ligne.

## Ce que tu rends

Un notebook dont la sortie contient `32.0`, `98.6` et `212.0`.""",
             checks=[{"type": "call", "name": "convertir", "label": "La fonction convertir est appelée", "hint": "Définis `def convertir(celsius)` puis appelle-la dans une boucle."},
                     {"type": "output", "contains": "98.6", "label": "37 °C donne 98.6 °F", "hint": "37 * 9 / 5 + 32 doit faire 98.6."},
                     {"type": "output", "contains": "212.0", "label": "100 °C donne 212.0 °F"}],
             solution='''def convertir(celsius):
    return celsius * 9 / 5 + 32

for t in [0, 37, 100]:
    print(convertir(t))
'''),
        dict(title="Facture avec TVA",
             brief="""## Mission

Une boutique vend trois articles à 120, 45 et 35 euros hors taxe. Calcule le total TTC avec une TVA de 18 %.

## Ce que tu dois faire

1. Range les trois prix dans une liste.
2. Additionne-les avec une boucle `for` (sans utiliser `sum`).
3. Applique la TVA et affiche le résultat avec une f-string, par exemple `Total TTC : 236.0`.

## Ce que tu rends

Un notebook dont la sortie contient `Total TTC : 236.0`.""",
             checks=[{"type": "call", "name": "print", "label": "Le résultat est affiché"},
                     {"type": "output", "contains": "TotalTTC:236.0", "label": "Le total TTC vaut 236.0", "hint": "200 * 1.18 = 236.0. Vérifie ta boucle et le format de ton texte."}],
             solution='''prix = [120, 45, 35]
total = 0
for p in prix:
    total = total + p
ttc = total * 1.18
print(f"Total TTC : {ttc}")
'''),
        dict(title="FizzBuzz",
             brief="""## Mission

Le classique des entretiens. Affiche les nombres de 1 à 15, avec trois exceptions :

- les multiples de 3 sont remplacés par `Fizz` ;
- les multiples de 5 par `Buzz` ;
- les multiples de 3 et de 5 par `FizzBuzz`.

## Ce que tu rends

Un notebook dont la sortie contient `FizzBuzz` et se termine par les lignes `14` puis `FizzBuzz`.""",
             checks=[{"type": "call", "name": "range", "label": "Tu utilises range", "hint": "`for n in range(1, 16):` parcourt de 1 à 15."},
                     {"type": "output", "contains": "FizzBuzz", "label": "FizzBuzz apparaît"},
                     {"type": "output", "contains": "Fizz\n4\nBuzz", "label": "La suite 3, 4, 5 est correcte", "hint": "Le 3 donne Fizz, le 4 reste 4 et le 5 donne Buzz."},
                     {"type": "output", "contains": "14\nFizzBuzz", "label": "La suite se termine par 14 puis FizzBuzz"}],
             solution='''for n in range(1, 16):
    if n % 15 == 0:
        print("FizzBuzz")
    elif n % 3 == 0:
        print("Fizz")
    elif n % 5 == 0:
        print("Buzz")
    else:
        print(n)
'''),
        dict(title="Devine le nombre",
             brief="""## Mission

Un jeu où l'ordinateur répond « Trop petit », « Trop grand » ou « Gagné ». Pour que le résultat soit reproductible, le nombre secret est fixé à 37 et les essais du joueur sont donnés.

## Ce que tu dois faire

1. Écris une fonction `indice(secret, essai)` qui renvoie `"Trop petit"`, `"Trop grand"` ou `"Gagné"`.
2. Appelle-la pour les essais `[50, 25, 37]` et affiche chaque réponse.

## Ce que tu rends

Un notebook dont la sortie contient les trois réponses dans l'ordre : Trop grand, Trop petit, Gagné.""",
             checks=[{"type": "call", "name": "indice", "label": "La fonction indice est appelée"},
                     {"type": "output", "contains": "Trop grand\nTrop petit\nGagné", "label": "Les trois réponses sont dans le bon ordre", "hint": "50 est trop grand, 25 est trop petit, 37 est gagné."}],
             solution='''def indice(secret, essai):
    if essai < secret:
        return "Trop petit"
    if essai > secret:
        return "Trop grand"
    return "Gagné"

for essai in [50, 25, 37]:
    print(indice(37, essai))
'''),
        dict(title="Mini calculatrice",
             brief="""## Mission

Construis une calculatrice à quatre opérations. Écris une fonction `calculer(a, operation, b)` où `operation` vaut `"+"`, `"-"`, `"*"` ou `"/"`. Elle renvoie le résultat, ou le texte `"Division par zéro"` si on divise par 0.

## Ce que tu dois faire

Appelle ta fonction pour ces quatre calculs et affiche chaque résultat :

```text
12 * 4      8 / 0      7 - 10      9 + 1
```

## Ce que tu rends

Un notebook dont la sortie contient `48`, `Division par zéro`, `-3` et `10`.""",
             checks=[{"type": "call", "name": "calculer", "label": "La fonction calculer est appelée"},
                     {"type": "output", "contains": "48\nDivision par zéro\n-3\n10", "label": "Les quatre résultats sont corrects et dans l'ordre", "hint": "Vérifie le cas de la division par zéro et l'ordre des appels."}],
             solution='''def calculer(a, operation, b):
    if operation == "+":
        return a + b
    if operation == "-":
        return a - b
    if operation == "*":
        return a * b
    if operation == "/":
        if b == 0:
            return "Division par zéro"
        return a / b

for a, op, b in [(12, "*", 4), (8, "/", 0), (7, "-", 10), (9, "+", 1)]:
    print(calculer(a, op, b))
'''),
    ],
    quiz=[
        ("Que renvoie `type(3.14)` ?", "3.14 est un nombre à virgule : son type est `float`.",
         [("<class 'float'>", True), ("<class 'int'>", False), ("<class 'str'>", False), ("<class 'decimal'>", False)]),
        ("Quel est le résultat de `7 // 2` ?", "`//` est la division entière : elle garde seulement la partie entière du quotient, ici 3.",
         [("3", True), ("3.5", False), ("4", False), ("1", False)]),
        ("Que se passe-t-il si on oublie l'indentation sous un `if` ?", "Python se sert de l'indentation pour délimiter les blocs : sans elle, il lève une `IndentationError`.",
         [("Python lève une IndentationError", True), ("Le code s'exécute normalement", False), ("Le if est ignoré sans message", False), ("Python ajoute l'indentation tout seul", False)]),
        ("Que produit `list(range(2, 8, 2))` ?", "`range(2, 8, 2)` va de 2 à 8 (exclu) de deux en deux : 2, 4, 6.",
         [("[2, 4, 6]", True), ("[2, 4, 6, 8]", False), ("[2, 3, 4, 5, 6, 7]", False), ("[4, 6, 8]", False)]),
        ("Quelle est la différence entre `print` et `return` dans une fonction ?", "`print` affiche à l'écran mais ne donne rien à réutiliser, alors que `return` renvoie une valeur à celui qui appelle la fonction.",
         [("return renvoie une valeur utilisable, print seulement affiche", True), ("Aucune, ils font la même chose", False), ("print arrête la fonction, return non", False), ("return affiche à l'écran, print renvoie une valeur", False)]),
    ],
)

COURSE_2 = dict(
    number=2, track="core", art="lists",
    title="Python, structurer son code",
    summary="Listes, dictionnaires, compréhensions, modules : les structures qu'on retrouve dans tous les programmes.",
    lessons=[
        dict(title="Listes et tuples", minutes=30, level="debutant",
             objectives="Créer, lire et modifier une liste\nParcourir une liste et la découper avec les tranches\nDistinguer liste et tuple",
             body="""Une variable ne contient qu'une valeur. Dès qu'on a plusieurs éléments du même genre (des prix, des prénoms, des relevés), on les range dans une liste.

**Quelques mots avant de commencer**

- **Liste** : une suite ordonnée de valeurs que l'on peut modifier, écrite entre crochets.
- **Indice** : la position d'un élément. Elle commence à **0**.
- **Tuple** : comme une liste, mais figé : on ne peut plus le modifier une fois créé.

## Créer et lire une liste

```python
fruits = ["pomme", "poire", "kiwi"]
print(fruits[0])     # pomme
print(fruits[-1])    # kiwi (le dernier)
print(len(fruits))   # 3
```

Un indice négatif compte depuis la fin. Demander un indice qui n'existe pas (`fruits[10]`) lève une `IndexError`.

## Modifier une liste

```python
fruits.append("mangue")        # ajoute à la fin
fruits.insert(1, "banane")     # insère à la position 1
fruits.remove("poire")         # retire par valeur
dernier = fruits.pop()         # retire et renvoie le dernier
fruits[0] = "ananas"           # remplace un élément
print(fruits)
```

## Parcourir et tester

```python
notes = [12, 15, 9, 18]
for note in notes:
    print(note)

print(15 in notes)    # True
print(max(notes), min(notes), sum(notes))   # 18 9 54
print(sorted(notes))  # [9, 12, 15, 18], la liste d'origine ne change pas
```

## Les tranches

Une tranche `liste[debut:fin]` extrait une partie de la liste. La fin est exclue.

```python
chiffres = [10, 20, 30, 40, 50]
print(chiffres[1:4])   # [20, 30, 40]
print(chiffres[:2])    # [10, 20]
print(chiffres[-2:])   # [40, 50]
print(chiffres[::-1])  # [50, 40, 30, 20, 10], à l'envers
```

## Copier une liste : un piège

```python
a = [1, 2, 3]
b = a            # b est la MÊME liste, pas une copie
b.append(4)
print(a)         # [1, 2, 3, 4]

c = a.copy()     # là, c'est une vraie copie
```

## Les tuples

```python
point = (3, 5)
x, y = point        # on "déballe" le tuple
print(x, y)         # 3 5
```

On s'en sert pour des données qui vont ensemble et ne doivent pas changer (des coordonnées, une date). Une fonction qui renvoie plusieurs valeurs renvoie un tuple.

## Essaie toi-même

Calcule la moyenne de ces relevés en ignorant le plus haut et le plus bas.

```python
releves = [14, 9, 18, 12, 15]
tries = sorted(releves)
garde = tries[1:-1]
print(sum(garde) / len(garde))
```

Que se passe-t-il avec une liste de deux éléments seulement ? Ajoute une condition pour gérer ce cas.""" ),
        dict(title="Dictionnaires et ensembles", minutes=30, level="debutant",
             objectives="Stocker des données sous forme clé-valeur\nLire, ajouter et parcourir un dictionnaire\nUtiliser un ensemble pour éliminer les doublons",
             body="""Une liste retrouve ses éléments par leur position. Mais pour une fiche élève, « l'élément numéro 2 » ne dit rien. On préfère dire « le nom », « l'âge », « la ville ». C'est ce que fait un dictionnaire.

**Quelques mots avant de commencer**

- **Dictionnaire** (`dict`) : un ensemble de paires **clé : valeur**, écrit entre accolades.
- **Clé** : le nom sous lequel on range la valeur. Elle est unique.
- **Ensemble** (`set`) : une collection sans ordre et sans doublon.

## Créer et lire un dictionnaire

```python
eleve = {"nom": "Amina", "age": 24, "ville": "Lomé"}
print(eleve["nom"])            # Amina
print(eleve.get("email"))      # None, car la clé n'existe pas
print(eleve.get("email", "inconnu"))   # inconnu
```

Avec les crochets, une clé absente lève une `KeyError`. Avec `.get()`, tu choisis la valeur de remplacement.

## Ajouter, modifier, supprimer

```python
eleve["email"] = "amina@exemple.com"   # ajoute
eleve["age"] = 25                      # modifie
del eleve["ville"]                     # supprime
print("nom" in eleve)                  # True : on teste les clés
```

## Parcourir

```python
prix = {"pain": 1.5, "lait": 2.0, "riz": 4.5}

for produit in prix:
    print(produit)
for produit, p in prix.items():
    print(f"{produit} coûte {p} €")
print(list(prix.values()))
```

`.items()` donne les paires clé-valeur, `.keys()` les clés et `.values()` les valeurs.

## Un cas typique : compter

Compter combien de fois chaque mot apparaît est la base de beaucoup d'analyses.

```python
mots = ["chat", "chien", "chat", "oiseau", "chat", "chien"]
compte = {}
for mot in mots:
    compte[mot] = compte.get(mot, 0) + 1
print(compte)   # {'chat': 3, 'chien': 2, 'oiseau': 1}
```

## Dictionnaires imbriqués

Une valeur peut être elle-même une liste ou un dictionnaire. On retrouve cette forme partout : c'est exactement celle du JSON que renvoient les API web.

```python
classe = {
    "amina": {"notes": [14, 16], "ville": "Lomé"},
    "kofi": {"notes": [11, 9], "ville": "Kara"},
}
print(classe["amina"]["notes"][1])   # 16
```

## Les ensembles

```python
villes = {"Lomé", "Kara", "Lomé", "Sokodé"}
print(villes)             # les doublons ont disparu
print(len(villes))        # 3
a = {1, 2, 3}
b = {3, 4}
print(a & b, a | b)       # intersection {3}, union {1, 2, 3, 4}
```

Pour dédoublonner une liste : `list(set(ma_liste))`. Attention, l'ordre n'est pas garanti.

## Essaie toi-même

Trouve le produit le plus cher d'un catalogue.

```python
prix = {"pain": 1.5, "lait": 2.0, "riz": 4.5, "huile": 3.2}
meilleur = None
for produit, p in prix.items():
    if meilleur is None or p > prix[meilleur]:
        meilleur = produit
print(meilleur)
```

Reprends ensuite l'exercice avec `max(prix, key=prix.get)` : tu retrouves le même résultat en une ligne.""" ),
        dict(title="Compréhensions et outils du quotidien", minutes=30, level="debutant",
             objectives="Écrire une liste en compréhension\nUtiliser enumerate, zip et sorted\nTrier avec une clé",
             body="""Python a des raccourcis qui rendent le code plus court et, une fois qu'on les connaît, plus clair. Ce sont ceux que tu verras dans presque tous les programmes écrits par d'autres.

**Quelques mots avant de commencer**

- **Compréhension** : une écriture compacte pour construire une liste à partir d'une autre.
- **Itérable** : tout ce qu'on peut parcourir avec `for` (liste, texte, dictionnaire, `range`…).

## La liste en compréhension

La boucle classique :

```python
carres = []
for n in range(6):
    carres.append(n * n)
print(carres)   # [0, 1, 4, 9, 16, 25]
```

La même chose en une ligne :

```python
carres = [n * n for n in range(6)]
```

On lit : « n au carré, pour chaque n dans range(6) ». On peut ajouter un filtre à la fin :

```python
pairs = [n for n in range(10) if n % 2 == 0]
print(pairs)    # [0, 2, 4, 6, 8]

noms = ["amina", "kofi", "abla"]
majuscules = [nom.upper() for nom in noms if nom.startswith("a")]
print(majuscules)   # ['AMINA', 'ABLA']
```

Le même principe marche pour les dictionnaires : `{nom: len(nom) for nom in noms}`.

## enumerate : l'indice et la valeur

```python
for i, nom in enumerate(noms):
    print(i, nom)

for i, nom in enumerate(noms, start=1):   # on commence à 1
    print(f"{i}. {nom}")
```

## zip : parcourir deux listes ensemble

```python
produits = ["pain", "lait", "riz"]
prix = [1.5, 2.0, 4.5]
for produit, p in zip(produits, prix):
    print(produit, p)

catalogue = dict(zip(produits, prix))
print(catalogue)   # {'pain': 1.5, 'lait': 2.0, 'riz': 4.5}
```

## sorted et la clé de tri

```python
eleves = [("amina", 16), ("kofi", 11), ("abla", 14)]
par_note = sorted(eleves, key=lambda e: e[1], reverse=True)
print(par_note)     # du meilleur au moins bon
```

`key` reçoit une fonction qui dit « trie selon ceci ». Le mot `lambda` crée une mini-fonction sans nom, sur une seule ligne.

## Les fonctions qui résument

`sum`, `min`, `max`, `len`, `any` (au moins un vrai) et `all` (tous vrais) travaillent sur n'importe quel itérable.

```python
notes = [14, 16, 9]
print(all(n >= 10 for n in notes))   # False
print(any(n >= 16 for n in notes))   # True
```

## Essaie toi-même

À partir d'une liste de phrases, construis la liste des longueurs de chaque phrase, uniquement pour celles de plus de 10 caractères.

```python
phrases = ["bonjour", "Python est agréable", "salut tout le monde", "ok"]
longueurs = [len(p) for p in phrases if len(p) > 10]
print(longueurs)
```

Si tu hésites entre boucle et compréhension : dès que la compréhension ne tient plus lisiblement sur une ligne, garde la boucle.""" ),
        dict(title="Modules et environnements virtuels", minutes=30, level="debutant",
             objectives="Importer un module de la bibliothèque standard\nÉcrire et importer ton propre module\nCréer un environnement virtuel et installer un paquet avec pip",
             body="""Aucun programmeur n'écrit tout lui-même. Python vient avec une grande bibliothèque d'outils prêts à l'emploi, et des milliers d'autres s'installent en une commande. Les deux se prennent de la même façon : on les importe.

**Quelques mots avant de commencer**

- **Module** : un fichier Python qu'on peut réutiliser dans un autre.
- **Bibliothèque standard** : les modules livrés avec Python.
- **Paquet** : un module (ou un ensemble) à installer, distribué sur PyPI.
- **pip** : l'outil qui installe les paquets.
- **Environnement virtuel** : un dossier qui contient des paquets propres à un seul projet.

## Importer un module

```python
import math
print(math.sqrt(16))    # 4.0
print(math.pi)          # 3.141592653589793

from random import randint
print(randint(1, 6))    # un nombre au hasard entre 1 et 6

import datetime as dt   # on peut donner un surnom
print(dt.date.today())
```

Quelques modules à connaître : `math`, `random`, `datetime`, `json`, `csv`, `pathlib`, `collections`. Tape `help(math)` dans le mode interactif pour voir tout ce qu'ils contiennent.

## Écrire ton propre module

Crée `outils.py` :

```python
def moyenne(valeurs):
    return sum(valeurs) / len(valeurs)
```

Dans un autre fichier du même dossier :

```python
from outils import moyenne
print(moyenne([10, 12, 14]))   # 12.0
```

Ton code est maintenant réparti sur plusieurs fichiers, chacun avec un rôle. C'est la première étape pour qu'un gros programme reste lisible.

## Exécuter ou importer : `__main__`

Quand on importe un fichier, tout son code s'exécute. Pour réserver du code au cas « je lance ce fichier directement », on utilise :

```python
def principal():
    print("Programme lancé")

if __name__ == "__main__":
    principal()
```

## Installer un paquet avec pip

```bash
pip install requests
```

Le problème : si tu installes tout au même endroit, deux projets qui veulent deux versions différentes d'un paquet se marcheront dessus. D'où l'environnement virtuel.

## Créer un environnement virtuel

Dans le dossier de ton projet :

```bash
python -m venv .venv
```

Puis active-le :

```bash
# Windows (PowerShell)
.venv\\Scripts\\Activate.ps1
# macOS / Linux
source .venv/bin/activate
```

Le terminal affiche `(.venv)` au début de la ligne : tout ce que tu installes avec `pip` reste dans ce projet. Pour garder la liste des paquets et la rejouer ailleurs :

```bash
pip freeze > requirements.txt
pip install -r requirements.txt
```

## Essaie toi-même

Crée un dossier `mon-projet`, un environnement virtuel dedans, installe `requests` et vérifie :

```bash
python -c "import requests; print(requests.__version__)"
```

Désactive ensuite l'environnement avec `deactivate` et relance la même commande : cette fois, Python ne trouve plus le paquet. C'est la preuve que l'environnement fait son travail.""" ),
    ],
    projects=[
        dict(title="Statistiques d'une classe",
             brief="""## Mission

Un enseignant a saisi les notes d'une classe : `[14, 9, 16, 11, 18, 7, 12]`. Calcule quelques statistiques à partir de cette liste.

## Ce que tu dois faire

Affiche, chacun sur sa ligne et dans cet ordre : la moyenne arrondie à 2 décimales, la note maximale, la note minimale, et le nombre d'élèves à 10 ou plus.

## Ce que tu rends

Un notebook dont la sortie contient, dans l'ordre, `12.43`, `18`, `7` puis `5`.""",
             checks=[{"type": "call", "name": ["sum", "mean"], "label": "Tu calcules une somme ou une moyenne"},
                     {"type": "output", "contains": "12.43\n18\n7\n5", "label": "Les quatre résultats sont corrects et dans l'ordre", "hint": "Moyenne : 87 / 7 = 12.43 (arrondie). 5 notes sont au moins égales à 10."}],
             solution='''notes = [14, 9, 16, 11, 18, 7, 12]
print(round(sum(notes) / len(notes), 2))
print(max(notes))
print(min(notes))
print(len([n for n in notes if n >= 10]))
'''),
        dict(title="Compteur de mots",
             brief="""## Mission

Compte les mots d'un texte avec un dictionnaire. Texte à analyser :

```python
texte = "le chat dort le chien joue le chat mange"
```

## Ce que tu dois faire

1. Découpe le texte en mots avec `split()`.
2. Compte les occurrences de chaque mot dans un dictionnaire.
3. Affiche le dictionnaire, puis le mot le plus fréquent.

## Ce que tu rends

Un notebook dont la sortie contient `'le': 3`, `'chat': 2` et, sur sa propre ligne, `le`.""",
             checks=[{"type": "call", "name": "split", "label": "Tu découpes le texte avec split"},
                     {"type": "output", "contains": "'le': 3", "label": "Le mot « le » est compté 3 fois"},
                     {"type": "output", "contains": "'chat': 2", "label": "Le mot « chat » est compté 2 fois"},
                     {"type": "output", "contains": "}\nle", "label": "Le mot le plus fréquent est affiché", "hint": "Après le dictionnaire, affiche le mot le plus fréquent sur une nouvelle ligne."}],
             solution='''texte = "le chat dort le chien joue le chat mange"
compte = {}
for mot in texte.split():
    compte[mot] = compte.get(mot, 0) + 1
print(compte)
print(max(compte, key=compte.get))
'''),
        dict(title="Carnet de contacts",
             brief="""## Mission

Construis un petit carnet de contacts avec un dictionnaire de dictionnaires.

## Ce que tu dois faire

1. Crée un dictionnaire `contacts` avec trois personnes : Amina (`ville` Lomé, `age` 24), Kofi (Kara, 31) et Abla (Lomé, 28).
2. Écris une fonction `par_ville(contacts, ville)` qui renvoie la liste triée des noms de la ville demandée.
3. Affiche `par_ville(contacts, "Lomé")`.

## Ce que tu rends

Un notebook dont la sortie contient `['Abla', 'Amina']`.""",
             checks=[{"type": "call", "name": "par_ville", "label": "La fonction par_ville est appelée"},
                     {"type": "output", "contains": "['Abla','Amina']", "label": "Les contacts de Lomé sont triés", "hint": "Trie les noms avec `sorted`. Les prénoms commencent par une majuscule."}],
             solution='''contacts = {
    "Amina": {"ville": "Lomé", "age": 24},
    "Kofi": {"ville": "Kara", "age": 31},
    "Abla": {"ville": "Lomé", "age": 28},
}

def par_ville(contacts, ville):
    return sorted(nom for nom, fiche in contacts.items() if fiche["ville"] == ville)

print(par_ville(contacts, "Lomé"))
'''),
        dict(title="Panier d'achats",
             brief="""## Mission

Calcule le montant d'un panier à partir de deux listes parallèles :

```python
produits = ["pain", "lait", "riz", "huile"]
prix = [1.5, 2.0, 4.5, 3.0]
quantites = [4, 2, 1, 2]
```

## Ce que tu dois faire

1. Utilise `zip` pour parcourir les trois listes ensemble.
2. Calcule le sous-total de chaque produit et affiche une ligne par produit, par exemple `pain : 6.0`.
3. Affiche enfin `Total : 20.5`.

## Ce que tu rends

Un notebook dont la sortie contient `pain : 6.0` et `Total : 20.5`.""",
             checks=[{"type": "call", "name": "zip", "label": "Tu utilises zip"},
                     {"type": "output", "contains": "pain:6.0", "label": "Le sous-total du pain est 6.0"},
                     {"type": "output", "contains": "Total:20.5", "label": "Le total est 20.5", "hint": "6.0 + 4.0 + 4.5 + 6.0 = 20.5"}],
             solution='''produits = ["pain", "lait", "riz", "huile"]
prix = [1.5, 2.0, 4.5, 3.0]
quantites = [4, 2, 1, 2]
total = 0
for produit, p, q in zip(produits, prix, quantites):
    sous_total = p * q
    total += sous_total
    print(f"{produit} : {sous_total}")
print(f"Total : {total}")
'''),
        dict(title="Mon premier module",
             brief="""## Mission

Découpe un petit programme en fonctions réutilisables, comme si elles étaient dans un module `outils.py`.

## Ce que tu dois faire

1. Écris `moyenne(valeurs)` qui renvoie la moyenne d'une liste.
2. Écris `mediane(valeurs)` qui renvoie la valeur du milieu de la liste triée (pour un nombre pair d'éléments, la moyenne des deux du milieu).
3. Importe le module `statistics` et vérifie ta médiane avec `statistics.median`.
4. Affiche `moyenne([4, 8, 6, 5])`, `mediane([4, 8, 6, 5])` et le résultat de la vérification (`True` si les deux médianes sont égales).

## Ce que tu rends

Un notebook dont la sortie contient `5.75`, `5.5` et `True`.""",
             checks=[{"type": "call", "name": "median", "label": "Tu vérifies avec statistics.median", "hint": "`import statistics` puis `statistics.median(valeurs)`."},
                     {"type": "call", "name": ["moyenne", "mediane"], "label": "Tes fonctions sont appelées"},
                     {"type": "output", "contains": "5.75\n5.5\nTrue", "label": "Moyenne, médiane et vérification sont corrects", "hint": "Moyenne : 23 / 4 = 5.75. Médiane de [4, 5, 6, 8] : (5 + 6) / 2 = 5.5."}],
             solution='''import statistics

def moyenne(valeurs):
    return sum(valeurs) / len(valeurs)

def mediane(valeurs):
    tri = sorted(valeurs)
    milieu = len(tri) // 2
    if len(tri) % 2 == 0:
        return (tri[milieu - 1] + tri[milieu]) / 2
    return tri[milieu]

data = [4, 8, 6, 5]
print(moyenne(data))
print(mediane(data))
print(mediane(data) == statistics.median(data))
'''),
    ],
    quiz=[
        ("Que vaut `[10, 20, 30, 40][1:3]` ?", "La tranche va de l'indice 1 inclus à l'indice 3 exclu : les éléments aux positions 1 et 2.",
         [("[20, 30]", True), ("[10, 20, 30]", False), ("[20, 30, 40]", False), ("[10, 20]", False)]),
        ("Comment lire la clé `\"email\"` d'un dictionnaire sans erreur si elle est absente ?", "`.get(\"email\")` renvoie `None` (ou la valeur par défaut donnée) au lieu de lever une `KeyError`.",
         [("eleve.get(\"email\")", True), ("eleve[\"email\"]", False), ("eleve.email", False), ("eleve.find(\"email\")", False)]),
        ("Que produit `[n * 2 for n in range(4)]` ?", "`range(4)` donne 0, 1, 2, 3 ; chaque valeur est doublée : 0, 2, 4, 6.",
         [("[0, 2, 4, 6]", True), ("[2, 4, 6, 8]", False), ("[0, 1, 2, 3]", False), ("[0, 2, 4]", False)]),
        ("Que fait `list(set([3, 1, 3, 2, 1]))` ?", "Un ensemble ne garde qu'une copie de chaque valeur. L'ordre n'est pas garanti, mais il ne reste que 1, 2 et 3.",
         [("Il supprime les doublons", True), ("Il trie la liste", False), ("Il compte les valeurs", False), ("Il renvoie une erreur", False)]),
        ("À quoi sert un environnement virtuel ?", "Il isole les paquets d'un projet : deux projets peuvent utiliser deux versions différentes d'un même paquet sans se gêner.",
         [("À isoler les paquets de chaque projet", True), ("À accélérer l'exécution du code", False), ("À chiffrer le code source", False), ("À installer Python plus vite", False)]),
    ],
)
