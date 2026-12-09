// Notebook dans la page : l'élève écrit et exécute son code (Python, via Pyodide) puis rend son travail.
// Fichier séparé : la politique de sécurité du site interdit les scripts écrits dans la page.
(function () {
  var root = document.getElementById("notebook");
  if (!root) return;

  var base = root.dataset.pyodide;
  var workerUrl = root.dataset.worker;
  var storeKey = "nb-" + root.dataset.project;
  var TIMEOUT_MS = 20000;

  var cellsBox = root.querySelector(".nb-cells");
  var statusBox = root.querySelector(".nb-status");
  var starter = (document.getElementById("nb-starter") || {}).value || "";
  var form = document.getElementById("nb-form");
  var fileInput = document.getElementById("nb-file");
  var submitBtn = root.querySelector("[data-act=submit]");
  var runAllBtn = root.querySelector("[data-act=runall]");
  var addBtn = root.querySelector("[data-act=add]");

  var worker = null, ready = false, counter = 0, pending = null, timer = null, busy = false;
  var cells = [];

  function say(text, kind) {
    statusBox.textContent = text;
    statusBox.className = "nb-status" + (kind ? " " + kind : "");
  }

  function save() {
    try { localStorage.setItem(storeKey, JSON.stringify(cells.map(function (c) { return c.area.value; }))); } catch (e) {}
  }
  function load() {
    try {
      var data = JSON.parse(localStorage.getItem(storeKey) || "null");
      if (Array.isArray(data) && data.length) return data.slice(0, 30).map(String);
    } catch (e) {}
    return null;
  }

  // ---------- moteur Python ----------
  function startWorker() {
    ready = false;
    if (worker) worker.terminate();
    worker = new Worker(workerUrl, { type: "module" });
    worker.onmessage = onMessage;
    worker.onerror = function () { fatal("Le moteur Python n'a pas pu démarrer."); };
    say("Chargement de Python (quelques secondes la première fois)…", "wait");
    setBusy(true);
    worker.postMessage({ type: "init", base: base });
  }

  function fatal(text) {
    say(text + " Tu peux déposer ton fichier .ipynb à la place, plus bas.", "ko");
    setBusy(true, true);
    var details = document.getElementById("nb-fallback");
    if (details) details.open = true;
  }

  function onMessage(event) {
    var msg = event.data;
    if (msg.type === "ready") {
      ready = true;
      say("Python est prêt. Maj + Entrée exécute la cellule.", "ok");
      setBusy(false);
    } else if (msg.type === "fatal") {
      fatal("Le moteur Python n'est pas disponible (" + msg.error + ").");
    } else if (msg.type === "done" && pending && pending.id === msg.id) {
      clearTimeout(timer);
      var done = pending; pending = null;
      done.resolve(msg);
    } else if (msg.type === "reset-done" && pending && pending.id === "reset") {
      var r = pending; pending = null; r.resolve(msg);
    }
  }

  function send(payload, id) {
    return new Promise(function (resolve) {
      pending = { id: id, resolve: resolve };
      worker.postMessage(payload);
    });
  }

  function runCode(code) {
    var id = ++counter;
    var p = send({ type: "run", id: id, code: code }, id);
    timer = setTimeout(function () {
      // Boucle sans fin : on arrête le moteur, on le relance, et on le dit à l'élève.
      var stuck = pending; pending = null;
      worker.terminate();
      startWorker();
      stuck.resolve({ out: [], result: null, timedOut: true, error: {
        ename: "Temps dépassé", evalue: "Le code tourne depuis plus de 20 secondes, je l'ai arrêté.",
        text: "Le code tourne depuis plus de 20 secondes : il y a sans doute une boucle qui ne s'arrête pas." } });
    }, TIMEOUT_MS);
    return p;
  }

  function waitReady() {
    return new Promise(function (resolve) {
      (function check() { if (ready) resolve(); else setTimeout(check, 100); })();
    });
  }

  // ---------- cellules ----------
  function setBusy(flag, locked) {
    busy = flag;
    root.classList.toggle("is-busy", flag);
    [runAllBtn, submitBtn, addBtn].forEach(function (b) { if (b) b.disabled = flag || !!locked; });
    cells.forEach(function (c) { c.run.disabled = flag || !!locked; });
  }

  function grow(area) {
    area.style.height = "auto";
    area.style.height = Math.min(area.scrollHeight + 2, 520) + "px";
  }

  function addCell(code) {
    var wrap = document.createElement("div");
    wrap.className = "nb-cell";
    var label = document.createElement("span");
    label.className = "nb-label";
    label.textContent = "In [ ]";
    var area = document.createElement("textarea");
    area.className = "nb-code";
    area.spellcheck = false;
    area.rows = 3;
    area.value = code || "";
    area.setAttribute("aria-label", "Cellule de code");
    var bar = document.createElement("div");
    bar.className = "nb-bar";
    var run = document.createElement("button");
    run.type = "button"; run.className = "nb-btn"; run.textContent = "Exécuter";
    var del = document.createElement("button");
    del.type = "button"; del.className = "nb-btn ghost"; del.textContent = "Supprimer";
    bar.appendChild(run); bar.appendChild(del);
    var out = document.createElement("div");
    out.className = "nb-out";
    out.setAttribute("aria-live", "polite");
    wrap.appendChild(label); wrap.appendChild(area); wrap.appendChild(bar); wrap.appendChild(out);
    cellsBox.appendChild(wrap);

    var cell = { wrap: wrap, area: area, run: run, label: label, out: out, outputs: [], count: null };
    cells.push(cell);

    area.addEventListener("input", function () { grow(area); save(); });
    area.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && e.shiftKey) { e.preventDefault(); if (!busy) execute(cell); }
      else if (e.key === "Tab" && !e.shiftKey) {
        e.preventDefault();
        var s = area.selectionStart;
        area.value = area.value.slice(0, s) + "    " + area.value.slice(area.selectionEnd);
        area.selectionStart = area.selectionEnd = s + 4;
        save();
      }
    });
    run.addEventListener("click", function () { execute(cell); });
    del.addEventListener("click", function () {
      if (cells.length === 1) { area.value = ""; showOutputs(cell, []); grow(area); save(); return; }
      cells.splice(cells.indexOf(cell), 1);
      wrap.remove();
      save();
    });
    grow(area);
    return cell;
  }

  function showOutputs(cell, outputs) {
    cell.outputs = outputs;
    cell.out.textContent = "";
    outputs.forEach(function (o) {
      var pre = document.createElement("pre");
      pre.className = "nb-line " + (o.output_type === "error" ? "err" : o.name === "stderr" ? "stderr" : "");
      if (o.output_type === "stream") pre.textContent = o.text.join("");
      else if (o.output_type === "execute_result") pre.textContent = o.data["text/plain"].join("");
      else pre.textContent = o.traceback.join("\n");
      cell.out.appendChild(pre);
    });
    cell.out.hidden = outputs.length === 0;
  }

  // Regroupe les lignes affichées au fil de l'eau en flux « stdout » / « stderr », comme Jupyter.
  function toOutputs(res) {
    var outputs = [];
    (res.out || []).forEach(function (pair) {
      var last = outputs[outputs.length - 1];
      if (last && last.output_type === "stream" && last.name === pair[0]) last.text.push(pair[1]);
      else outputs.push({ output_type: "stream", name: pair[0], text: [pair[1]] });
    });
    if (res.result !== null && res.result !== undefined) {
      outputs.push({ output_type: "execute_result", metadata: {}, data: { "text/plain": [res.result] }, execution_count: null });
    }
    if (res.error) {
      outputs.push({ output_type: "error", ename: res.error.ename, evalue: res.error.evalue,
                     traceback: [res.error.text] });
    }
    return outputs;
  }

  var executionCount = 0;
  async function execute(cell) {
    if (!ready) return;
    setBusy(true);
    cell.label.textContent = "In [*]";
    var res = await runCode(cell.area.value);
    cell.count = ++executionCount;
    cell.label.textContent = "In [" + cell.count + "]";
    showOutputs(cell, toOutputs(res));
    if (!res.timedOut) { say("Python est prêt. Maj + Entrée exécute la cellule.", "ok"); setBusy(false); }
    else await waitReady();
    return res;
  }

  async function runAll() {
    if (!ready) await waitReady();
    setBusy(true);
    say("Je repars de zéro et j'exécute toutes les cellules…", "wait");
    await send({ type: "reset" }, "reset");
    executionCount = 0;
    var failed = false;
    for (var i = 0; i < cells.length; i++) {
      cells[i].label.textContent = "In [*]";
      var res = await runCode(cells[i].area.value);
      cells[i].count = ++executionCount;
      cells[i].label.textContent = "In [" + cells[i].count + "]";
      var outputs = toOutputs(res);
      showOutputs(cells[i], outputs);
      if (res.timedOut) { await waitReady(); }
      if (res.error) { failed = true; break; }   // comme « Run All » : on s'arrête à la première erreur
    }
    setBusy(false);
    say(failed ? "Une cellule a une erreur : corrige-la avant de rendre ton travail." : "Tout s'est bien exécuté.",
        failed ? "ko" : "ok");
    return !failed;
  }

  function buildNotebook() {
    return JSON.stringify({
      nbformat: 4, nbformat_minor: 5,
      metadata: { kernelspec: { name: "python3", display_name: "Python 3", language: "python" } },
      cells: cells.map(function (c) {
        return { cell_type: "code", metadata: {}, execution_count: c.count,
                 source: c.area.value.split(/(?<=\n)/), outputs: c.outputs };
      }),
    });
  }

  async function submit() {
    var ok = await runAll();
    if (!ok) return;
    var file = new File([buildNotebook()], "rendu.ipynb", { type: "application/json" });
    var transfer = new DataTransfer();
    transfer.items.add(file);
    fileInput.files = transfer.files;
    say("J'envoie ton travail pour la vérification…", "wait");
    form.submit();
  }

  addBtn.addEventListener("click", function () { var c = addCell(""); c.area.focus(); save(); });
  runAllBtn.addEventListener("click", runAll);
  submitBtn.addEventListener("click", submit);

  var saved = load();
  (saved || [starter || "# Écris ton code ici\n"]).forEach(function (code) { addCell(code); });
  cells.forEach(function (c) { c.out.hidden = true; });
  setBusy(true);
  startWorker();
})();
