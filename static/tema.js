/* Kugghjulet: Utseende > Färg (mörkt, ljust, retro, svart-vitt, text-TV) och Text (fem typsnittsstilar).
   Valen sparas bara i den egna webbläsaren. */
(function () {
  var TEMAN = ["morkt", "ljust", "retro", "svartvit", "texttv"];
  var TYPER = ["standard", "serif", "skrivmaskin", "militar", "tydlig"];
  var root = document.documentElement;
  var meny = document.getElementById("instal");
  if (!meny) return;

  function lasa(nyckel, std) { try { return localStorage.getItem(nyckel) || std; } catch (e) { return std; } }
  function spara(nyckel, v) { try { localStorage.setItem(nyckel, v); } catch (e) {} }

  function visa(namn, v) {
    var r = meny.querySelector('input[name="' + namn + '"][value="' + v + '"]');
    if (!r) return;
    r.checked = true;
    var lbl = r.parentNode.lastChild.textContent.trim();
    var m = document.getElementById(namn === "tema" ? "val-tema" : "val-typ");
    if (m) m.textContent = lbl;
  }

  /* Fliksikonen följer temat (bakgrund, kropp, kärna) */
  var IKON = { morkt: ["#0a0f1e", "#ef4444", "#38bdf8"], ljust: ["#f4f6fb", "#c62828", "#0b6aa8"], retro: ["#efe3c2", "#a4160a", "#f8efd5"],
               svartvit: ["#000000", "#ffffff", "#000000"], texttv: ["#000000", "#ff0000", "#ffff00"] };
  function ikon(t) {
    var l = document.querySelector('link[rel="icon"]'); var c = IKON[t]; if (!l || !c) return;
    if (!l.getAttribute("data-orig")) l.setAttribute("data-orig", l.getAttribute("href"));
    if (t === "morkt") { l.setAttribute("href", l.getAttribute("data-orig")); l.setAttribute("type", "image/svg+xml"); return; }
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="13" fill="' + c[0] + '"/><g transform="translate(6.4 6.4) scale(.8)">'
      + '<path d="M26.5 19.5C25 13 27.5 6.5 32 6.5S39 13 37.5 19.5Z M29.5 56L32 62.5L34.5 56Z" fill="' + c[1] + '"/>'
      + '<ellipse cx="11.5" cy="25" rx="8.2" ry="4.3" transform="rotate(-33 11.5 25)" fill="' + c[1] + '"/><ellipse cx="52.5" cy="25" rx="8.2" ry="4.3" transform="rotate(33 52.5 25)" fill="' + c[1] + '"/>'
      + '<ellipse cx="13.5" cy="50" rx="7.2" ry="3.9" transform="rotate(36 13.5 50)" fill="' + c[1] + '"/><ellipse cx="50.5" cy="50" rx="7.2" ry="3.9" transform="rotate(-36 50.5 50)" fill="' + c[1] + '"/>'
      + '<path d="M32 17L47.5 22.2V36C47.5 46 41.5 52.5 32 57.5C22.5 52.5 16.5 46 16.5 36V22.2Z" fill="' + c[1] + '" stroke="' + c[0] + '" stroke-width="2.4" stroke-linejoin="round"/>'
      + '<polygon points="32.00,44.10 25.42,40.30 25.42,32.70 32.00,28.90 38.58,32.70 38.58,40.30" fill="' + c[2] + '"/></g></svg>';
    l.setAttribute("type", "image/svg+xml"); l.setAttribute("href", "data:image/svg+xml," + encodeURIComponent(svg));
  }

  function sattTema(t) {
    if (TEMAN.indexOf(t) < 0) t = "morkt";
    if (t === "morkt") root.removeAttribute("data-tema"); else root.setAttribute("data-tema", t);
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) { var bg = getComputedStyle(root).getPropertyValue("--bg").trim(); if (bg) m.setAttribute("content", bg); }
    visa("tema", t);
    ikon(t);
  }
  function sattTyp(y) {
    if (TYPER.indexOf(y) < 0) y = "standard";
    if (y === "standard") root.removeAttribute("data-typ"); else root.setAttribute("data-typ", y);
    visa("typ", y);
  }

  sattTema(lasa("sb_tema", "morkt"));
  sattTyp(lasa("sb_typ", "standard"));
  meny.addEventListener("change", function (e) {
    if (!e.target) return;
    if (e.target.name === "tema") { sattTema(e.target.value); spara("sb_tema", e.target.value); }
    if (e.target.name === "typ") { sattTyp(e.target.value); spara("sb_typ", e.target.value); }
  });
  /* Mobil: hamburgaren öppnar en panel med menyn och inställningarna. På dator gäller kugghjulet. */
  var topp = document.querySelector("header.topp");
  var ham = document.getElementById("ham");
  var mq = window.matchMedia("(max-width:600px)");
  function stang() {
    if (topp) topp.classList.remove("meny-open");
    if (ham) ham.setAttribute("aria-expanded", "false");
    meny.open = false;
  }
  if (ham && topp) {
    ham.addEventListener("click", function () {
      var oppen = !topp.classList.contains("meny-open");
      topp.classList.toggle("meny-open", oppen);
      ham.setAttribute("aria-expanded", oppen ? "true" : "false");
      meny.open = oppen;
    });
    topp.addEventListener("click", function (e) {
      var a = e.target.closest ? e.target.closest("a") : null;
      if (a && mq.matches) stang();
    });
    var byt = function () { if (!mq.matches) stang(); };
    if (mq.addEventListener) mq.addEventListener("change", byt); else if (mq.addListener) mq.addListener(byt);
  }
  document.addEventListener("click", function (e) {
    if (mq.matches && topp) {
      if (topp.classList.contains("meny-open") && !topp.contains(e.target)) stang();
      return;
    }
    if (meny.open && !meny.contains(e.target)) meny.open = false;
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    if (mq.matches && topp && topp.classList.contains("meny-open")) { stang(); if (ham) ham.focus(); return; }
    if (meny.open) { meny.open = false; var s = meny.querySelector("summary"); if (s) s.focus(); }
  });
})();
