"""Correction automatique d'un notebook Jupyter (.ipynb), SANS jamais l'exécuter.

On lit le fichier comme du simple texte JSON puis on vérifie deux choses :
  - le code écrit par l'élève (analysé avec `ast`, donc un nom caché dans un commentaire ou une
    chaîne de caractères ne compte pas) ;
  - les résultats enregistrés dans le notebook (ce que Jupyter affiche sous chaque cellule).

Limite assumée : un élève de mauvaise foi pourrait écrire à la main les résultats dans le fichier.
Pas de certificat à la clé ici, donc on accepte ce compromis, et le formateur peut relire le
notebook dans l'admin (il est conservé avec chaque rendu).

Règles possibles (champ `checks` d'un projet, une liste de dictionnaires) :
  {"type": "call",   "name": "read_csv",  "label": "Charger le CSV avec read_csv"}
        -> un appel de fonction ou de méthode porte ce nom (pd.read_csv(...), df.groupby(...)) ;
           "name" peut aussi être une liste : au moins un des noms doit être appelé
  {"type": "output", "contains": "184500", "label": "Le total du riz est affiché"}
        -> ce texte apparaît dans les résultats (espaces et séparateurs de milliers ignorés)
  {"type": "output_any", "contains": ["184500", "184 500"], "label": "..."}
        -> au moins un de ces textes apparaît
Chaque règle peut avoir un "hint" : l'astuce affichée à l'élève quand la règle échoue.
En plus, un notebook dont une cellule s'est terminée en erreur est toujours refusé.
"""
import ast
import json
import re

# Séparateurs ignorés quand on compare les résultats : "184 500", "184,500" et "184500" sont égaux.
_SEPARATORS = re.compile(r"[\s,_  ']")


class NotebookError(ValueError):
    """Le fichier n'est pas un notebook lisible."""


def _normalise(text):
    return _SEPARATORS.sub("", text)


def _cell_source(cell):
    src = cell.get("source", "")
    return "".join(src) if isinstance(src, list) else str(src)


def _strip_magics(source):
    """Retire les lignes %magic et !commande, que `ast` ne comprend pas."""
    return "\n".join(l for l in source.splitlines() if not l.lstrip().startswith(("%", "!")))


def _called_names(source):
    """Noms appelés dans un bout de code : `pd.read_csv(x)` donne {"read_csv"}."""
    names = set()
    try:
        tree = ast.parse(_strip_magics(source))
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return names
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name):
                names.add(f.id)
            elif isinstance(f, ast.Attribute):
                names.add(f.attr)
    return names


def _output_text(output):
    kind = output.get("output_type")
    if kind == "stream":
        t = output.get("text", "")
        return "".join(t) if isinstance(t, list) else str(t)
    if kind in ("execute_result", "display_data"):
        t = (output.get("data") or {}).get("text/plain", "")
        return "".join(t) if isinstance(t, list) else str(t)
    return ""


def read_notebook(raw):
    """Retourne (noms appelés, texte des résultats, nombre de cellules en erreur)."""
    try:
        nb = json.loads(raw)
    except (ValueError, RecursionError):
        raise NotebookError("Ce fichier n'est pas un notebook valide (.ipynb).")
    cells = nb.get("cells") if isinstance(nb, dict) else None
    if not isinstance(cells, list):
        raise NotebookError("Ce fichier n'est pas un notebook valide (.ipynb).")

    called, outputs, errors = set(), [], 0
    for cell in cells:
        if not isinstance(cell, dict) or cell.get("cell_type") != "code":
            continue
        called |= _called_names(_cell_source(cell))
        for out in cell.get("outputs") or []:
            if not isinstance(out, dict):
                continue
            if out.get("output_type") == "error":
                errors += 1
            outputs.append(_output_text(out))
    return called, "\n".join(outputs), errors


def grade_notebook(raw, checks):
    """Corrige un notebook. Retourne (réussi, [{"label", "ok", "hint"}, ...])."""
    called, outputs, errors = read_notebook(raw)
    flat = _normalise(outputs)

    results = []
    for rule in checks:
        kind = rule.get("type")
        if kind == "call":
            names = rule["name"] if isinstance(rule["name"], list) else [rule["name"]]
            ok = any(n in called for n in names)
        elif kind == "output":
            ok = _normalise(str(rule["contains"])) in flat
        elif kind == "output_any":
            ok = any(_normalise(str(c)) in flat for c in rule["contains"])
        else:
            raise ValueError(f"Règle inconnue : {kind!r}")
        results.append({"label": rule.get("label", ""), "ok": ok, "hint": rule.get("hint", "")})

    results.append({
        "label": "Aucune cellule ne se termine en erreur",
        "ok": errors == 0,
        "hint": "Relance tout le notebook (Kernel, Restart & Run All) et corrige les erreurs avant de le déposer.",
    })
    return all(r["ok"] for r in results), results
