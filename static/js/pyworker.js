// Exécute le Python de l'élève dans son navigateur (Pyodide), à l'écart de la page.
// Rien n'est envoyé au serveur : le code tourne sur l'ordinateur de l'élève.
// Worker de type « module » : Pyodide 314 ne démarre plus dans un worker classique.
var py = null;

var HELPER = [
  "import ast, sys",
  "_ns = {'__name__': '__main__'}",
  "def _run(code):",
  "    tree = ast.parse(code, '<cellule>')",
  "    last = None",
  "    if tree.body and isinstance(tree.body[-1], ast.Expr):",
  "        last = ast.Expression(tree.body.pop().value)",
  "    exec(compile(tree, '<cellule>', 'exec'), _ns)",
  "    if last is not None:",
  "        value = eval(compile(last, '<cellule>', 'eval'), _ns)",
  "        if value is not None:",
  "            return repr(value)",
  "    return None",
  "def _reset():",
  "    _ns.clear()",
  "    _ns['__name__'] = '__main__'",
].join("\n");

function describeError(err) {
  var text = String((err && err.message) || err);
  var lines = text.trim().split("\n");
  var last = lines[lines.length - 1] || "Erreur";
  var cut = last.indexOf(":");
  // On garde seulement la partie utile du traceback : à partir de la cellule de l'élève.
  var start = 0;
  for (var i = 0; i < lines.length; i++) {
    if (lines[i].indexOf('File "<cellule>"') !== -1) { start = Math.max(i - 1, 0); break; }
  }
  var shown = lines.slice(start).join("\n");
  return {
    ename: cut > 0 ? last.slice(0, cut) : "Erreur",
    evalue: cut > 0 ? last.slice(cut + 1).trim() : last,
    text: shown,
  };
}

self.onmessage = async function (event) {
  var msg = event.data;
  try {
    if (msg.type === "init") {
      var pyodide = await import(msg.base + "pyodide.mjs");
      py = await pyodide.loadPyodide({ indexURL: msg.base });
      py.setStdin({ stdin: function () { return undefined; } });
      py.runPython(HELPER);
      self.postMessage({ type: "ready" });
    } else if (msg.type === "reset") {
      py.globals.get("_reset")();
      self.postMessage({ type: "reset-done" });
    } else if (msg.type === "run") {
      var out = [];
      py.setStdout({ batched: function (s) { out.push(["stdout", s + "\n"]); } });
      py.setStderr({ batched: function (s) { out.push(["stderr", s + "\n"]); } });
      var result = null, error = null;
      try {
        result = py.globals.get("_run")(msg.code);
        if (result === undefined) result = null;
      } catch (err) {
        error = describeError(err);
      }
      self.postMessage({ type: "done", id: msg.id, out: out, result: result, error: error });
    }
  } catch (err) {
    self.postMessage({ type: "fatal", error: String((err && err.message) || err) });
  }
};
