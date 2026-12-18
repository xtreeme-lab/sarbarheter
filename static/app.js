(function () {
  "use strict";
  var ROOT = document.documentElement.getAttribute("data-root") || "";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  function lagra(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function hamta(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }

  /* ---------- Zoom ---------- */
  var zoom = $("#zoom"), zk = $("#zoom-kort"), sistaFokus = null;
  function stang() { if (zoom) { zoom.classList.remove("on"); zk.innerHTML = ""; if (sistaFokus) sistaFokus.focus(); } }
  if (zoom) {
    document.addEventListener("click", function (e) {
      if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
      var a = e.target.closest && e.target.closest("a.mini-kort");
      if (!a) return;
      e.preventDefault();
      sistaFokus = a;
      zk.innerHTML = '<div class="kort"><div class="k-wait">Laddar …</div></div>';
      zoom.classList.add("on");
      fetch(a.getAttribute("href")).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (t) {
        var d = new DOMParser().parseFromString(t, "text/html").querySelector(".kort");
        if (!d) throw 0;
        zk.innerHTML = ""; zk.appendChild(document.importNode(d, true));
      }).catch(function () { location.href = a.getAttribute("href"); });
    });
    zoom.addEventListener("click", function (e) { if (e.target === zoom || e.target.classList.contains("stang")) stang(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") stang(); });
  }

  /* ---------- Mitt företag ---------- */
  var boxar = $$(".mitt input[type=checkbox]");
  var val = {};
  function lasVal() {
    var h = (location.hash.match(/system=([^&]*)/) || [])[1];
    var lista = h !== undefined ? decodeURIComponent(h).split(",") : (hamta("sb_system") || "").split(",");
    lista.forEach(function (x) { if (x) val[x] = 1; });
  }
  function sparaVal() {
    var l = Object.keys(val);
    lagra("sb_system", l.join(","));
    if (history.replaceState && $(".mitt")) history.replaceState(null, "", location.pathname + location.search + (l.length ? "#system=" + l.join(",") : ""));
  }
  function beror(el) {
    var t = (el.getAttribute("data-tags") || "").split(" ");
    return t.some(function (x) { return x && val[x]; });
  }
  var ui = { niva: "alla", age: 30, ar: "", sort: "pub", q: "" };
  function laddaUi() { try { var u = JSON.parse(hamta("sb_ui") || "{}"); for (var k in u) if (k in ui) ui[k] = u[k]; } catch (e) {} }

  function tillampa() {
    var harVal = Object.keys(val).length > 0;
    document.body.classList.toggle("har-val", harVal);
    var lista = $("#lista"); if (!lista) { return; }
    var kort = $$("#lista .card");
    var synliga = 0, mina = 0;
    kort.forEach(function (c) {
      var b = beror(c); c.classList.toggle("beror", harVal && b); if (harVal && b) mina++;
      var ok = true, f = ui.niva;
      if (f === "mina") ok = harVal && b;
      else if (f === "utn") ok = c.dataset.utn === "1";
      else if (f === "ejutn") ok = c.dataset.utn === "0";
      else if (f === "ransom") ok = c.dataset.ransom === "1";
      else if (f === "ny") ok = c.dataset.ny === "1";
      else if (f !== "alla") ok = c.dataset.niva === f;
      if (ok && ui.age && +c.dataset.age > ui.age) ok = false;
      if (ok && ui.ar && c.dataset.year !== ui.ar) ok = false;
      if (ok && ui.q && c.dataset.search.indexOf(ui.q) < 0) ok = false;
      c.hidden = !ok; if (ok) synliga++;
    });
    var hero = $("#hero"); if (hero) hero.classList.toggle("beror", harVal && beror(hero));
    var nyckel = { pub: ["pub", 1], datum: ["kev", 1], cvss: ["cvss", 0], epss: ["epss", 0], niva: ["niva", -1] }[ui.sort];
    var sorterade = kort.slice().sort(function (a, b) {
      var x = a.dataset[nyckel[0]], y = b.dataset[nyckel[0]], r;
      if (nyckel[1] === 1) r = x < y ? -1 : x > y ? 1 : 0; else r = (+x) - (+y);
      if (nyckel[1] === -1) r = -r;
      return -r || (+a.dataset.niva) - (+b.dataset.niva);
    });
    sorterade.forEach(function (c) { lista.appendChild(c); });
    var antal = $("#antal"); if (antal) antal.textContent = synliga + " visas";
    var tomt = $("#tomt"); if (tomt) tomt.hidden = synliga > 0;
    var ma = $("#mitt-antal"); if (ma) ma.textContent = harVal ? "· " + Object.keys(val).length + " valda, " + mina + " berör er" : "";
    var sam = $("#mitt-sammanfattning");
    if (sam) sam.textContent = harVal ? (mina ? mina + " av sårbarheterna i listan berör era system. Välj filtret \"Berör mig\" för att bara se dem." : "Inga av sårbarheterna i listan berör era valda system just nu.") : "";
  }

  function synkaKnappar() {
    $$("[data-filter]").forEach(function (b) { b.classList.toggle("on", b.dataset.filter === ui.niva); });
    $$("[data-age]").forEach(function (b) { b.classList.toggle("on", +b.dataset.age === ui.age); });
    $$("[data-sort]").forEach(function (b) { b.classList.toggle("on", b.dataset.sort === ui.sort); });
    var ar = $("#ar"); if (ar) ar.value = ui.ar;
    var s = $("#sok"); if (s) s.value = ui.q;
  }
  function sparaUi() { lagra("sb_ui", JSON.stringify(ui)); }

  boxar.forEach(function (b) {
    b.addEventListener("change", function () {
      if (b.checked) val[b.value] = 1; else delete val[b.value];
      if (Object.keys(val).length && ui.niva === "alla") { ui.niva = "mina"; synkaKnappar(); sparaUi(); }
      if (!Object.keys(val).length && ui.niva === "mina") { ui.niva = "alla"; synkaKnappar(); sparaUi(); }
      sparaVal(); tillampa();
    });
  });
  var rensa = $("#mitt-rensa");
  if (rensa) rensa.addEventListener("click", function () {
    val = {}; boxar.forEach(function (b) { b.checked = false; });
    if (ui.niva === "mina") { ui.niva = "alla"; synkaKnappar(); sparaUi(); }
    sparaVal(); tillampa();
  });
  var dela = $("#mitt-dela");
  if (dela) dela.addEventListener("click", function () {
    var st = $("#mitt-status"), url = location.href;
    function ok() { st.textContent = "Länk kopierad"; setTimeout(function () { st.textContent = ""; }, 2500); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(ok, function () { st.textContent = url; });
    else st.textContent = url;
  });

  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button.chip");
    if (!b) return;
    if (b.dataset.filter) ui.niva = b.dataset.filter;
    else if (b.dataset.age) ui.age = +b.dataset.age;
    else if (b.dataset.sort) ui.sort = b.dataset.sort;
    else return;
    synkaKnappar(); sparaUi(); tillampa();
  });
  var ar = $("#ar"); if (ar) ar.addEventListener("change", function () { ui.ar = ar.value; sparaUi(); tillampa(); });
  var sok = $("#sok"); if (sok) sok.addEventListener("input", function () { ui.q = sok.value.trim().toLowerCase(); sparaUi(); tillampa(); });

  /* ---------- Start ---------- */
  lasVal(); laddaUi();
  boxar.forEach(function (b) { b.checked = !!val[b.value]; });
  if (Object.keys(val).length && boxar.length) { var d = $("#mitt-details"); if (d && location.hash.indexOf("system=") > 0) d.open = true; }
  synkaKnappar(); tillampa();

  /* ---------- Live-uppdatering av startsidan ---------- */
  var lista = $("#lista");
  if (lista) {
    var kontroll = $("#kontroll");
    var ny = function () {
      fetch(ROOT + "index.html?t=" + Date.now(), { cache: "no-store" }).then(function (r) { return r.text(); }).then(function (t) {
        var doc = new DOMParser().parseFromString(t, "text/html");
        var bytt = 0;
        $$("#lista .card").forEach(function (c) {
          var n = doc.getElementById(c.id);
          if (n && n.dataset.sig !== c.dataset.sig) {
            var h = c.hidden; var nn = document.importNode(n, true); nn.hidden = h;
            c.replaceWith(nn); nn.classList.add("flash"); bytt++;
          }
        });
        var nyaIds = $$(".card", doc).filter(function (n) { return !document.getElementById(n.id); }).length;
        if (kontroll) kontroll.textContent = " · kontrollerad " + new Date().toLocaleTimeString("sv-SE", { hour: "2-digit", minute: "2-digit" }) + (nyaIds ? " · " + nyaIds + " nya, ladda om sidan" : "");
        if (bytt) tillampa();
      }).catch(function () {});
    };
    setInterval(function () { if (!document.hidden) ny(); }, 300000);
  }
})();
