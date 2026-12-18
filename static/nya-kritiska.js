/* Sidan "Alla nya kritiska": hämtar kritiska.json och visar posterna som tabell (dator) eller kompakt lista (mobil). */
(function () {
  "use strict";
  var rot = (document.getElementById("nk") || {}).getAttribute ? document.getElementById("nk").getAttribute("data-rot") : "";
  var $ = function (s) { return document.querySelector(s); };
  var MAN = ["jan", "feb", "mar", "apr", "maj", "jun", "jul", "aug", "sep", "okt", "nov", "dec"];
  var SIDA = 100, visa = SIDA, DATA = null;
  var val = {};
  (function () {
    var h = (location.hash.match(/system=([^&]*)/) || [])[1], rad = h;
    if (rad === undefined) { try { rad = localStorage.getItem("sb_system") || ""; } catch (e) { rad = ""; } }
    rad.split(",").forEach(function (x) { if (!x) return; try { x = decodeURIComponent(x); } catch (e) {} if (x) val[x] = 1; });
  })();
  var antalVal = Object.keys(val).length;
  var par = new URLSearchParams(location.search);
  var sok = $("#nk-sok"), mina = $("#nk-mina"), nya = $("#nk-nya"), sortera = $("#nk-sortera");
  sok.value = par.get("q") || "";
  nya.checked = par.get("nya") === "1";
  if (!antalVal) { mina.disabled = true; $("#nk-mina-n").textContent = "(välj under Vilka system använder ni? på startsidan)"; }
  else $("#nk-mina-n").textContent = "(" + antalVal + " valda)";

  function datum(d) { var p = (d || "").split("-"); return p.length < 3 ? "" : (+p[2]) + " " + MAN[+p[1] - 1]; }
  function igar() {
    var t = new Date(); t.setHours(0, 0, 0, 0); t = new Date(t - 86400000);
    var pad = function (n) { return (n < 10 ? "0" : "") + n; };
    return t.getFullYear() + "-" + pad(t.getMonth() + 1) + "-" + pad(t.getDate());
  }
  function namn(a) {
    var l = (a.l || "").trim(), p = (a.p || "").trim();
    if (p && l && (p.toLowerCase() === l.toLowerCase() || p.toLowerCase().indexOf(l.toLowerCase() + " ") === 0)) return p;
    if (p && l && l.toLowerCase().indexOf(p.toLowerCase()) === 0) return l;
    return (l + " " + p).trim() || a.c;
  }
  function ritaRad(a) {
    var l = document.createElement("a"); l.className = "nk-rad"; l.target = "_blank"; l.rel = "noopener noreferrer";
    l.href = "https://nvd.nist.gov/vuln/detail/" + encodeURIComponent(a.c);
    function sp(k, t) { var s = document.createElement("span"); s.className = k; s.textContent = t; l.appendChild(s); return s; }
    sp("nk-s", a.s != null ? Number(a.s).toFixed(1) : "–");
    var b = document.createElement("b"); b.className = "nk-p"; b.textContent = namn(a); l.appendChild(b);
    sp("nk-d", datum(a.d)); sp("nk-c", a.c); sp("nk-t", a.n || "");
    return l;
  }
  function rita() {
    if (!DATA) return;
    var q = sok.value.trim().toLowerCase(), lim = igar();
    var tr = DATA.filter(function (a) {
      if (nya.checked && a.d < lim) return false;
      if (mina.checked) { var lev = (a.l || "").toLowerCase(); if (!((a.t || []).some(function (t) { return val[t]; }) || (lev && val["v:" + lev]))) return false; }
      if (q && ((a.c + " " + a.l + " " + a.p + " " + a.n).toLowerCase().indexOf(q) < 0)) return false;
      return true;
    });
    var s = sortera.value;
    tr.sort(function (x, y) {
      if (s === "s") return (y.s || 0) - (x.s || 0) || (x.d < y.d ? 1 : -1);
      if (s === "p") return namn(x).localeCompare(namn(y), "sv") || (x.d < y.d ? 1 : -1);
      return x.d < y.d ? 1 : x.d > y.d ? -1 : (y.s || 0) - (x.s || 0);
    });
    $("#nk-antal").textContent = tr.length + " av " + DATA.length + " nya kritiska (de senaste 14 dagarna)" + (tr.length > visa ? ", visar " + visa : "");
    var rader = $("#nk-rader"); rader.textContent = "";
    var frag = document.createDocumentFragment();
    tr.slice(0, visa).forEach(function (a) { frag.appendChild(ritaRad(a)); });
    rader.appendChild(frag);
    if (!tr.length) { var p = document.createElement("p"); p.className = "liten"; p.textContent = "Inga träffar."; rader.appendChild(p); }
    $("#nk-mer").hidden = tr.length <= visa;
  }
  [sok, mina, nya, sortera].forEach(function (e) { e.addEventListener("input", function () { visa = SIDA; rita(); }); e.addEventListener("change", function () { visa = SIDA; rita(); }); });
  $("#nk-mer").addEventListener("click", function () { visa += SIDA; rita(); });
  fetch(rot + "kritiska.json").then(function (r) { return r.json(); }).then(function (j) { DATA = j; rita(); })
    .catch(function () { $("#nk-antal").textContent = "Kunde inte ladda listan just nu. Försök igen om en stund."; });
})();
