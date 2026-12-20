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
