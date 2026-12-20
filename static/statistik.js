/* Statistiksidan: visar detaljer för stapeln eller landet som markeras (mus, tangentbord eller tryck). */
(function () {
  function markera(alla, e, mal, klass) {
    mal.textContent = e.getAttribute("data-info") || "";
    Array.prototype.forEach.call(alla, function (x) { x.classList.remove("vald"); });
    e.classList.add("vald");
    if (klass) {
      var kod = e.getAttribute("data-land");
      Array.prototype.forEach.call(document.querySelectorAll("[data-land]"), function (x) {
        x.classList.toggle("vald", x.getAttribute("data-land") === kod);
      });
    }
  }
  function koppla(valjare, malId, land) {
    var mal = document.getElementById(malId);
    if (!mal) return;
    var alla = document.querySelectorAll(valjare);
    Array.prototype.forEach.call(alla, function (e) {
      function visa() { markera(alla, e, mal, land); }
      e.addEventListener("mouseenter", visa);
      e.addEventListener("focus", visa);
      e.addEventListener("click", visa);
    });
  }
  koppla(".vk-stapel", "vk-info", false);
  koppla("[data-land]", "kt-info", true);
})();

/* Detaljlistor: ett klick (eller Enter) på en nivå, tillverkare, stapel eller land visar vilka sårbarheter det gäller. */
(function () {
  var alla = document.querySelectorAll("[data-yta]");
  function visa(e) {
    var id = e.getAttribute("data-yta"), yta = document.getElementById(id);
    if (!yta) return;
    var nyckel = e.getAttribute("data-key"), funnen = false;
    Array.prototype.forEach.call(yta.querySelectorAll(".drill"), function (p) {
      var pa = p.getAttribute("data-key") === nyckel;
      p.hidden = !pa;
      if (pa) funnen = true;
    });
    var tips = yta.querySelector(".drill-tips");
    if (tips) tips.hidden = funnen;
    Array.prototype.forEach.call(alla, function (x) {
      if (x.getAttribute("data-yta") === id && (x.classList.contains("seg") || x.classList.contains("lg-knapp") || x.classList.contains("bar-klick"))) {
        x.classList.toggle("vald", x.getAttribute("data-key") === nyckel);
      }
    });
    if (funnen && yta.scrollIntoView && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) yta.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }
  Array.prototype.forEach.call(alla, function (e) {
    e.addEventListener("click", function () { visa(e); });
    if (e.tagName.toLowerCase() !== "button") {
      e.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); visa(e); } });
    }
  });
})();
