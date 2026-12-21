/* Sök på Kunskapssidan. Filtrerar guiderna direkt i webbläsaren, inget skickas någonstans. */
(function () {
  var fält = document.getElementById("kun-sok");
  if (!fält) return;
  var rader = Array.prototype.slice.call(document.querySelectorAll(".kun-ul li"));
  var grupper = Array.prototype.slice.call(document.querySelectorAll(".kun-grupp"));
  var borja = document.getElementById("borja-har");
  var tomt = document.getElementById("kun-tomt");

  function rensa(s) {
    return (s || "").toLowerCase().replace(/\s+/g, " ").trim();
  }

  function filtrera() {
    var ord = rensa(fält.value).split(" ").filter(Boolean);
    var traffar = 0;
    rader.forEach(function (li) {
      var text = li.getAttribute("data-sok") || "";
      var ok = ord.every(function (o) { return text.indexOf(o) !== -1; });
      li.hidden = !ok;
      if (ok) traffar++;
    });
    grupper.forEach(function (g) {
      var synlig = g.querySelector(".kun-ul li:not([hidden])");
      g.hidden = !synlig;
    });
    if (borja) borja.hidden = ord.length > 0;
    if (tomt) tomt.hidden = !(ord.length > 0 && traffar === 0);
  }

  fält.addEventListener("input", filtrera);
  fält.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { fält.value = ""; filtrera(); }
  });
})();
