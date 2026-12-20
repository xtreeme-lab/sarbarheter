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

  /* ---------- Ert företag ---------- */
  var val = {};
  var SYS = { cat: {}, lev: [] };
  try { var sd = $("#sys-data"); if (sd) SYS = JSON.parse(sd.textContent); } catch (e) {}
  var levNamn = {}; (SYS.lev || []).forEach(function (n) { levNamn[n.toLowerCase()] = n; });
  function snyggtNamn(id) {
    if (id.indexOf("v:") === 0) { var l = id.slice(2); return levNamn[l] || l; }
    return (SYS.cat[id] || id).split(" (")[0];
  }
  function lasVal() {
    var h = (location.hash.match(/system=([^&]*)/) || [])[1];
    var rad = h !== undefined ? h : (hamta("sb_system") || "");
    rad.split(",").forEach(function (x) { if (!x) return; try { x = decodeURIComponent(x); } catch (e) {} if (x) val[x] = 1; });
  }
  function sparaVal() {
    if (window.__vbRita) window.__vbRita();
    var l = Object.keys(val).map(encodeURIComponent).join(",");
    lagra("sb_system", l);
    if (history.replaceState && $(".mitt")) history.replaceState(null, "", location.pathname + location.search + (l ? "#system=" + l : ""));
  }
  function beror(el) {
    var t = (el.getAttribute("data-tags") || "").split(" ");
    if (t.some(function (x) { return x && val[x]; })) return true;
    var lev = el.getAttribute("data-lev"); return !!(lev && val["v:" + lev]);
  }
  /* Den senaste sårbarheten är uppfälld från start. På mobil är "Vad ska jag göra?" hopfälld (tar annars för stor plats) */
  var MOBIL = window.matchMedia && window.matchMedia("(max-width: 700px)").matches;
  if (MOBIL) $$("#lista details.rek[open], #lista details.post[open], .fot-info[open]").forEach(function (d) { d.open = false; });
  /* Mobil: bara en sårbarhet uppfälld åt gången (öppnar man en ny fälls den förra ihop) */
  document.addEventListener("toggle", function (e) {
    var d = e.target;
    if (!MOBIL || !d.matches || !d.matches("#lista details.post") || !d.open) return;
    $$("#lista details.post[open]").forEach(function (o) { if (o !== d) o.open = false; });
  }, true);
  var expanderad = {};
  var ui = { niva: "alla", age: 30, ar: "", sort: "utn", q: "" };
  function laddaUi() {
    try {
      var u = JSON.parse(hamta("sb_ui") || "{}");
      /* v3: standardsorteringen är åter "nyast CVE". Tidigare sparade sorteringsval kasseras en gång. */
      if (u.v !== 4) delete u.sort;
      for (var k in u) if (k in ui) ui[k] = u[k];
    } catch (e) {}
  }

  function grupp(d) {
    var t = new Date(); var idag = new Date(t.getFullYear(), t.getMonth(), t.getDate());
    var p = (d || "").split("-"); if (p.length < 3) return "Äldre";
    var dagar = Math.round((idag - new Date(+p[0], +p[1] - 1, +p[2])) / 86400000);
    return dagar <= 0 ? "Idag" : dagar === 1 ? "Igår" : dagar <= 7 ? "Senaste veckan" : dagar <= 31 ? "Senaste månaden" : "Äldre";
  }

  /* Provversion: ?prov=nytt lägger det som tillagts i CISA:s lista de senaste dagarna överst i en egen grupp. Påverkar bara den som öppnar adressen. */
  var PROV = /[?&]prov=nytt(&|$)/.test(location.search), NYTT_DAGAR = 3;
  function rang(c) { return c.dataset.utn !== "1" ? 2 : (PROV && dagarSedan(c.dataset.kev) <= NYTT_DAGAR ? 0 : 1); }
  var forstaVisningKlar = false;   // det första kortet fälls bara upp automatiskt vid första visningen, inte varje gång listan ändras
  function tillampa() {
    var harVal = Object.keys(val).length > 0;
    document.body.classList.toggle("har-val", harVal);
    if (ui.niva === "mina" && !harVal) { ui.niva = "alla"; synkaKnappar(); sparaUi(); }   // "Era system" kräver att något är valt
    var lista = $("#lista"); if (!lista) { return; }
    var kort = $$("#lista .card");
    var synliga = 0, mina = 0;
    kort.forEach(function (c) {
      var b = beror(c); c.classList.toggle("beror", harVal && b); if (harVal && b) mina++;
      var ok = true, f = ui.niva;
      if (f === "mina") ok = harVal && b;
      else if (f === "idag") ok = c.dataset.utn === "1" && +c.dataset.age <= 1;
      else if (f === "krithog") ok = c.dataset.utn === "1" && +c.dataset.niva <= 2;
      else if (f === "utn") ok = c.dataset.utn === "1";
      else if (f === "ejutn") ok = c.dataset.utn === "0";
      else if (f === "nykrit") ok = c.dataset.utn === "0" && +c.dataset.age <= 1;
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
      if (ui.sort === "utn") {
        /* två grupper. Utnyttjade: högst risknivå först, därefter senast tillagda i CISA:s lista. Nya kritiska: nyast först, därefter högst EPSS. */
        var ra = rang(a), rb = rang(b);
        if (ra !== rb) return ra - rb;
        if (ra < 2) {
          if (a.dataset.niva !== b.dataset.niva) return (+a.dataset.niva) - (+b.dataset.niva);
          if (a.dataset.kev !== b.dataset.kev) return a.dataset.kev < b.dataset.kev ? 1 : -1;
          return a.dataset.pub < b.dataset.pub ? 1 : a.dataset.pub > b.dataset.pub ? -1 : 0;
        }
        if (a.dataset.pub !== b.dataset.pub) return a.dataset.pub < b.dataset.pub ? 1 : -1;
        return (+b.dataset.epss) - (+a.dataset.epss);
      }
      var x = a.dataset[nyckel[0]], y = b.dataset[nyckel[0]], r;
      if (nyckel[1] === 1) r = x < y ? -1 : x > y ? 1 : 0; else r = (+x) - (+y);
      if (nyckel[1] === -1) r = -r;
      return -r || (+a.dataset.niva) - (+b.dataset.niva);
    });
    /* Datumet på kortet ska vara det som sorteringen går på: för utnyttjade i gruppen "Utnyttjas just nu" är det dagen då de lades till i CISA:s lista, annars publiceringsdagen */
    kort.forEach(function (c) {
      var s = c.querySelector(".r-dat"); if (!s) return;
      var kevDat = ui.sort === "utn" && c.dataset.utn === "1" && s.dataset.kev;
      s.textContent = kevDat ? s.dataset.kev : s.dataset.pub;
      s.title = kevDat ? "Tillagd i CISA:s lista" : "CVE publicerad";
    });
    $$("#lista .dag").forEach(function (h) { h.remove(); });
    sorterade.forEach(function (c) { lista.appendChild(c); c.classList.remove("senast"); });
    var datumnyckel = ui.sort === "pub" ? "pub" : ui.sort === "datum" ? "kev" : null;
    var utnSort = ui.sort === "utn";
    var KAP = MOBIL ? 3 : 5, antalGrupp = {}, tionde = {}, taken = {};
    var filtrerar = !!(ui.q || ui.ar || ui.niva !== "alla");
    $$("#lista .visa-fler").forEach(function (x) { x.remove(); });
    kort.forEach(function (c) { c.classList.remove("kapad"); });
    var forsta = true, sistaGrupp = "";
    sorterade.forEach(function (c) {
      if (c.hidden) return;
      if (utnSort) {
        if (forsta) { c.classList.add("senast"); var d2 = c.querySelector(".post"); if (d2 && !c.dataset.sett) { if (!forstaVisningKlar) d2.open = !MOBIL; c.dataset.sett = "1"; } }
        var gk = ["nytt", "utn", "ej"][rang(c)];
        var g2 = gk === "nytt" ? "Nytt i CISA:s lista, senaste " + NYTT_DAGAR + " dagarna" : gk === "utn" ? (PROV ? "Utnyttjas sedan tidigare" : "Utnyttjas just nu") : "Nya kritiska, ej bekräftat utnyttjade";
        if (g2 !== sistaGrupp) { var h2 = document.createElement("h3"); h2.className = "dag"; h2.textContent = g2;
          var nt = document.createElement("span"); nt.className = "dag-not";
          nt.textContent = gk === "nytt" ? " · högst risknivå först (datum = tillagd)" : gk === "utn" ? " · högst risknivå först, därefter senast tillagda i CISA:s lista (datum = tillagd)" : " · nyast först (datum = publicerad)";
          h2.appendChild(nt); lista.insertBefore(h2, c); sistaGrupp = g2; }
        var tak = gk === "nytt" ? (MOBIL ? 5 : 8) : KAP;
        taken[gk] = tak;
        antalGrupp[gk] = (antalGrupp[gk] || 0) + 1;
        if (antalGrupp[gk] === tak) tionde[gk] = c;
        if (!filtrerar && antalGrupp[gk] > tak && !expanderad[gk]) c.classList.add("kapad");
      }
      if (datumnyckel) {
        if (forsta) { c.classList.add("senast"); var dd = c.querySelector(".post"); if (dd && !c.dataset.sett) { if (!forstaVisningKlar) dd.open = !MOBIL; c.dataset.sett = "1"; } }
        var g = grupp(c.dataset[datumnyckel]);
        if (g !== sistaGrupp) { var h = document.createElement("h3"); h.className = "dag"; h.textContent = g; lista.insertBefore(h, c); sistaGrupp = g; }
      }
      forsta = false;
    });
    if (utnSort && !filtrerar) {
      [["nytt", "nya utnyttjade"], ["utn", PROV ? "tidigare utnyttjade" : "utnyttjade"], ["ej", "nya kritiska"]].forEach(function (g) {
        var n = (antalGrupp[g[0]] || 0) - (taken[g[0]] || KAP);
        if (n > 0 && !expanderad[g[0]] && tionde[g[0]]) {
          var bt = document.createElement("button"); bt.type = "button"; bt.className = "chip visa-fler";
          bt.textContent = "Visa fler " + g[1] + " (" + n + " till)";
          bt.addEventListener("click", function () { expanderad[g[0]] = true; tillampa(); });
          lista.insertBefore(bt, tionde[g[0]].nextSibling);
        }
      });
    }
    var tb = $("#t-beror"); if (tb) { tb.hidden = !harVal; var tn = $("#t-beror-n"); if (tn) tn.textContent = mina; }
    var antal = $("#antal"); if (antal) antal.textContent = synliga + " visas";
    aktivaFilter();
    var tomt = $("#tomt"); if (tomt) tomt.hidden = synliga > 0;
    var ma = $("#mitt-antal"); if (ma) ma.textContent = harVal ? "· " + Object.keys(val).length + " valda, " + mina + " berör er" : "";
    arkLank();
    mittSammanfattning($("#mitt-sammanfattning"), harVal, kort, mina);
  }

  /* Sammanfattning för valda system: antal, "Gör detta först" (högst tre) och vad som hänt de senaste 30 dagarna.
     Räknar bara på sårbarheterna som finns i listan (utnyttjade senaste 90 dagarna, nya kritiska senaste 14 dagarna). */
  function dagarSedan(d) {
    var p = (d || "").split("-"); if (p.length < 3) return 9999;
    var t = new Date(); var idag = new Date(t.getFullYear(), t.getMonth(), t.getDate());
    return Math.round((idag - new Date(+p[0], +p[1] - 1, +p[2])) / 86400000);
  }
  function pl(n, en, flera) { return n + " " + (n === 1 ? en : flera); }
  function el(tag, text, cls) { var e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; }
  /* Kopiera lägesbild: en kort svensk text om det som berör de valda systemen, att klistra in i mejl eller Teams. */
  function lagesbildText(mina_kort) {
    var d = new Date(), z = function (n) { return (n < 10 ? "0" : "") + n; };
    var dag = d.getFullYear() + "-" + z(d.getMonth() + 1) + "-" + z(d.getDate());
    var namn = Object.keys(val).map(snyggtNamn).join(", ");
    var utn = mina_kort.filter(function (c) { return c.dataset.utn === "1" && (c.dataset.niva === "1" || c.dataset.niva === "2"); });
    utn.sort(function (a, b) {
      if (a.dataset.niva !== b.dataset.niva) return (+a.dataset.niva) - (+b.dataset.niva);
      return a.dataset.kev < b.dataset.kev ? 1 : a.dataset.kev > b.dataset.kev ? -1 : 0;
    });
    var krit = utn.filter(function (c) { return c.dataset.niva === "1"; }).length;
    var rader = ["Lägesbild från Sårbarheter.se, " + dag, "Gäller de valda systemen: " + namn, ""];
    if (!utn.length) {
      rader.push("Just nu finns inga kritiska eller höga, bekräftat utnyttjade sårbarheter i vår lista som berör dem.");
    } else {
      rader.push(pl(utn.length, "kritisk eller hög sårbarhet", "kritiska eller höga sårbarheter") + " som bekräftats utnyttjade berör era system (" + krit + " av dem kritiska).");
      rader.push("Ta tag i dem i den här ordningen:");
      utn.slice(0, 10).forEach(function (c, i) {
        var t = c.querySelector(".r-titel"), n = c.querySelector(".r-niva");
        rader.push((i + 1) + ". " + (t ? t.textContent.replace(/\s+/g, " ").trim() : c.id.slice(2)) + " (" + c.id.slice(2) + "), " +
          (n ? n.textContent.trim().toLowerCase() : "") + (c.dataset.ransom === "1" ? ", används av ransomware" : ""));
      });
      if (utn.length > 10) rader.push("… och " + (utn.length - 10) + " till.");
      rader.push("", "Åtgärd: installera tillverkarens uppdatering eller följ deras råd. Är det inte möjligt direkt, begränsa åtkomsten tills det går.");
    }
    rader.push("", "Källa: CISA:s lista över utnyttjade sårbarheter, via " + location.origin + "/. Bedömningen är en vägledning och ersätter inte egen riskanalys.");
    return rader.join("\n");
  }
  function kopieraText(t, klar) {
    function reserv() {
      var ta = document.createElement("textarea"); ta.value = t; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select(); var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      document.body.removeChild(ta); klar(ok);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(function () { klar(true); }, reserv);
    else reserv();
  }
  function lagesbildKnapp(sam, mina_kort) {
    var rad = el("div", "", "lagesbild"), kn = el("button", "Kopiera lägesbild", "lb-knapp"), st = el("span", "", "lb-status");
    kn.type = "button"; st.setAttribute("aria-live", "polite");
    kn.title = "Kopierar en kort sammanfattning på svenska för era valda system, att klistra in i mejl eller Teams";
    kn.addEventListener("click", function () {
      kopieraText(lagesbildText(mina_kort), function (ok) { st.textContent = ok ? "Kopierat" : "Kunde inte kopiera, markera och kopiera manuellt"; setTimeout(function () { st.textContent = ""; }, 3500); });
    });
    var rp = el("button", "Skapa rapport", "lb-knapp lb-rapport");
    rp.type = "button";
    rp.title = "Öppnar en rapport för era valda system som ni kan skriva ut eller spara som PDF";
    rp.addEventListener("click", function () { visaRapport(mina_kort); });
    rad.appendChild(kn); rad.appendChild(rp); rad.appendChild(st); sam.appendChild(rad);
  }

  /* Rapport: en utskriftsvänlig sida med det som berör de valda systemen. Byggs i webbläsaren, inget skickas någonstans. */
  function rapportSortera(kort) {
    return kort.slice().sort(function (a, b) {
      if (a.dataset.utn !== b.dataset.utn) return +b.dataset.utn - +a.dataset.utn;
      if (a.dataset.niva !== b.dataset.niva) return (+a.dataset.niva) - (+b.dataset.niva);
      var da = a.dataset.utn === "1" ? a.dataset.kev : a.dataset.pub, db = b.dataset.utn === "1" ? b.dataset.kev : b.dataset.pub;
      return da < db ? 1 : da > db ? -1 : 0;
    });
  }
  function stangRapport() {
    var r = document.getElementById("rapport"); if (r) r.parentNode.removeChild(r);
    document.body.classList.remove("rapport-oppen");
    document.removeEventListener("keydown", rapportTangent);
    if (rapportTillbaka && rapportTillbaka.focus) rapportTillbaka.focus();
  }
  var rapportTillbaka = null;
  function rapportTangent(e) { if (e.key === "Escape") stangRapport(); }
  function visaRapport(mina_kort) {
    var gammal = document.getElementById("rapport"); if (gammal) gammal.parentNode.removeChild(gammal);
    rapportTillbaka = document.activeElement;
    var MAXP = 40, lista = rapportSortera(mina_kort), z = function (n) { return (n < 10 ? "0" : "") + n; };
    var nu = new Date(), dag = nu.getFullYear() + "-" + z(nu.getMonth() + 1) + "-" + z(nu.getDate());
    var gen = document.querySelector('meta[name="generated"]'); var uppd = gen ? gen.getAttribute("content").slice(0, 16).replace("T", " ") : "";
    var system = Object.keys(val).map(snyggtNamn);
    var utn = lista.filter(function (c) { return c.dataset.utn === "1"; });
    var krit = utn.filter(function (c) { return c.dataset.niva === "1"; }).length;
    var ransom = utn.filter(function (c) { return c.dataset.ransom === "1"; }).length;

    var r = el("div", "", "rapport"); r.id = "rapport"; r.setAttribute("role", "dialog"); r.setAttribute("aria-modal", "true"); r.setAttribute("aria-label", "Rapport");
    var vt = el("div", "", "rapport-verktyg");
    var skriv = el("button", "Skriv ut eller spara som PDF", "rapport-knapp primar"); skriv.type = "button";
    skriv.addEventListener("click", function () { window.print(); });
    var stang = el("button", "Stäng", "rapport-knapp"); stang.type = "button"; stang.addEventListener("click", stangRapport);
    vt.appendChild(skriv); vt.appendChild(stang); vt.appendChild(el("span", "Tips: välj \"Spara som PDF\" som skrivare.", "rapport-tips"));
    r.appendChild(vt);

    var s = el("article", "", "rapport-sida");
    s.appendChild(el("p", "Sårbarheter.se", "rapport-lbl"));
    s.appendChild(el("h1", "Rapport om sårbarheter för era system"));
    s.appendChild(el("p", "Skapad " + dag + (uppd ? ". Uppgifterna uppdaterades " + uppd + "." : "."), "rapport-meta"));
    var sh = el("h2", "System som rapporten gäller"); s.appendChild(sh);
    s.appendChild(el("p", system.length ? system.join(", ") : "Inga system valda."));

    s.appendChild(el("h2", "Sammanfattning"));
    if (!lista.length) {
      s.appendChild(el("p", "Just nu finns inga sårbarheter i vår lista som berör de valda systemen."));
    } else {
      s.appendChild(el("p", pl(lista.length, "sårbarhet", "sårbarheter") + " i vår lista berör systemen. " + pl(utn.length, "är", "är") + " bekräftat utnyttjade av angripare" +
        (utn.length ? " (" + krit + " av dem kritiska" + (ransom ? ", " + ransom + " används av ransomware-grupper" : "") + ")" : "") + ". " +
        (lista.length - utn.length) + " är nya kritiska som ännu inte bekräftats utnyttjade."));
      s.appendChild(el("h2", "Det här gör ni först"));
      var steg = el("ol");
      [ "Åtgärda det som är bekräftat utnyttjat och nåbart från internet först. Installera tillverkarens uppdatering eller följ tillverkarens råd.",
        "Kan ni inte uppdatera direkt: begränsa åtkomsten från internet, stäng av berörd funktion eller ta bort systemet från nätet tills det går.",
        "Kontrollera efteråt att versionen är uppdaterad och titta i loggarna efter ovanliga inloggningar. Hör av er till er IT-leverantör om ni misstänker intrång.",
        "Gå därefter igenom de nya kritiska sårbarheterna och planera uppdatering."
      ].forEach(function (t) { steg.appendChild(el("li", t)); });
      s.appendChild(steg);

      s.appendChild(el("h2", "Sårbarheter, i föreslagen ordning"));
      lista.slice(0, MAXP).forEach(function (c, i) {
        var cve = c.id.slice(2), t = c.querySelector(".r-titel"), n = c.querySelector(".r-niva"), sc = c.querySelector(".r-cvss"), ep = c.querySelector(".r-epss");
        var d = c.querySelector(".desc"), rek = c.querySelectorAll(".rek ol li");
        var post = el("section", "", "rapport-post");
        var h = el("h3", (i + 1) + ". " + (t ? t.textContent.replace(/\s+/g, " ").trim() : cve)); post.appendChild(h);
        var m = [cve, n ? n.textContent.trim() : "", c.dataset.utn === "1" ? "Utnyttjas redan" : "Ej bekräftat utnyttjad"];
        if (c.dataset.ransom === "1") m.push("Används av ransomware");
        if (sc) m.push("CVSS " + sc.textContent.trim());
        if (ep) m.push("EPSS " + ep.textContent.replace("EPSS", "").trim());
        var dd = c.dataset.utn === "1" ? c.dataset.kev : c.dataset.pub;
        if (dd) m.push((c.dataset.utn === "1" ? "Tillagd i CISA:s lista " : "Publicerad ") + dd);
        post.appendChild(el("p", m.join(" · "), "rapport-rad"));
        if (d) post.appendChild(el("p", d.textContent.replace(/\s+/g, " ").trim()));
        if (rek.length) {
          post.appendChild(el("p", "Så åtgärdar ni:", "rapport-rad"));
          var ul = el("ul"); for (var k = 0; k < rek.length; k++) ul.appendChild(el("li", rek[k].textContent.replace(/\s+/g, " ").trim()));
          post.appendChild(ul);
        }
        post.appendChild(el("p", location.origin + "/cve/" + cve + "/", "rapport-lank"));
        s.appendChild(post);
      });
      if (lista.length > MAXP) s.appendChild(el("p", "… och " + (lista.length - MAXP) + " till. Se alla på " + location.origin + "/ med era system valda."));
    }

    s.appendChild(el("h2", "Om rapporten"));
    s.appendChild(el("p", "Rapporten bygger på CISA:s lista över sårbarheter som bekräftats utnyttjade, NVD och FIRST EPSS, och är sammanställd automatiskt på " + location.host + ". " +
      "Matchningen mellan era system och sårbarheterna är förenklad och kan missa eller ta med fel poster. Rapporten är allmän vägledning och ersätter inte egen riskanalys eller tillverkarens anvisningar. Kontrollera alltid mot era faktiska versioner.", "rapport-sma"));
    r.appendChild(s);
    document.body.appendChild(r); document.body.classList.add("rapport-oppen");
    document.addEventListener("keydown", rapportTangent);
    skriv.focus();
  }
  function sorteraForst(mina_kort) {
    return mina_kort.slice().sort(function (a, b) {
      if (a.dataset.utn !== b.dataset.utn) return +b.dataset.utn - +a.dataset.utn;
      if (a.dataset.utn === "1") {
        if (a.dataset.niva !== b.dataset.niva) return (+a.dataset.niva) - (+b.dataset.niva);
        return a.dataset.kev < b.dataset.kev ? 1 : a.dataset.kev > b.dataset.kev ? -1 : 0;
      }
      return a.dataset.pub < b.dataset.pub ? 1 : a.dataset.pub > b.dataset.pub ? -1 : 0;
    }).slice(0, 3);
  }
  function mittSammanfattning(sam, harVal, kort, mina) {
    if (!sam) return;
    while (sam.firstChild) sam.removeChild(sam.firstChild);
    if (!harVal) return;
    var mina_kort = kort.filter(function (c) { return beror(c); });
    if (!mina) { sam.appendChild(el("p", "Inga av sårbarheterna i listan berör era valda system just nu.")); lagesbildKnapp(sam, mina_kort); return; }
    var utn = mina_kort.filter(function (c) { return c.dataset.utn === "1"; });
    var ej = mina_kort.filter(function (c) { return c.dataset.utn === "0"; });
    var krit = utn.filter(function (c) { return c.dataset.niva === "1"; }).length;
    var p1 = el("p");
    p1.appendChild(el("b", pl(mina, "sårbarhet", "sårbarheter")));
    p1.appendChild(document.createTextNode(" i listan berör era system: "));
    p1.appendChild(el("b", String(utn.length)));
    p1.appendChild(document.createTextNode(" utnyttjas redan" + (utn.length ? " (" + krit + " av dem kritiska)" : "") + " och "));
    p1.appendChild(el("b", String(ej.length)));
    p1.appendChild(document.createTextNode(" är nya kritiska som ännu inte bekräftats utnyttjade."));
    sam.appendChild(p1);

    /* Gör detta först: utnyttjade med högst nivå och senast tillagda, därefter nya kritiska */
    var forst = sorteraForst(mina_kort);
    sam.appendChild(el("h4", "Gör detta först", "mitt-rubrik"));
    sam.appendChild(el("p", "Föreslagen ordning att ta tag i dem: utnyttjade först, därefter högst risknivå, därefter senast tillagd. Klicka för att öppna posten.", "mitt-not"));
    var ol = el("ol", "", "mitt-forst");
    forst.forEach(function (c) {
      var li = el("li");
      var a = el("a", (c.querySelector(".r-titel") ? c.querySelector(".r-titel").textContent.replace(/\s+/g, " ").trim() : c.id.slice(2)));
      a.href = "#" + c.id;
      a.addEventListener("click", function (e) {
        e.preventDefault();
        ui.niva = "mina"; synkaKnappar(); sparaUi(); tillampa();
        var m = document.getElementById(c.id);
        if (m) { var d = m.querySelector(".post"); if (d) d.open = true; m.scrollIntoView({ behavior: "smooth", block: "start" }); }
      });
      li.appendChild(a);
      var niv = c.querySelector(".r-niva");
      var dd = c.dataset.utn === "1" ? c.dataset.kev : c.dataset.pub;
      var dm = (dd || "").split("-"), MN = ["jan", "feb", "mar", "apr", "maj", "jun", "jul", "aug", "sep", "okt", "nov", "dec"];
      var dtxt = dm.length === 3 ? (c.dataset.utn === "1" ? "tillagd i CISA:s lista " : "publicerad ") + (+dm[2]) + " " + MN[+dm[1] - 1] : "";
      var tx = " · " + c.id.slice(2) + " · " + (niv ? niv.textContent.trim().toLowerCase() : "") + (c.dataset.utn === "1" ? ", utnyttjas redan" : ", ej bekräftat utnyttjad") + (dtxt ? ", " + dtxt : "");
      li.appendChild(el("span", tx, "mitt-forst-not"));
      ol.appendChild(li);
    });
    sam.appendChild(ol);

    /* Det som hänt de senaste 30 dagarna */
    var nya = mina_kort.filter(function (c) { return dagarSedan(c.dataset.pub) <= 30; }).length;
    var blev = utn.filter(function (c) { return dagarSedan(c.dataset.kev) <= 30; }).length;
    var epss = mina_kort.filter(function (c) { return +c.dataset.epsd >= 10; }).length;
    sam.appendChild(el("h4", "Det som hänt för era system, senaste 30 dagarna", "mitt-rubrik"));
    var u = el("ul", "", "mitt-hant");
    u.appendChild(el("li", pl(nya, "ny sårbarhet", "nya sårbarheter") + " publicerad" + (nya === 1 ? "" : "e")));
    u.appendChild(el("li", pl(blev, "har", "har") + " lagts till i CISA:s lista över utnyttjade"));
    u.appendChild(el("li", pl(epss, "har", "har") + " fått tydligt högre EPSS senaste veckan (minst 10 procentenheter)"));
    sam.appendChild(u);
    sam.appendChild(el("p", "Välj filtret \"Era system\" för att se alla.", "mitt-not"));
    lagesbildKnapp(sam, mina_kort);
  }

  /* Länk till sidan med alla nya kritiska när man söker: de flesta av dem visas inte i listan här */
  function arkLank() {
    var p = $("#ark-lank"); if (!p) return;
    p.hidden = !ui.q;
    var a = p.querySelector("a"); if (a) a.href = ROOT + "nya-kritiska/" + (ui.q ? "?q=" + encodeURIComponent(ui.q) : "");
  }
  /* Rad med valda filter, var och en med × för att ta bort, och en knapp som rensar allt */
  var NIVA_TXT = { mina: "Era system", "1": "Kritisk", "2": "Hög", "3": "Medel", "4": "Lägre", utn: "Utnyttjas", ejutn: "Ej bekräftat utnyttjade",
                   ransom: "Ransomware", ny: "Nya (7 d)", idag: "Nya utnyttjade sedan igår", krithog: "Kritiska eller höga", nykrit: "Nya kritiska sedan igår" };
  var SORT_TXT = { pub: "Nyast CVE", datum: "Senast i CISA:s lista", niva: "Risknivå", cvss: "CVSS", epss: "EPSS" };
  function aktivaFilter() {
    var rad = $("#aktiva"); if (!rad) return;
    while (rad.firstChild) rad.removeChild(rad.firstChild);
    var lista = [];
    if (ui.niva !== "alla") lista.push(["Visar: " + (NIVA_TXT[ui.niva] || ui.niva), function () { ui.niva = "alla"; }]);
    if (ui.q) lista.push(["Sökning: " + ui.q, function () { ui.q = ""; }]);
    if (ui.ar) lista.push(["CVE-år: " + ui.ar, function () { ui.ar = ""; }]);
    if (ui.age !== 30) lista.push(["Period: " + ui.age + " dagar", function () { ui.age = 30; }]);
    if (ui.sort !== "utn") lista.push(["Sorterat efter: " + (SORT_TXT[ui.sort] || ui.sort), function () { ui.sort = "utn"; }]);
    rad.hidden = lista.length === 0;
    if (!lista.length) return;
    lista.forEach(function (f) {
      var b = el("button", f[0] + " ×", "aktiv-chip"); b.type = "button"; b.setAttribute("aria-label", "Ta bort filter: " + f[0]);
      b.addEventListener("click", function () { f[1](); synkaKnappar(); sparaUi(); tillampa(); });
      rad.appendChild(b);
    });
    var r = el("button", "Rensa filter", "aktiv-rensa"); r.type = "button";
    r.addEventListener("click", function () { ui.niva = "alla"; ui.q = ""; ui.ar = ""; ui.age = 30; ui.sort = "utn"; synkaKnappar(); sparaUi(); tillampa(); });
    rad.appendChild(r);
  }

  function synkaKnappar() {
    $$("[data-filter]").forEach(function (b) { b.classList.toggle("on", b.dataset.filter === ui.niva); });
    $$("[data-age]").forEach(function (b) { b.classList.toggle("on", +b.dataset.age === ui.age); });
    $$("[data-sort]").forEach(function (b) { b.classList.toggle("on", b.dataset.sort === ui.sort); });
    var ar = $("#ar"); if (ar) ar.value = ui.ar;
    var s = $("#sok"); if (s) s.value = ui.q;
  }

  function sparaUi() { lagra("sb_ui", JSON.stringify(Object.assign({ v: 4 }, ui))); }

  function boxar() { return $$(".mitt input[type=checkbox]"); }
  function ritaValda() {
    var c = $("#valda"); if (!c) return;
    c.textContent = "";
    var ids = Object.keys(val);
    var sd = $("#mitt-sammandrag");
    if (sd) sd.textContent = ids.length
      ? "Era system: " + ids.slice(0, 3).map(snyggtNamn).join(", ") + (ids.length > 3 ? " +" + (ids.length - 3) : "")
      : "Välj era system för att se det som berör er";
    if (!ids.length) return;
    var l = document.createElement("span"); l.className = "lbl"; l.textContent = "Era system:"; c.appendChild(l);
    ids.forEach(function (id) {
      var b = document.createElement("button"); b.type = "button"; b.className = "valdknapp";
      b.setAttribute("aria-label", "Ta bort " + snyggtNamn(id));
      b.textContent = snyggtNamn(id) + " ✕";
      b.addEventListener("click", function () { satt([id], false); });
      c.appendChild(b);
    });
  }
  function satt(ids, pa) {
    ids.forEach(function (id) { if (pa) val[id] = 1; else delete val[id]; });
    var n = Object.keys(val).length;
    boxar().forEach(function (b) { b.checked = !!val[b.value]; });
    if (n && ui.niva === "alla") { ui.niva = "mina"; synkaKnappar(); sparaUi(); }
    if (!n && ui.niva === "mina") { ui.niva = "alla"; synkaKnappar(); sparaUi(); }
    ritaValda(); sparaVal(); tillampa();
  }
  document.addEventListener("change", function (e) {
    var b = e.target; if (b && b.matches && b.matches(".mitt input[type=checkbox]")) satt([b.value], b.checked);
  });
  $$(".preset").forEach(function (b) { b.addEventListener("click", function () { satt(b.dataset.ids.split(","), true); }); });
  var rensa = $("#mitt-rensa");
  if (rensa) rensa.addEventListener("click", function () { satt(Object.keys(val), false); });

  /* sök bland system och tillverkare */
  var namnTillId = {}, forslag = [];
  Object.keys(SYS.cat || {}).forEach(function (id) {
    [SYS.cat[id], SYS.cat[id].split(" (")[0]].forEach(function (n) { var k = n.toLowerCase(); if (!namnTillId[k]) { namnTillId[k] = id; } });
    forslag.push(SYS.cat[id]);
  });
  (SYS.lev || []).forEach(function (n) { var k = n.toLowerCase(); if (!namnTillId[k]) { namnTillId[k] = "v:" + k; forslag.push(n); } });
  var dl = $("#sys-lista");
  if (dl) forslag.forEach(function (n) { var o = document.createElement("option"); o.value = n; dl.appendChild(o); });
  var ssok = $("#sys-sok");
  function laggTillFranSok(exakt) {
    var q = ssok.value.trim().toLowerCase(); if (!q) return;
    var id = namnTillId[q];
    if (!id && !exakt) { var t = forslag.filter(function (n) { return n.toLowerCase().indexOf(q) === 0; })[0] || forslag.filter(function (n) { return n.toLowerCase().indexOf(q) >= 0; })[0]; if (t) id = namnTillId[t.toLowerCase()]; }
    if (id) { satt([id], true); ssok.value = ""; }
  }
  if (ssok) {
    ssok.addEventListener("input", function () { if (namnTillId[ssok.value.trim().toLowerCase()]) laggTillFranSok(true); });
    ssok.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); laggTillFranSok(false); } });
  }
  var dela = $("#mitt-dela");
  if (dela) dela.addEventListener("click", function () {
    var st = $("#mitt-status"), url = location.href;
    function ok() { st.textContent = "Länk kopierad"; setTimeout(function () { st.textContent = ""; }, 2500); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(ok, function () { st.textContent = url; });
    else st.textContent = url;
  });

  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button.chip, button.stat");
    if (!b) return;
    var tile = b.classList.contains("stat");
    if (tile && b.dataset.filter === "nykrit") { location.href = ROOT + "nya-kritiska/?nya=1"; return; }
    if (b.dataset.filter === "mina" && !Object.keys(val).length) {              // inget valt än: visa valet av system i stället för en tom lista
      var mr = $("#mitt-ruta");
      if (mr) { mr.open = true; if (mr.scrollIntoView) mr.scrollIntoView({ behavior: "smooth", block: "start" }); var ss = $("#sys-sok"); if (ss) ss.focus({ preventScroll: true }); }
      return;
    }
    if (b.dataset.filter) ui.niva = (tile && ui.niva === b.dataset.filter) ? "alla" : b.dataset.filter;
    else if (b.dataset.age) ui.age = +b.dataset.age;
    else if (b.dataset.sort) ui.sort = b.dataset.sort;
    else return;
    synkaKnappar(); sparaUi(); tillampa();
    if (tile && ui.niva !== "alla") { var tb2 = $("#toolbar"); if (tb2 && tb2.scrollIntoView) tb2.scrollIntoView({ behavior: "smooth", block: "start" }); }
  });
  var fall = $("#fall-alla");
  if (fall) fall.addEventListener("click", function () {
    var oppna = fall.getAttribute("aria-pressed") !== "true";
    $$("#lista .post").forEach(function (d) { d.open = oppna; });
    fall.setAttribute("aria-pressed", oppna ? "true" : "false");
    fall.textContent = oppna ? "Fäll ihop alla" : "Fäll ut alla";
    fall.classList.toggle("on", oppna);
  });
  var ar = $("#ar"); if (ar) ar.addEventListener("change", function () { ui.ar = ar.value; sparaUi(); tillampa(); });
  /* Mobil: knappen "Filter" fäller ut filterknapparna (de är dolda i stilarket på smal skärm) */
  var fk = $("#filter-knapp");
  if (fk) fk.addEventListener("click", function () {
    var tb = $("#toolbar"); if (!tb) return;
    var on = tb.classList.toggle("visa-filter");
    fk.setAttribute("aria-expanded", on ? "true" : "false"); fk.classList.toggle("on", on);
  });
  var sok = $("#sok"); if (sok) sok.addEventListener("input", function () { ui.q = sok.value.trim().toLowerCase(); sparaUi(); tillampa(); });
  /* tillverkarchips under "Läget idag": fyller sökrutan (andra klicket rensar). Utan JavaScript är de vanliga länkar. */
  Array.prototype.forEach.call(document.querySelectorAll(".tv-chip[data-sok]"), function (c) {
    c.addEventListener("click", function (e) {
      if (!sok) return;
      e.preventDefault();
      var namn = c.getAttribute("data-sok"), av = sok.value.trim().toLowerCase() === namn.toLowerCase();
      sok.value = av ? "" : namn;
      sok.dispatchEvent(new Event("input"));
      Array.prototype.forEach.call(document.querySelectorAll(".tv-chip"), function (x) { x.classList.toggle("on", !av && x === c); });
      if (!av && sok.scrollIntoView) sok.scrollIntoView({ block: "center", behavior: window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    });
  });

  /* länken "Ert företag" i menyn fäller ut rutan */
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href$="#mitt"]');
    if (a) { var mr = $("#mitt-ruta"); if (mr) { mr.open = true; } document.body.classList.add("visa-mitt"); rensaMittHash(); }
  });
  /* "#mitt" i adressen ska bara öppna rutan en gång, annars öppnas den igen vid varje omladdning */
  function rensaMittHash() {
    setTimeout(function () { if (location.hash === "#mitt" && history.replaceState) history.replaceState(null, "", location.pathname + location.search); }, 50);
  }

  /* ---------- Start ---------- */
  lasVal(); laddaUi();
  boxar().forEach(function (b) { b.checked = !!val[b.value]; });
  ritaValda();
  if (Object.keys(val).length && boxar().length) { var d = $("#mitt-details");  }
  if (location.hash === "#mitt") { var mr0 = $("#mitt-ruta"); if (mr0) mr0.open = true; document.body.classList.add("visa-mitt"); rensaMittHash(); }
  if (PROV && $("#lista")) { var pb = document.createElement("p"); pb.className = "prov-not";
    pb.textContent = "Provversion av sorteringen: det som lades till i CISA:s lista de senaste " + NYTT_DAGAR + " dagarna ligger överst. Ta bort ?prov=nytt ur adressen för den vanliga sidan.";
    $("#lista").parentNode.insertBefore(pb, $("#lista")); }
  synkaKnappar(); tillampa(); forstaVisningKlar = true;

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
            var h = c.hidden; var nn = document.importNode(n, true); nn.hidden = h; var po = c.querySelector(".post"), pn = nn.querySelector(".post"); if (po && pn) pn.open = po.open; nn.dataset.sett = "1";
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

  /* ---------- Veckobrev ---------- */
  (function () {
    var sek = $("#veckobrev"); if (!sek) return;
    var form = $("#vb-form"), lista = $("#vb-system"), status = $("#vb-status"), MAX = 3, valda = {};
    function rita() {
      var ids = Object.keys(val); var behall = {};
      ids.forEach(function (id) { if (valda[id]) behall[id] = 1; });
      valda = behall;
      if (Object.keys(valda).length === 0) ids.slice(0, MAX).forEach(function (id) { valda[id] = 1; });
      lista.innerHTML = "";
      if (!ids.length) { lista.innerHTML = '<p class="liten">Välj först vilka system ni använder under <a href="#mitt">Vilka system använder ni?</a> högre upp.</p>'; return; }
      ids.forEach(function (id) {
        var l = document.createElement("label"), c = document.createElement("input");
        c.type = "checkbox"; c.checked = !!valda[id]; c.value = id;
        c.addEventListener("change", function () {
          if (c.checked && Object.keys(valda).length >= MAX) { c.checked = false; status.textContent = "Gratis ingår högst " + MAX + " system."; return; }
          if (c.checked) valda[id] = 1; else delete valda[id]; status.textContent = "";
        });
        l.appendChild(c); l.appendChild(document.createTextNode(" " + snyggtNamn(id))); lista.appendChild(l);
      });
    }
    window.__vbRita = rita; rita();
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var epost = $("#vb-epost").value.trim(), sys = Object.keys(valda);
      if (!sys.length) { status.textContent = "Välj minst ett system."; return; }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(epost)) { status.textContent = "Kontrollera e-postadressen."; return; }
      var knapp = $("#vb-knapp"); knapp.disabled = true; status.textContent = "Skickar …";
      fetch(sek.getAttribute("data-api") + "/prenumerera", {
        method: "POST", headers: { "content-type": "application/json" },
        body: JSON.stringify({ email: epost, system: sys, pro: $("#vb-pro").checked, webbplats: $("#vb-honung").value })
      }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); }).then(function (x) {
        if (x.ok) { location.href = ROOT + "veckobrev/tack/"; return; }
        status.textContent = x.j.fel || "Något gick fel."; knapp.disabled = false;
      }).catch(function () { status.textContent = "Kunde inte nå tjänsten. Försök igen om en stund."; knapp.disabled = false; });
    });
  })();

  /* "Fler val": stäng när man klickar utanför eller trycker Escape */
  (function () {
    var fler = $("details.fler"); if (!fler) return;
    document.addEventListener("click", function (e) { if (fler.open && !fler.contains(e.target)) fler.open = false; });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && fler.open) { fler.open = false; var s = fler.querySelector("summary"); if (s) s.focus(); } });
  })();
})();

/* Mobil: förklaringarna (CVSS, EPSS, Utnyttjas, Risknivå) ligger som en dropdown i varje kort i stället för ovanför listan. */
(function () {
  var mall = document.getElementById("forkl-mall");
  if (!mall || !mall.content) return;
  var kort = document.querySelectorAll(".post-body");
  for (var n = 0; n < kort.length; n++) {
    var kopia = mall.content.cloneNode(true);
    var plats = kort[n].querySelector(".rek");
    if (plats) kort[n].insertBefore(kopia, plats); else kort[n].appendChild(kopia);
  }
})();
