/* Kugghjulet: välj utseende (mörkt, ljust, retro, svart-vitt, text-TV). Valet sparas bara i den egna webbläsaren. */
(function () {
  var TEMAN = ["morkt", "ljust", "retro", "svartvit", "texttv"];
  var root = document.documentElement;
  var meny = document.getElementById("instal");
  if (!meny) return;

  function lasa() { try { return localStorage.getItem("sb_tema") || "morkt"; } catch (e) { return "morkt"; } }
  function spara(t) { try { localStorage.setItem("sb_tema", t); } catch (e) {} }

  function satt(t) {
    if (TEMAN.indexOf(t) < 0) t = "morkt";
    if (t === "morkt") root.removeAttribute("data-tema"); else root.setAttribute("data-tema", t);
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) { var bg = getComputedStyle(root).getPropertyValue("--bg").trim(); if (bg) m.setAttribute("content", bg); }
    var r = meny.querySelector('input[name="tema"][value="' + t + '"]');
    if (r) r.checked = true;
  }

  satt(lasa());
  meny.addEventListener("change", function (e) {
    if (e.target && e.target.name === "tema") { satt(e.target.value); spara(e.target.value); }
  });
  document.addEventListener("click", function (e) { if (meny.open && !meny.contains(e.target)) meny.open = false; });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && meny.open) { meny.open = false; var s = meny.querySelector("summary"); if (s) s.focus(); }
  });
})();
