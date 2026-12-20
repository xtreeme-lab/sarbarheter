/* Bug Hunt: ett litet arkadspel i canvas. Buggar, trojaner och ransomware marscherar nedåt i led, du styr en brandväggskanon
   längst ned och har patch-sköldar som skydd. Allt är egenritat, inget laddas från nätet och inget skickas någonstans.
   Rekordet sparas bara i den här webbläsaren (localStorage). */
(function () {
  "use strict";
  var cv = document.getElementById("spel");
  if (!cv) return;
  var ram = document.getElementById("spel-ram"), ov = document.getElementById("spel-ov");
  var ovTitel = document.getElementById("spel-titel"), ovText = document.getElementById("spel-text"), ovKnapp = document.getElementById("spel-start");
  var ctx = cv.getContext("2d");
  var W = 800, H = 500, NYCKEL = "sb_bughunt_rekord2", TAU = Math.PI * 2;
  var KOL = 9, RAD = 5, DX = 54, DY = 42;
  var SPELARE_Y = H - 62, MARK = H - 36, SKOLD_Y = H - 160, CELL = 6, FARTSPELARE = 360, FARTMUS = 560;

  function laddaRekord() { try { return parseInt(localStorage.getItem(NYCKEL), 10) || 0; } catch (e) { return 0; } }
  function sparaRekord(v) { try { localStorage.setItem(NYCKEL, String(v)); } catch (e) { /* inget lagringsutrymme: rekordet gäller bara den här sessionen */ } }
  function slumpa(a, b) { return a + Math.random() * (b - a); }

  var TYPER = {
    bugg:   { namn: "Bugg",       poang: 10,  r: 15, farg: "#4ade80", vingar: "#bbf7d0" },
    trojan: { namn: "Trojan",     poang: 25,  r: 16, farg: "#fb923c", vingar: "#fed7aa" },
    ransom: { namn: "Ransomware", poang: 50,  r: 18, farg: "#ef4444", vingar: "#fecaca" },
    zero:   { namn: "Zero-day",   poang: 100, r: 14, farg: "#facc15", vingar: "#fef9c3" }
  };
  var RADTYP = ["ransom", "trojan", "trojan", "bugg", "bugg"];

  /* Skölden är ett rutnät av celler som nöts bort där den träffas. X = cell, punkt = tom. */
  var SKOLDFORM = [
    "XXXXXXXXXXXX", "XXXXXXXXXXXX", "XXXXXXXXXXXX", "XXXXXXXXXXXX",
    ".XXXXXXXXXX.", ".XXXXXXXXXX.", "..XXXXXXXX..", "...XXXXXX...", "....XXXX...."
  ];

  var s = { lage: "meny", paus: false, poang: 0, vag: 0, liv: 3, rekord: laddaRekord(), nyttRekord: false, t: 0,
            fi: [], fdir: 1, stegT: 0.4, anim: 0, fskott: [], skott: null, skold: [], ufo: null, ufoT: 0, fireT: 1, fx: [],
            x: W / 2, mus: null, laddar: 0, oskadd: 0, vantar: 0, banner: "", bannerT: 0, slutT: 0, slutText: "" };
  var tang = { v: false, h: false, e: false }, haller = false;

  /* ------------------------------------------------------------ Spelregler */
  function byggSkold() {
    s.skold = [];
    var bredd = SKOLDFORM[0].length * CELL, i, r, k;
    for (i = 0; i < 4; i++) {
      var x0 = Math.round(W * (i + 0.5) / 4 - bredd / 2);
      for (r = 0; r < SKOLDFORM.length; r++)
        for (k = 0; k < SKOLDFORM[r].length; k++)
          if (SKOLDFORM[r].charAt(k) === "X") s.skold.push({ x: x0 + k * CELL, y: SKOLD_Y + r * CELL });
    }
  }

  function nyVag() {
    s.vag++; s.fi = []; s.fskott = []; s.skott = null; s.fdir = 1; s.ufo = null; s.stegT = 0.5; s.anim = 0;
    var x0 = (W - (KOL - 1) * DX) / 2, y0 = 78 + Math.min(s.vag - 1, 5) * 10, r, k;
    for (r = 0; r < RAD; r++) for (k = 0; k < KOL; k++) s.fi.push({ typ: RADTYP[r], x: x0 + k * DX, y: y0 + r * DY, kol: k });
    byggSkold();
    s.vantar = 1.2; s.banner = "Våg " + s.vag; s.bannerT = 1.2; s.fireT = 1.5; s.ufoT = slumpa(9, 16);
  }

  function starta() {
    s.lage = "spel"; s.paus = false; s.poang = 0; s.vag = 0; s.liv = 3; s.fx = []; s.nyttRekord = false; s.slutT = 0;
    s.x = W / 2; s.mus = null; s.laddar = 0; s.oskadd = 0; haller = false; tang.v = tang.h = tang.e = false;
    nyVag(); ov.hidden = true; cv.focus();
  }

  function slut() {
    s.lage = "slut";
    if (s.nyttRekord) sparaRekord(s.rekord);
    visaOv("Systemet är infekterat",
      s.slutText + " Du fick " + s.poang + " poäng och kom till våg " + s.vag + ". " + (s.nyttRekord ? "Nytt rekord!" : "Ditt rekord är " + s.rekord + "."),
      "Spela igen", starta);
  }

  function visaOv(titel, text, knapp, handler) {
    ovTitel.textContent = titel; ovText.textContent = text; ovKnapp.textContent = knapp;
    ovKnapp.onclick = handler; ov.hidden = false; ovKnapp.focus();
  }

  function paus(pa) {
    if (s.lage !== "spel") return;
    if (pa && !s.paus) { s.paus = true; tang.v = tang.h = tang.e = false; haller = false; visaOv("Paus", "Spelet är pausat.", "Fortsätt", function () { paus(false); }); }
    else if (!pa && s.paus) { s.paus = false; ov.hidden = true; cv.focus(); }
  }

  function text(x, y, str, farg, d) { s.fx.push({ k: "txt", x: x, y: y, t: 0, d: d || 1, s: str, c: farg }); }
  function pop(x, y, farg) { s.fx.push({ k: "pop", x: x, y: y, t: 0, d: 0.38, c: farg }); }
  function poang(p) { s.poang += p; if (s.poang > s.rekord) { s.rekord = s.poang; s.nyttRekord = true; } }

  function skjut() {
    if (s.lage !== "spel" || s.paus || s.slutT > 0 || s.vantar > 0 || s.skott || s.laddar > 0) return;
    s.skott = { x: s.x, y: SPELARE_Y - 16 }; s.laddar = 0.12;
  }

  /* Träff mot skölden: returnerar sant om punkten ligger i en levande cell och nöter då bort celler runt om. */
  function traffaSkold(x, y, rad) {
    var i, c, traff = false;
    for (i = 0; i < s.skold.length; i++) {
      c = s.skold[i];
      if (x >= c.x && x < c.x + CELL && y >= c.y && y < c.y + CELL) { traff = true; break; }
    }
    if (!traff) return false;
    s.skold = s.skold.filter(function (k) { var dx = k.x + CELL / 2 - x, dy = k.y + CELL / 2 - y; return dx * dx + dy * dy > rad * rad; });
    return true;
  }

  function dodaFiende(i) {
    var e = s.fi[i], T = TYPER[e.typ];
    s.fi.splice(i, 1); poang(T.poang); pop(e.x, e.y, T.farg);
    if (e.typ === "ransom") text(e.x, e.y - 14, "+" + T.poang + " " + T.namn, T.farg, 1);
  }

  function flyttaSkott(dt) {
    if (!s.skott) return;
    var d = 640 * dt, n = Math.max(1, Math.ceil(d / 5)), i, j, e;
    for (i = 0; i < n; i++) {
      s.skott.y -= d / n;
      if (s.skott.y < 44) { s.skott = null; return; }
      if (s.ufo && Math.abs(s.skott.x - s.ufo.x) < 22 && Math.abs(s.skott.y - s.ufo.y) < 14) {
        poang(TYPER.zero.poang); pop(s.ufo.x, s.ufo.y, TYPER.zero.farg); text(s.ufo.x, s.ufo.y - 14, "+100 Zero-day", TYPER.zero.farg, 1.2);
        s.ufo = null; s.skott = null; return;
      }
      for (j = s.fi.length - 1; j >= 0; j--) {
        e = s.fi[j];
        if (Math.abs(s.skott.x - e.x) <= TYPER[e.typ].r && Math.abs(s.skott.y - e.y) <= TYPER[e.typ].r) { dodaFiende(j); s.skott = null; return; }
      }
      if (traffaSkold(s.skott.x, s.skott.y, 9)) { s.skott = null; return; }
    }
  }

  function traffadSpelare() {
    if (s.oskadd > 0) return;
    s.liv--; s.oskadd = 1.5; pop(s.x, SPELARE_Y, "#38bdf8");
    s.fx.push({ k: "flash", t: 0, d: 0.3, c: "rgba(239,68,68,.28)" });
    text(s.x, SPELARE_Y - 26, "−1 integritet", "#fca5a5", 1.2);
    if (s.liv <= 0) { s.liv = 0; s.slutT = 0.9; s.slutText = "Brandväggen föll."; }
  }

  function flyttaFiendeskott(dt) {
    var v = Math.min(330, 230 + s.vag * 10) * dt, n, i, b, steg;
    for (i = s.fskott.length - 1; i >= 0; i--) {
      b = s.fskott[i]; n = Math.max(1, Math.ceil(v / 5)); steg = v / n;
      for (var j = 0; j < n && b; j++) {
        b.y += steg;
        if (b.y > MARK) { s.fskott.splice(i, 1); b = null; break; }
        if (s.slutT <= 0 && Math.abs(b.x - s.x) < 16 && b.y >= SPELARE_Y - 14 && b.y <= SPELARE_Y + 14) { traffadSpelare(); s.fskott.splice(i, 1); b = null; break; }
        if (traffaSkold(b.x, b.y, 10)) { s.fskott.splice(i, 1); b = null; break; }
      }
    }
  }

  function fiendeSkjuter(dt) {
    s.fireT -= dt;
    var maxSkott = Math.min(6, 3 + Math.floor(s.vag / 2));
    if (s.fireT > 0 || s.fskott.length >= maxSkott || s.fi.length === 0) return;
    var nedre = {}, i, e, nycklar;
    for (i = 0; i < s.fi.length; i++) { e = s.fi[i]; if (!nedre[e.kol] || e.y > nedre[e.kol].y) nedre[e.kol] = e; }
    nycklar = Object.keys(nedre);
    e = nedre[nycklar[Math.floor(Math.random() * nycklar.length)]];
    s.fskott.push({ x: e.x, y: e.y + TYPER[e.typ].r });
    s.fireT = slumpa(0.5, 1.2) * Math.max(0.45, 1.2 - s.vag * 0.07);
  }

  /* Ledet rör sig i hack: ett steg i sidled åt gången, tätare ju färre som är kvar. Vid kanten tar det ett steg nedåt. */
  var STEG = 10;
  function flyttaFormation(dt) {
    s.stegT -= dt;
    while (s.stegT <= 0) {
      var n = s.fi.length, i, e, min = 1e9, max = -1e9;
      if (!n) return;
      s.stegT += (0.055 + n * 0.0037) * Math.max(0.6, 1 - 0.06 * (s.vag - 1));
      s.anim = 1 - s.anim;
      for (i = 0; i < n; i++) { e = s.fi[i]; min = Math.min(min, e.x - TYPER[e.typ].r); max = Math.max(max, e.x + TYPER[e.typ].r); }
      if ((s.fdir > 0 && max + STEG > W - 14) || (s.fdir < 0 && min - STEG < 14)) {
        for (i = 0; i < n; i++) s.fi[i].y += 20;
        s.fdir = -s.fdir;
      } else {
        for (i = 0; i < n; i++) s.fi[i].x += STEG * s.fdir;
      }
    }
  }

  function fiendeMotSkold() {
    var lagst = -1e9, i;
    for (i = 0; i < s.fi.length; i++) lagst = Math.max(lagst, s.fi[i].y + TYPER[s.fi[i].typ].r);
    if (lagst < SKOLD_Y) return;
    s.skold = s.skold.filter(function (c) {
      for (var j = 0; j < s.fi.length; j++) {
        var e = s.fi[j], r = TYPER[e.typ].r;
        if (c.x + CELL > e.x - r && c.x < e.x + r && c.y + CELL > e.y - r && c.y < e.y + r) return false;
      }
      return true;
    });
  }

  function uppdatera(dt) {
    var i;
    for (i = s.fx.length - 1; i >= 0; i--) { s.fx[i].t += dt; if (s.fx[i].t >= s.fx[i].d) s.fx.splice(i, 1); }
    if (s.bannerT > 0) s.bannerT -= dt;
    if (s.lage !== "spel" || s.paus) return;
    s.t += dt;
    if (s.laddar > 0) s.laddar -= dt;
    if (s.oskadd > 0) s.oskadd -= dt;

    if (s.slutT > 0) { s.slutT -= dt; if (s.slutT <= 0) slut(); return; }

    // kanonen: tangentbord eller mus/tryck
    var rikt = (tang.h ? 1 : 0) - (tang.v ? 1 : 0);
    if (rikt !== 0) s.x += rikt * FARTSPELARE * dt;
    else if (s.mus !== null) { var d = s.mus - s.x, m = FARTMUS * dt; s.x += Math.abs(d) <= m ? d : (d > 0 ? m : -m); }
    s.x = Math.max(24, Math.min(W - 24, s.x));
    if (haller || tang.e) skjut();

    if (s.vantar > 0) { s.vantar -= dt; flyttaSkott(dt); return; }

    flyttaFormation(dt);
    fiendeMotSkold();
    fiendeSkjuter(dt);
    flyttaSkott(dt);
    flyttaFiendeskott(dt);

    // zero-day som flyger över toppen
    if (s.ufo) { s.ufo.x += s.ufo.v * dt; if (s.ufo.x < -40 || s.ufo.x > W + 40) s.ufo = null; }
    else { s.ufoT -= dt; if (s.ufoT <= 0 && s.fi.length > 4) { var h = Math.random() < 0.5; s.ufo = { x: h ? -30 : W + 30, y: 58, v: h ? 150 : -150 }; s.ufoT = slumpa(14, 24); } }

    // slut om de når ned till kanonen
    for (i = 0; i < s.fi.length; i++) {
      if (s.fi[i].y + TYPER[s.fi[i].typ].r >= SPELARE_Y - 18) { s.liv = 0; s.slutT = 0.9; s.slutText = "De tog sig in."; return; }
    }
    if (s.fi.length === 0) { poang(100); text(W / 2, H / 2, "Våg klar! +100", "#4ade80", 1.4); nyVag(); }
  }

  /* ------------------------------------------------------------ Ritning */
  function ritaBakgrund() {
    var g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#0b1224"); g.addColorStop(1, "#101c38");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = "rgba(56,189,248,.07)"; ctx.lineWidth = 1; ctx.beginPath();
    for (var x = 0; x <= W; x += 40) { ctx.moveTo(x + .5, 0); ctx.lineTo(x + .5, H); }
    for (var y = 0; y <= H; y += 40) { ctx.moveTo(0, y + .5); ctx.lineTo(W, y + .5); }
    ctx.stroke();
    ctx.fillStyle = "#0a0f1e"; ctx.fillRect(0, MARK, W, H - MARK);
    ctx.fillStyle = "rgba(140,154,187,.75)"; ctx.font = "13px ui-monospace, Menlo, Consolas, monospace"; ctx.textAlign = "left";
    ctx.fillText("$ skannar nätverket …", 14, H - 13);
  }

  function ritaBugg(T, m) {
    var r = m.r, f = m.dod ? 0 : Math.sin(m.fas), i;
    ctx.strokeStyle = T.farg; ctx.lineWidth = Math.max(1.5, r * 0.1); ctx.lineCap = "round";
    for (i = -1; i <= 1; i++) {
      ctx.beginPath();
      ctx.moveTo(-r * 0.5, i * r * 0.35); ctx.lineTo(-r * 0.98, i * r * 0.35 + r * 0.3);
      ctx.moveTo(r * 0.5, i * r * 0.35); ctx.lineTo(r * 0.98, i * r * 0.35 + r * 0.3);
      ctx.stroke();
    }
    ctx.fillStyle = T.vingar; ctx.globalAlpha = 0.55;
    ctx.beginPath(); ctx.ellipse(-r * 0.72, -r * 0.1, r * 0.55, r * (0.9 + 0.25 * f), -0.3, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.ellipse(r * 0.72, -r * 0.1, r * 0.55, r * (0.9 + 0.25 * f), 0.3, 0, TAU); ctx.fill();
    ctx.globalAlpha = 1;
    if (m.typ === "zero" && !m.nglod) { ctx.shadowColor = "#facc15"; ctx.shadowBlur = 16; }
    ctx.fillStyle = T.farg;
    ctx.beginPath(); ctx.ellipse(0, r * 0.15, r * 0.62, r * 0.95, 0, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.arc(0, -r * 0.85, r * 0.38, 0, TAU); ctx.fill();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = T.farg; ctx.lineWidth = Math.max(1.2, r * 0.07);
    ctx.beginPath(); ctx.moveTo(-r * 0.15, -r * 1.15); ctx.lineTo(-r * 0.45, -r * 1.55); ctx.moveTo(r * 0.15, -r * 1.15); ctx.lineTo(r * 0.45, -r * 1.55); ctx.stroke();
    ctx.fillStyle = "#0a0f1e";
    ctx.beginPath(); ctx.arc(-r * 0.16, -r * 0.88, r * 0.08, 0, TAU); ctx.arc(r * 0.16, -r * 0.88, r * 0.08, 0, TAU); ctx.fill();
    if (m.typ === "ransom") {                                              // hänglås på ryggen
      ctx.fillStyle = "#fecaca"; ctx.fillRect(-r * 0.22, r * 0.12, r * 0.44, r * 0.34);
      ctx.strokeStyle = "#fecaca"; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.arc(0, r * 0.12, r * 0.15, Math.PI, 0); ctx.stroke();
    } else if (m.typ === "trojan") {                                       // ränder
      ctx.fillStyle = "rgba(10,15,30,.35)";
      ctx.fillRect(-r * 0.5, r * -0.1, r, r * 0.13); ctx.fillRect(-r * 0.55, r * 0.3, r * 1.1, r * 0.13); ctx.fillRect(-r * 0.45, r * 0.7, r * 0.9, r * 0.13);
    }
  }

  function ritaSkold(r, fyll) {
    ctx.beginPath(); ctx.moveTo(0, -r); ctx.lineTo(r * 0.85, -r * 0.6); ctx.lineTo(r * 0.7, r * 0.3);
    ctx.quadraticCurveTo(0, r * 1.15, -r * 0.7, r * 0.3); ctx.lineTo(-r * 0.85, -r * 0.6); ctx.closePath();
    if (fyll) ctx.fill(); else ctx.stroke();
  }

  /* Retro: figurerna ritas först i mycket låg upplösning och förstoras utan utjämning, så de blir grova pixlar. */
  var PX = 3, SPR = {}, SPELSPR = null;
  function pixla(w, h, fn) {
    var c = document.createElement("canvas"), g, tmp = ctx, d, k;
    c.width = w; c.height = h; g = c.getContext("2d");
    ctx = g; g.save(); g.scale(1 / PX, 1 / PX); g.translate(w * PX / 2, h * PX / 2);
    try { fn(); } finally { g.restore(); ctx = tmp; }
    try {
      d = g.getImageData(0, 0, w, h); for (k = 3; k < d.data.length; k += 4) d.data[k] = d.data[k] > 60 ? 255 : 0;
      g.putImageData(d, 0, 0);
    } catch (e) { /* utan pixeldata blir figurerna bara lite mjukare */ }
    return c;
  }
  function teckSpelare() {
    ctx.fillStyle = "#e8edf8"; ctx.fillRect(-3, -22, 6, 14);                // pipa
    ctx.fillStyle = "#38bdf8"; ritaSkold(16, true);                          // brandvägg
    ctx.strokeStyle = "#0a0f1e"; ctx.lineWidth = 3; ctx.lineCap = "round"; ctx.lineJoin = "round";
    ctx.beginPath(); ctx.moveTo(-6, -1); ctx.lineTo(-1, 5); ctx.lineTo(7, -6); ctx.stroke();
  }
  function byggSprites() {
    var typ, f, t = ["bugg", "trojan", "ransom"];
    for (var i = 0; i < t.length; i++) {
      typ = t[i]; SPR[typ] = [];
      for (f = 0; f < 2; f++) (function (typ, f) {
        SPR[typ][f] = pixla(26, 26, function () {
          ctx.rotate(Math.PI); ctx.translate(0, -4);
          ritaBugg(TYPER[typ], { typ: typ, r: TYPER[typ].r, fas: f ? Math.PI / 2 : 0, dod: false, nglod: true });
        });
      })(typ, f);
    }
    SPR.ufo = [0, 1].map(function (f) {
      return pixla(26, 26, function () { ctx.rotate(Math.PI / 2); ritaBugg(TYPER.zero, { typ: "zero", r: TYPER.zero.r, fas: f ? Math.PI / 2 : 0, dod: false, nglod: true }); });
    });
    SPELSPR = pixla(14, 16, teckSpelare);
  }

  function ritaSprite(c, x, y) { ctx.drawImage(c, Math.round(x - c.width * PX / 2), Math.round(y - c.height * PX / 2), c.width * PX, c.height * PX); }
  function ritaFiende(e, ufo) {
    if (!SPR.bugg) return;
    ritaSprite(ufo ? SPR.ufo[Math.floor(s.t * 6) % 2] : SPR[e.typ][s.anim], e.x, e.y);
  }

  function ritaSpelare() {
    if (s.oskadd > 0 && Math.floor(s.t * 12) % 2 === 0) return;
    ritaSprite(SPELSPR, s.x, SPELARE_Y);
  }

  function ritaHud() {
    ctx.textAlign = "left"; ctx.fillStyle = "#e8edf8"; ctx.font = "700 18px ui-monospace, Menlo, Consolas, monospace";
    ctx.fillText("POÄNG " + s.poang, 16, 28);
    ctx.textAlign = "center"; ctx.fillText("VÅG " + Math.max(1, s.vag), W / 2, 28);
    ctx.textAlign = "right"; ctx.fillStyle = s.nyttRekord ? "#facc15" : "#8c9abb"; ctx.fillText("REKORD " + s.rekord, W - 16, 28);
    var i;
    ctx.textAlign = "left"; ctx.fillStyle = "#8c9abb"; ctx.font = "600 12px ui-monospace, Menlo, Consolas, monospace";
    ctx.fillText("INTEGRITET", W - 200, H - 13);
    for (i = 0; i < 3; i++) {
      ctx.save(); ctx.translate(W - 104 + i * 30, H - 18);
      ctx.fillStyle = "#38bdf8"; ctx.strokeStyle = "rgba(140,154,187,.5)"; ctx.lineWidth = 1.5;
      ritaSkold(10, i < s.liv); if (i >= s.liv) ritaSkold(10, false);
      ctx.restore();
    }
  }

  function ritaFx() {
    for (var i = 0; i < s.fx.length; i++) {
      var f = s.fx[i], p = f.t / f.d, a;
      if (f.k === "txt") {
        ctx.globalAlpha = 1 - p * p; ctx.fillStyle = f.c; ctx.font = "700 16px system-ui, sans-serif"; ctx.textAlign = "center";
        ctx.fillText(f.s, f.x, f.y - p * 36); ctx.globalAlpha = 1;
      } else if (f.k === "pop") {
        ctx.globalAlpha = 1 - p; ctx.strokeStyle = f.c; ctx.lineWidth = 2.5; ctx.lineCap = "round"; ctx.beginPath();
        for (a = 0; a < 8; a++) { var v = a * TAU / 8; ctx.moveTo(f.x + Math.cos(v) * (6 + p * 8), f.y + Math.sin(v) * (6 + p * 8)); ctx.lineTo(f.x + Math.cos(v) * (10 + p * 20), f.y + Math.sin(v) * (10 + p * 20)); }
        ctx.stroke(); ctx.globalAlpha = 1;
      } else if (f.k === "flash") {
        ctx.globalAlpha = 1 - p; ctx.fillStyle = f.c; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1;
      }
    }
  }

  var vinjett = null;
  function ritaSkarm() {                                                   // svaga skanlinjer och mörkare kanter, som en gammal skärm
    ctx.fillStyle = "rgba(0,0,0,.16)";
    for (var y = 0; y < H; y += 3) ctx.fillRect(0, y, W, 1);
    if (!vinjett) { vinjett = ctx.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, W * 0.72); vinjett.addColorStop(0, "rgba(0,0,0,0)"); vinjett.addColorStop(1, "rgba(0,0,0,.35)"); }
    ctx.fillStyle = vinjett; ctx.fillRect(0, 0, W, H);
  }

  function rita() {
    var i;
    ctx.imageSmoothingEnabled = false;
    ritaBakgrund();
    ctx.fillStyle = "#38bdf8"; ctx.globalAlpha = 0.9;
    for (i = 0; i < s.skold.length; i++) ctx.fillRect(s.skold[i].x + 0.5, s.skold[i].y + 0.5, CELL - 1, CELL - 1);
    ctx.globalAlpha = 1;
    for (i = 0; i < s.fi.length; i++) ritaFiende(s.fi[i], false);
    if (s.ufo) ritaFiende({ x: s.ufo.x, y: s.ufo.y, typ: "zero" }, true);
    ctx.fillStyle = "#f87171";
    for (i = 0; i < s.fskott.length; i++) ctx.fillRect(s.fskott[i].x - 2, s.fskott[i].y - 6, 4, 12);
    if (s.skott) { ctx.fillStyle = "#facc15"; ctx.shadowColor = "#facc15"; ctx.shadowBlur = 8; ctx.fillRect(s.skott.x - 1.5, s.skott.y - 6, 3, 12); ctx.shadowBlur = 0; }
    if (s.lage !== "meny") ritaSpelare();
    ritaFx(); ritaHud();
    ritaSkarm();
    if (s.lage === "spel" && s.bannerT > 0) {
      ctx.globalAlpha = Math.min(1, s.bannerT * 2); ctx.fillStyle = "#e8edf8"; ctx.font = "800 44px system-ui, sans-serif"; ctx.textAlign = "center";
      ctx.fillText(s.banner, W / 2, H / 2 + 40); ctx.globalAlpha = 1;
    }
  }

  /* ------------------------------------------------------------ Storlek, indata, start */
  function storlek() {
    var b = ram.clientWidth || W, dpr = window.devicePixelRatio || 1, h = b * H / W;
    cv.width = Math.round(b * dpr); cv.height = Math.round(h * dpr); cv.style.height = h + "px";
    ctx.setTransform(cv.width / W, 0, 0, cv.height / H, 0, 0);
  }

  function xFranHandelse(e) { var r = cv.getBoundingClientRect(); return (e.clientX - r.left) * W / r.width; }

  cv.addEventListener("pointermove", function (e) { if (s.lage === "spel" && !s.paus) { s.mus = xFranHandelse(e); tang.v = tang.h = false; } });
  cv.addEventListener("pointerdown", function (e) {
    e.preventDefault();
    if (s.lage !== "spel" || s.paus) return;
    s.mus = xFranHandelse(e); haller = true; skjut();
    try { cv.setPointerCapture(e.pointerId); } catch (x) { /* ok */ }
  });
  function slapp() { haller = false; }
  cv.addEventListener("pointerup", slapp); cv.addEventListener("pointercancel", slapp);

  document.addEventListener("keydown", function (e) {
    var k = e.code;
    if (k === "KeyP" || k === "Escape") { paus(!s.paus); return; }
    if (s.lage !== "spel" || s.paus) return;
    if (k === "ArrowLeft" || k === "KeyA") { tang.v = true; e.preventDefault(); }
    else if (k === "ArrowRight" || k === "KeyD") { tang.h = true; e.preventDefault(); }
    else if (k === "Space" || k === "ArrowUp" || k === "KeyW") { tang.e = true; e.preventDefault(); skjut(); }
  });
  document.addEventListener("keyup", function (e) {
    var k = e.code;
    if (k === "ArrowLeft" || k === "KeyA") tang.v = false;
    else if (k === "ArrowRight" || k === "KeyD") tang.h = false;
    else if (k === "Space" || k === "ArrowUp" || k === "KeyW") tang.e = false;
  });
  window.addEventListener("blur", function () { tang.v = tang.h = tang.e = false; haller = false; });
  document.addEventListener("visibilitychange", function () { if (document.hidden) paus(true); });
  window.addEventListener("resize", storlek);

  var sist = 0;
  function varv(ts) {
    var dt = Math.min(0.05, (ts - sist) / 1000 || 0); sist = ts;
    uppdatera(dt); rita();
    window.requestAnimationFrame(varv);
  }

  var minskad = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  storlek();
  byggSprites();
  byggSkold();
  visaOv("Bug Hunt",
    "Flytta kanonen med piltangenterna eller musen och skjut med mellanslag eller klick. På mobil drar du med fingret, och håller du kvar skjuter du hela tiden. Stoppa buggarna innan de når ned, men se upp: sköldarna skyddar dig och nöts bort av alla träffar." +
    (minskad ? " Du har valt minskad rörelse och spelet har snabba rörelser, så hoppa gärna över det." : "") +
    (s.rekord ? " Ditt rekord: " + s.rekord + "." : ""),
    "Spela", starta);
  ovKnapp.blur();
  window.requestAnimationFrame(varv);

  /* Enkel läsning av läget, bara för tester. */
  window.__bughunt = { stat: function () {
    return JSON.parse(JSON.stringify({ lage: s.lage, poang: s.poang, vag: s.vag, liv: s.liv, rekord: s.rekord, paus: s.paus, x: s.x,
      skott: !!s.skott, vantar: s.vantar > 0, skold: s.skold.length, antal: s.fi.length,
      fi: s.fi.map(function (e) { return { typ: e.typ, x: e.x, y: e.y, kol: e.kol }; }) }));
  } };
})();
