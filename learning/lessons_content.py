"""Contenu rédigé des leçons (modèle : Linux, cours 1).

Chaque leçon : durée de lecture, niveau, objectifs (un par ligne) et corps en Markdown.
Les titres `##` deviennent les sections numérotées de la page ; la section
« Essaie toi-même » reçoit des boutons « Copier » sur ses blocs de code.
"""

LINUX_1 = {
    1: dict(
        minutes=25, level="debutant",
        objectives="Savoir ce qu'est un terminal et un shell\nInstaller Ubuntu sous Windows avec WSL\nLancer ta première commande",
        body="""Le terminal est une fenêtre où tu parles à ton ordinateur avec du texte plutôt qu'avec la souris. Ça paraît austère au début. En vrai, c'est là que travaillent presque tous les gens qui s'occupent de serveurs, de données ou d'infrastructure, et c'est ce qui rend les autres cours de ce sujet (Docker, Airflow, Terraform) possibles.

**Quelques mots avant de commencer**

- **Linux** : le système d'exploitation, comme Windows ou macOS. La grande majorité des serveurs du monde tournent dessus.
- **Terminal** : la fenêtre dans laquelle tu tapes.
- **Shell** : le programme qui lit ce que tu tapes et l'exécute. Le plus courant s'appelle **bash**.
- **Commande** : une instruction, par exemple `ls` pour lister des fichiers.
- **WSL** : *Windows Subsystem for Linux*, un vrai Linux qui tourne dans Windows, sans le réinstaller.

## Pourquoi apprendre le terminal

Un serveur n'a presque jamais d'écran ni de souris. Pour l'administrer, on s'y connecte à distance et on tape des commandes. Même sur ton propre ordinateur, certaines tâches sont bien plus rapides au clavier : renommer 200 fichiers, chercher un mot dans tout un projet, lancer un programme avec des options précises.

Autre avantage : une commande se copie, se rejoue et s'automatise. Un clic, non. C'est pour ça que les tutoriels de Docker, de Python ou de Terraform te donnent des commandes à taper et non des captures d'écran de menus.

## Choisir comment installer Linux

Tu as trois chemins. Pour la plupart des gens sous Windows 10 ou 11, le premier est le bon.

| Option | Pour qui | Contrepartie |
|---|---|---|
| **WSL** (recommandé) | Windows 10 (2004+) ou 11 | Pas d'interface graphique complète, mais ce n'est pas utile ici |
| **Machine virtuelle** (VirtualBox) | PC avec au moins 8 Go de RAM | Plus lourd et plus lent à démarrer |
| **Double démarrage** | Si tu veux Linux en vrai | Touche au disque : sauvegarde d'abord, et ce n'est pas nécessaire pour ce cours |

Si tu es déjà sur macOS ou sur Linux, tu as un terminal : ouvre l'application « Terminal » et passe directement à la section suivante.

## Installer WSL avec Ubuntu

Ouvre **PowerShell en administrateur** (clic droit sur le menu Démarrer, puis « Terminal (admin) » ou « Windows PowerShell (admin) »), et tape :

```powershell
wsl --install -d Ubuntu
```

Redémarre l'ordinateur quand Windows le demande. Au retour, une fenêtre Ubuntu s'ouvre et te demande de choisir un **nom d'utilisateur** et un **mot de passe**. Quand tu tapes le mot de passe, rien ne s'affiche, pas même des points. C'est normal, tape-le quand même et valide.

Si la commande répond que `wsl` est inconnue, ta version de Windows est trop ancienne : mets Windows à jour, ou passe par une machine virtuelle.

## Ta première commande

Une fois la fenêtre Ubuntu ouverte, tu vois une ligne qui ressemble à ceci :

```text
maath@PC:~$
```

Elle se lit ainsi : `utilisateur@machine:dossier-actuel$`. Le `~` veut dire « ton dossier personnel » et le `$` signifie que le shell attend ta commande. Tape la commande, puis **Entrée**. Tu n'as jamais besoin de retaper le `$`.

Quelques réflexes qui te feront gagner du temps :

- **Flèche du haut** : rappelle la commande précédente.
- **Tab** : complète un nom de fichier ou de dossier.
- **Ctrl + C** : arrête une commande qui tourne ou qui est bloquée.
- **Ctrl + L** (ou la commande `clear`) : nettoie l'écran.

## Essaie toi-même

Tape ces commandes une par une. Les lignes qui commencent par `#` sont des commentaires, tu peux ne pas les recopier.

```bash
# Qui suis-je ?
whoami

# Quelle version de Linux est installée ?
cat /etc/os-release

# Quelle est la date ?
date

# Afficher un message
echo "Bonjour depuis Linux"

# Mettre à jour la liste des paquets (demande ton mot de passe)
sudo apt update
```

Tu devrais voir ton nom d'utilisateur, le mot « Ubuntu » dans la deuxième réponse, puis ton message. Si `sudo apt update` affiche une longue liste de lignes, tout va bien.""",
    ),
    2: dict(
        minutes=30, level="debutant",
        objectives="Savoir où tu te trouves dans l'arborescence avec pwd\nLister le contenu d'un dossier avec ls et ses options\nTe déplacer avec cd, chemins absolus et relatifs",
        body="""Dans Linux, tout est rangé dans une arborescence de dossiers, comme l'Explorateur de fichiers de Windows, sauf que tu la parcours au clavier. Trois commandes suffisent pour ne plus jamais être perdu : `pwd`, `ls` et `cd`.

**Quelques mots avant de commencer**

- **Répertoire** : un dossier. Les deux mots veulent dire la même chose.
- **Répertoire courant** : le dossier dans lequel tu te trouves à l'instant.
- **Chemin** : l'adresse d'un fichier ou d'un dossier, par exemple `/home/maath/projets`.
- **Racine** : le point de départ de tout, écrit `/`.
- **Option** : un réglage ajouté à une commande, avec un tiret : `ls -l`.

## Comprendre l'arborescence

Il n'y a pas de `C:` ni de `D:`. Tout part d'un seul dossier, la racine `/`, et se ramifie :

```text
/
├── home/
│   └── maath/        <- ton dossier personnel, aussi écrit ~
│       ├── projets/
│       └── notes.txt
├── etc/              <- fichiers de configuration du système
├── var/              <- journaux (logs) et données qui changent
└── tmp/              <- fichiers temporaires
```

Tu travailleras presque toujours dans ton dossier personnel. Les dossiers du système (`/etc`, `/var`…) servent à regarder et à configurer, pas à ranger tes affaires.

Autre point qui piège les débutants : Linux distingue les majuscules des minuscules. `Projets` et `projets` sont deux dossiers différents.

## Savoir où tu es avec pwd

`pwd` signifie *print working directory*. Elle affiche le chemin complet du dossier où tu te trouves.

```bash
pwd
# /home/maath
```

Quand tu ouvres un terminal, tu es dans ton dossier personnel. En cas de doute pendant le cours, tape `pwd` : c'est la commande qui te remet les idées en place.

## Voir le contenu avec ls

`ls` liste les fichiers et dossiers du répertoire courant. Elle devient vraiment utile avec ses options :

| Commande | Effet |
|---|---|
| `ls` | Liste simple |
| `ls -l` | Liste détaillée : droits, propriétaire, taille, date |
| `ls -a` | Montre aussi les fichiers cachés (ceux dont le nom commence par un point) |
| `ls -lh` | Détaillée, avec des tailles lisibles (Ko, Mo) |
| `ls projets` | Liste le contenu d'un autre dossier sans y aller |

On peut combiner les options : `ls -lah` fait tout à la fois.

## Se déplacer avec cd

`cd` signifie *change directory*. On lui donne le dossier où aller.

Il existe deux façons d'écrire un chemin :

- **Absolu** : il commence par `/` et part de la racine. Il marche depuis n'importe où. Exemple : `cd /home/maath/projets`.
- **Relatif** : il part du dossier où tu es. Exemple : depuis ton dossier personnel, `cd projets`.

Et quelques raccourcis à connaître par cœur :

| Raccourci | Signification |
|---|---|
| `cd ..` | Remonter d'un dossier |
| `cd ~` ou `cd` seul | Revenir à ton dossier personnel |
| `cd -` | Retourner au dossier précédent |
| `.` | Le dossier courant (on le rencontre souvent, par exemple dans `ls .`) |

Si un nom de dossier contient un espace, entoure-le de guillemets : `cd "Mes documents"`. Ou, mieux, évite les espaces dans tes noms de dossiers et écris `mes-documents`.

## Essaie toi-même

Tu vas créer un petit terrain d'exercice avec `mkdir` (créer un dossier), puis t'y promener.

```bash
# Où suis-je ?
pwd

# Créer un dossier d'exercice avec deux sous-dossiers d'un coup
mkdir -p ~/exercice/notes ~/exercice/projets

# Voir ce que j'ai créé
ls ~/exercice

# Entrer dedans (chemin relatif depuis ~)
cd exercice
pwd

# Descendre dans un sous-dossier, puis remonter de deux niveaux
cd projets
cd ../..
pwd

# Retourner au dossier précédent
cd -

# Revenir chez moi, puis afficher tout y compris les fichiers cachés
cd ~
ls -lah
```

Après `cd ../..` tu dois te retrouver dans ton dossier personnel. Si tu as une erreur « No such file or directory », relis le chemin : une majuscule ou une lettre en trop suffit.""",
    ),
    3: dict(
        minutes=35, level="debutant",
        objectives="Créer des dossiers et des fichiers avec mkdir et touch\nCopier, déplacer et renommer avec cp et mv\nSupprimer sans te faire piéger avec rm, et lire un fichier avec cat",
        body="""Tu sais où tu es et comment te déplacer. Il reste à agir sur les fichiers : en créer, les copier, les déplacer, les supprimer. C'est le quotidien du terminal, et c'est aussi là qu'une erreur coûte le plus cher, donc on va y aller avec méthode.

**Quelques mots avant de commencer**

- **Argument** : ce que tu donnes à une commande pour qu'elle sache sur quoi agir (`cp a.txt b.txt` a deux arguments).
- **Source / destination** : le fichier de départ et l'endroit où il doit aller.
- **Récursif** : qui s'applique au dossier et à tout ce qu'il contient, sous-dossiers compris (option `-r`).
- **Joker** : un caractère spécial qui remplace d'autres caractères, comme `*`.

## Créer des dossiers et des fichiers

```bash
mkdir rapports            # un dossier
mkdir -p a/b/c            # toute une chaîne de dossiers d'un coup
touch notes.txt           # un fichier vide (ou met à jour sa date s'il existe)
```

`mkdir -p` crée les dossiers parents manquants et ne se plaint pas si le dossier existe déjà. C'est la version à retenir.

## Copier avec cp

La forme est toujours `cp source destination`.

```bash
cp notes.txt sauvegarde.txt        # copie sous un autre nom
cp notes.txt rapports/             # copie dans un dossier
cp -r rapports archive             # copie un dossier entier (-r obligatoire)
```

Sans `-r`, `cp` refuse de copier un dossier. Attention aussi : si la destination existe déjà, elle est écrasée sans prévenir. Ajoute `-i` pour qu'on te demande confirmation.

## Déplacer et renommer avec mv

Linux n'a pas de commande « renommer » : renommer, c'est déplacer vers un nouveau nom.

```bash
mv notes.txt idees.txt             # renomme
mv idees.txt rapports/             # déplace dans un dossier
mv rapports/idees.txt .            # ramène ici (le point = dossier courant)
```

`mv` marche aussi sur les dossiers, sans option particulière.

## Supprimer avec rm

C'est la commande dangereuse. **Il n'y a pas de corbeille** : ce qui est supprimé avec `rm` est parti.

```bash
rm sauvegarde.txt          # supprime un fichier
rm -i sauvegarde.txt       # demande confirmation avant
rmdir dossier-vide         # supprime un dossier vide seulement
rm -r archive              # supprime un dossier et tout son contenu
```

Trois règles qui t'évitent les catastrophes :

1. Avant de supprimer avec un joker, lance d'abord un `ls` avec le même motif, par exemple `ls *.log`, et lis ce qui s'affiche. Si ça te convient, remplace `ls` par `rm`.
2. Relis ta commande avant d'appuyer sur Entrée. Un espace de trop dans `rm -r projets /` n'a pas le même sens que `rm -r projets/`.
3. Ne tape jamais `rm -rf` (récursif et sans confirmation) sur un chemin que tu n'as pas relu, et surtout pas avec `sudo`.

## Lire un fichier avec cat, head et tail

```bash
cat notes.txt              # affiche tout le fichier
head -n 5 notes.txt        # les 5 premières lignes
tail -n 5 notes.txt        # les 5 dernières lignes
```

`cat` est parfait pour un petit fichier. Pour un gros fichier, `head` et `tail` évitent de faire défiler des milliers de lignes. Tu peux aussi écrire dans un fichier depuis le terminal : `echo "ligne 1" > notes.txt` remplace le contenu, `echo "ligne 2" >> notes.txt` ajoute à la fin. Les redirections sont détaillées dans le cours 3.

## Essaie toi-même

On repart du terrain d'exercice. Fais bien chaque étape et regarde le résultat avec `ls` entre les commandes.

```bash
# Se placer et préparer
cd ~/exercice
mkdir -p rapports/2026

# Créer un fichier et lui donner du contenu
echo "Point de départ" > notes.txt
echo "Deuxième idée" >> notes.txt
cat notes.txt

# Copier, renommer, déplacer
cp notes.txt rapports/2026/notes-copie.txt
mv notes.txt idees.txt
mv idees.txt rapports/
ls -R

# Vérifier avant de supprimer, puis supprimer
ls rapports/2026/*.txt
rm -i rapports/2026/notes-copie.txt

# Nettoyer tout le terrain d'exercice quand tu as fini
cd ~
rm -r exercice
```

`ls -R` liste récursivement : tu dois voir `idees.txt` dans `rapports` et le dossier `2026` vide après la suppression.""",
    ),
}

LINUX_1_QUIZ = [
    ("Quelle commande affiche le dossier dans lequel tu te trouves ?",
     "`pwd` (print working directory) affiche le chemin complet du répertoire courant.",
     [("pwd", True), ("ls", False), ("cd", False), ("whoami", False)]),
    ("Tu es dans /home/maath/projets. Quelle commande te ramène dans /home/maath ?",
     "`cd ..` remonte d'un niveau. `cd ~` t'aurait aussi ramené dans ton dossier personnel, mais ici c'est le même endroit.",
     [("cd ..", True), ("cd /", False), ("cd -r", False), ("ls ..", False)]),
    ("Que fait `ls -a` en plus de `ls` ?",
     "L'option `-a` (all) montre aussi les fichiers cachés, ceux dont le nom commence par un point.",
     [("Il montre les fichiers cachés", True), ("Il trie par taille", False),
      ("Il affiche les droits d'accès", False), ("Il supprime les fichiers vides", False)]),
    ("Comment renomme-t-on un fichier sous Linux ?",
     "Il n'existe pas de commande dédiée : `mv ancien nouveau` déplace le fichier vers un nouveau nom.",
     [("Avec mv", True), ("Avec rename-file", False), ("Avec cp puis ls", False), ("Avec touch", False)]),
    ("Que se passe-t-il quand on supprime un fichier avec rm ?",
     "Il n'y a pas de corbeille dans le terminal : le fichier est supprimé définitivement. D'où le réflexe de vérifier avec `ls` avant.",
     [("Il est supprimé définitivement, sans corbeille", True), ("Il va dans la corbeille", False),
      ("Il est déplacé dans /tmp", False), ("Il est seulement caché", False)]),
]

LINUX_1_PROJECTS = {
    1: """## Mission

Tu rejoins une petite équipe qui n'a aucune organisation sur son poste de travail. Ta mission : monter l'arborescence d'un projet de A à Z, **uniquement au terminal**.

## Ce que tu dois construire

Dans ton dossier personnel, crée :

```text
mon-projet/
├── docs/
│   └── lisez-moi.txt      (au moins 2 lignes de texte)
├── donnees/
│   └── brut/
└── scripts/
```

Ensuite :

1. Copie `lisez-moi.txt` dans `scripts/` sous le nom `notes.txt`.
2. Renomme `docs/lisez-moi.txt` en `docs/readme.txt`.
3. Supprime `scripts/notes.txt`.

## Ce que tu rends

Colle dans le champ de texte ci-dessous le résultat de ces trois commandes, dans cet ordre :

```bash
cd ~ && ls -R mon-projet
cat mon-projet/docs/readme.txt
history | tail -n 15
```

Le formateur vérifie l'arborescence, le contenu du fichier et les commandes que tu as utilisées.""",
    2: """## Mission

Explorer sans se perdre. On te demande de répondre à des questions sur le système **en utilisant seulement `pwd`, `ls` et `cd`**.

## Ce que tu dois trouver

1. Quel est le chemin absolu de ton dossier personnel ?
2. Combien de fichiers et dossiers (cachés compris) y a-t-il dans ton dossier personnel ?
3. Quels sont les dossiers qui se trouvent directement à la racine `/` ?
4. Dans `/etc`, quel fichier s'appelle `os-release` et quelle est sa taille ? (utilise `ls -lh`)
5. Va dans `/var/log`, puis reviens dans ton dossier personnel en **une seule commande**.

## Ce que tu rends

Colle dans le champ de texte tes cinq réponses, avec pour chacune la commande que tu as tapée, par exemple :

```text
1. /home/maath   (commande : pwd)
```

Le formateur vérifie les réponses et la façon de les obtenir.""",
}
