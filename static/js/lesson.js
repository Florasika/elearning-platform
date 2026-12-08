// Ajoute un bouton « Copier » sur chaque bloc de code d'une leçon.
// Fichier séparé : la politique de sécurité du site interdit les scripts écrits dans la page.
(function () {
  var blocks = document.querySelectorAll(".prose pre");
  if (!blocks.length || !navigator.clipboard) return;
  blocks.forEach(function (pre) {
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "copy-btn";
    btn.textContent = "Copier";
    btn.addEventListener("click", function () {
      navigator.clipboard.writeText(pre.innerText.replace(/\n$/, "")).then(function () {
        btn.textContent = "Copié";
        btn.classList.add("done");
        setTimeout(function () { btn.textContent = "Copier"; btn.classList.remove("done"); }, 1800);
      });
    });
    pre.appendChild(btn);
  });
})();
