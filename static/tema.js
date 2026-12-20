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

  function sattTema(t) {
    if (TEMAN.indexOf(t) < 0) t = "morkt";
    if (t === "morkt") root.removeAttribute("data-tema"); else root.setAttribute("data-tema", t);
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) { var bg = getComputedStyle(root).getPropertyValue("--bg").trim(); if (bg) m.setAttribute("content", bg); }
    visa("tema", t);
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
  document.addEventListener("click", function (e) { if (meny.open && !meny.contains(e.target)) meny.open = false; });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && meny.open) { meny.open = false; var s = meny.querySelector("summary"); if (s) s.focus(); }
  });
})();
