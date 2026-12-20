/* Bug Hunt: ett litet spel i canvas. Skjut buggar, trojaner, ransomware och zero-days innan de tar sig in.
   Skjut aldrig patchar (blå sköldar). Allt är egenritat, inget laddas från nätet och inget skickas någonstans.
   Rekordet sparas bara i den här webbläsaren (localStorage). */
(function () {
  "use strict";
  var cv = document.getElementById("spel");
  if (!cv) return;
  var ram = document.getElementById("spel-ram"), ov = document.getElementById("spel-ov");
  var ovTitel = document.getElementById("spel-titel"), ovText = document.getElementById("spel-text"), ovKnapp = document.getElementById("spel-start");
  var ctx = cv.getContext("2d");
  var W = 800, H = 500, NYCKEL = "sb_bughunt_rekord", TAU = Math.PI * 2;

  function laddaRekord() { try { return parseInt(localStorage.getItem(NYCKEL), 10) || 0; } catch (e) { return 0; } }
  function sparaRekord(v) { try { localStorage.setItem(NYCKEL, String(v)); } catch (e) { /* inget lagringsutrymme: rekordet gäller bara den här sessionen */ } }
  function slumpa(a, b) { return a + Math.random() * (b - a); }

  var TYPER = {
    bugg:   { namn: "Bugg",       poang: 10,  fart: 1.0, r: 18, farg: "#4ade80", vingar: "#bbf7d0" },
    trojan: { namn: "Trojan",     poang: 25,  fart: 1.35, r: 20, farg: "#fb923c", vingar: "#fed7aa" },
    ransom: { namn: "Ransomware", poang: 50,  fart: 0.8, r: 28, farg: "#ef4444", vingar: "#fecaca" },
    zero:   { namn: "Zero-day",   poang: 100, fart: 2.1, r: 14, farg: "#facc15", vingar: "#fef9c3" },
    patch:  { namn: "Patch",      poang: 0,   fart: 1.1, r: 21, farg: "#38bdf8", vingar: "#bae6fd", vanlig: true }
  };

  var s = { lage: "meny", paus: false, poang: 0, runda: 0, liv: 3, skott: 3, mal: [], fx: [], rekord: laddaRekord(),
            vantar: 0, banner: "", bannerT: 0, t: 0, perfekt: true, nyttRekord: false, slutT: 0 };

  /* ------------------------------------------------------------ Spelregler */
  function valjTyp(runda) {
    var v = [["bugg", 55]];
    if (runda >= 2) v.push(["trojan", 25]);
    if (runda >= 3) v.push(["ransom", 12]);
    if (runda >= 4) v.push(["zero", 7]);
    var summa = 0, i; for (i = 0; i < v.length; i++) summa += v[i][1];
    var r = Math.random() * summa;
    for (i = 0; i < v.length; i++) { r -= v[i][1]; if (r <= 0) return v[i][0]; }
    return "bugg";
  }

  function skapaMal(typ) {
    var T = TYPER[typ], fart = 170 * T.fart * (1 + Math.min(1.2, s.runda * 0.07));
    var v = slumpa(-Math.PI * 0.8, -Math.PI * 0.2);                      // uppåt, snett åt höger eller vänster
    s.mal.push({ typ: typ, x: slumpa(140, W - 140), y: H - 70, vx: Math.cos(v) * fart, vy: Math.sin(v) * fart, r: T.r,
                 tid: 0, levnad: Math.max(3.2, 6.5 - s.runda * 0.25), byt: slumpa(0.6, 1.4), dod: false, flyr: false,
                 klar: false, rot: 0, rotV: 0, fas: Math.random() * 6 });
  }

  function planeraRunda() {
    s.vantar = 1.0; s.banner = "Runda " + (s.runda + 1); s.bannerT = 1.0;
  }

  function nyRunda() {
    s.runda++; s.skott = 3; s.mal = []; s.perfekt = true;
    var antal = s.runda < 3 ? 1 : 2;
    for (var i = 0; i < antal; i++) {
      var typ = valjTyp(s.runda);
      if (i === 1 && s.runda >= 3 && Math.random() < 0.3) typ = "patch";   // första målet är alltid något att skjuta
      skapaMal(typ);
    }
  }

  function starta() {
    s.lage = "spel"; s.paus = false; s.poang = 0; s.runda = 0; s.liv = 3; s.skott = 3; s.mal = []; s.fx = [];
    s.nyttRekord = false; s.slutT = 0; s.perfekt = true;
    ov.hidden = true; planeraRunda(); cv.focus();
  }

  function slut() {
    s.lage = "slut";
    if (s.nyttRekord) sparaRekord(s.rekord);
    visaOv("Systemet är infekterat",
      "Du fick " + s.poang + " poäng och kom till runda " + s.runda + ". " + (s.nyttRekord ? "Nytt rekord!" : "Ditt rekord är " + s.rekord + "."),
      "Spela igen", starta);
  }

  function visaOv(titel, text, knapp, handler) {
    ovTitel.textContent = titel; ovText.textContent = text; ovKnapp.textContent = knapp;
    ovKnapp.onclick = handler; ov.hidden = false; ovKnapp.focus();
  }

  function paus(pa) {
    if (s.lage !== "spel") return;
    if (pa && !s.paus) { s.paus = true; visaOv("Paus", "Spelet är pausat.", "Fortsätt", function () { paus(false); }); }
    else if (!pa && s.paus) { s.paus = false; ov.hidden = true; cv.focus(); }
  }

  function text(x, y, str, farg, d) { s.fx.push({ k: "txt", x: x, y: y, t: 0, d: d || 1, s: str, c: farg }); }

  function traff(m) {
    var T = TYPER[m.typ];
    m.dod = true; m.flyr = false; m.vx = slumpa(-60, 60); m.vy = -140; m.rotV = slumpa(-6, 6); m.rot = Math.atan2(m.vy, m.vx) + Math.PI / 2;
    if (T.vanlig) {
      s.liv--; s.perfekt = false;
      text(m.x, m.y - 10, "Patch! −1 integritet", "#fca5a5", 1.3);
      s.fx.push({ k: "flash", t: 0, d: 0.3, c: "rgba(239,68,68,.28)" });
    } else {
      s.poang += T.poang;
      text(m.x, m.y - 10, "+" + T.poang + " " + T.namn, T.farg, 1);
      if (s.poang > s.rekord) { s.rekord = s.poang; s.nyttRekord = true; }
    }
  }

  function skjut(x, y) {
    if (s.lage !== "spel" || s.paus || s.slutT > 0 || s.skott <= 0 || s.mal.length === 0) return;
    s.skott--;
    s.fx.push({ k: "ring", x: x, y: y, t: 0, d: 0.28 });
    for (var i = s.mal.length - 1; i >= 0; i--) {
      var m = s.mal[i]; if (m.dod) continue;
      var dx = m.x - x, dy = m.y - y, rad = m.r + 10;                     // lite generös träffyta, särskilt för tryck på mobil
      if (dx * dx + dy * dy <= rad * rad) { traff(m); return; }
    }
  }

  function uppdatera(dt) {
    var i, m;
    for (i = s.fx.length - 1; i >= 0; i--) { s.fx[i].t += dt; if (s.fx[i].t >= s.fx[i].d) s.fx.splice(i, 1); }
    if (s.bannerT > 0) s.bannerT -= dt;
    if (s.lage !== "spel" || s.paus) return;
    s.t += dt;

    if (s.slutT > 0) { s.slutT -= dt; if (s.slutT <= 0) slut(); }

    for (i = 0; i < s.mal.length; i++) {
      m = s.mal[i]; m.tid += dt; m.fas += dt * 22;
      if (m.dod) {
        m.vy += 900 * dt; m.x += m.vx * dt; m.y += m.vy * dt; m.rot += m.rotV * dt;
        if (m.y > H + 60) m.klar = true;
      } else if (m.flyr) {
        m.y -= 520 * dt;
        if (m.y < -60) {
          m.klar = true;
          if (!TYPER[m.typ].vanlig) { s.liv--; s.perfekt = false; text(m.x, 60, "Intrång! −1 integritet", "#fca5a5", 1.3); s.fx.push({ k: "flash", t: 0, d: 0.3, c: "rgba(239,68,68,.28)" }); }
        }
      } else {
        m.byt -= dt;
        if (m.byt <= 0) {                                                  // byter riktning lite då och då
          m.byt = slumpa(0.7, 1.7);
          var fart = Math.sqrt(m.vx * m.vx + m.vy * m.vy), v = Math.atan2(m.vy, m.vx) + slumpa(-0.9, 0.9);
          m.vx = Math.cos(v) * fart; m.vy = Math.sin(v) * fart;
        }
        m.x += m.vx * dt; m.y += m.vy * dt;
        if (m.typ === "trojan") m.y += Math.sin(m.tid * 7) * 90 * dt;
        if (m.x < m.r) { m.x = m.r; m.vx = Math.abs(m.vx); }
        if (m.x > W - m.r) { m.x = W - m.r; m.vx = -Math.abs(m.vx); }
        if (m.y < m.r + 40) { m.y = m.r + 40; m.vy = Math.abs(m.vy); }
        if (m.y > H - 70) { m.y = H - 70; m.vy = -Math.abs(m.vy); }
        if (m.tid > m.levnad || s.skott <= 0) m.flyr = true;               // slut på tid eller skott: den smiter iväg
      }
    }
    s.mal = s.mal.filter(function (x) { return !x.klar; });
    if (s.liv < 0) s.liv = 0;

    if (s.liv <= 0 && s.slutT <= 0 && s.lage === "spel") { s.liv = 0; s.slutT = 0.9; return; }

    if (s.vantar > 0) {
      s.vantar -= dt;
      if (s.vantar <= 0) nyRunda();
    } else if (s.mal.length === 0 && s.slutT <= 0) {
      if (s.perfekt && s.runda > 0) {
        s.poang += 50; text(W / 2, H / 2 + 50, "Perfekt runda! +50", "#4ade80", 1.4);
        if (s.poang > s.rekord) { s.rekord = s.poang; s.nyttRekord = true; }
      }
      planeraRunda();
    }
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
    ctx.fillStyle = "#0a0f1e"; ctx.fillRect(0, H - 36, W, 36);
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
    if (m.typ === "zero") { ctx.shadowColor = "#facc15"; ctx.shadowBlur = 16; }
    ctx.fillStyle = T.farg;
    ctx.beginPath(); ctx.ellipse(0, r * 0.15, r * 0.62, r * 0.95, 0, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.arc(0, -r * 0.85, r * 0.38, 0, TAU); ctx.fill();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = T.farg; ctx.lineWidth = Math.max(1.2, r * 0.07);
    ctx.beginPath(); ctx.moveTo(-r * 0.15, -r * 1.15); ctx.lineTo(-r * 0.45, -r * 1.55); ctx.moveTo(r * 0.15, -r * 1.15); ctx.lineTo(r * 0.45, -r * 1.55); ctx.stroke();
    ctx.fillStyle = "#0a0f1e"; ctx.strokeStyle = "#0a0f1e"; ctx.lineWidth = 2;
    if (m.dod) {
      ctx.beginPath(); ctx.moveTo(-r * 0.28, -r * 0.98); ctx.lineTo(-r * 0.08, -r * 0.78); ctx.moveTo(-r * 0.08, -r * 0.98); ctx.lineTo(-r * 0.28, -r * 0.78);
      ctx.moveTo(r * 0.08, -r * 0.98); ctx.lineTo(r * 0.28, -r * 0.78); ctx.moveTo(r * 0.28, -r * 0.98); ctx.lineTo(r * 0.08, -r * 0.78); ctx.stroke();
    } else {
      ctx.beginPath(); ctx.arc(-r * 0.16, -r * 0.88, r * 0.08, 0, TAU); ctx.arc(r * 0.16, -r * 0.88, r * 0.08, 0, TAU); ctx.fill();
    }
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

  function ritaMal(m) {
    var T = TYPER[m.typ];
    ctx.save(); ctx.translate(m.x, m.y);
    if (T.vanlig) {
      if (m.dod) ctx.rotate(m.rot);
      ctx.fillStyle = T.farg; ritaSkold(m.r, true);
      ctx.strokeStyle = "#0a0f1e"; ctx.lineWidth = 3; ctx.lineCap = "round"; ctx.lineJoin = "round";
      ctx.beginPath(); ctx.moveTo(-m.r * 0.35, 0); ctx.lineTo(-m.r * 0.08, m.r * 0.3); ctx.lineTo(m.r * 0.4, -m.r * 0.3); ctx.stroke();
    } else {
      ctx.rotate(m.dod ? m.rot : (m.flyr ? 0 : Math.atan2(m.vy, m.vx) + Math.PI / 2));
      ritaBugg(T, m);
    }
    ctx.restore();
  }

  function ritaHud() {
    ctx.textAlign = "left"; ctx.fillStyle = "#e8edf8"; ctx.font = "700 18px system-ui, -apple-system, Segoe UI, sans-serif";
    ctx.fillText("POÄNG " + s.poang, 16, 28);
    ctx.textAlign = "center"; ctx.fillText("RUNDA " + Math.max(1, s.runda), W / 2, 28);
    ctx.textAlign = "right"; ctx.fillStyle = s.nyttRekord ? "#facc15" : "#8c9abb"; ctx.fillText("REKORD " + s.rekord, W - 16, 28);
    // skott (kulor) och integritet (sköldar) i nederkanten
    var i;
    ctx.textAlign = "left"; ctx.fillStyle = "#8c9abb"; ctx.font = "600 12px system-ui, sans-serif";
    ctx.fillText("SKOTT", W - 330, H - 13);
    for (i = 0; i < 3; i++) { ctx.fillStyle = i < s.skott ? "#facc15" : "rgba(140,154,187,.3)"; ctx.fillRect(W - 280 + i * 18, H - 26, 8, 16); }
    ctx.fillStyle = "#8c9abb"; ctx.fillText("INTEGRITET", W - 200, H - 13);
    for (i = 0; i < 3; i++) {
      ctx.save(); ctx.translate(W - 104 + i * 30, H - 18);
      ctx.fillStyle = "#38bdf8"; ctx.strokeStyle = "rgba(140,154,187,.5)"; ctx.lineWidth = 1.5;
      ritaSkold(10, i < s.liv); if (i >= s.liv) ritaSkold(10, false);
      ctx.restore();
    }
  }

  function ritaFx() {
    for (var i = 0; i < s.fx.length; i++) {
      var f = s.fx[i], p = f.t / f.d;
      if (f.k === "txt") {
        ctx.globalAlpha = 1 - p * p; ctx.fillStyle = f.c; ctx.font = "700 16px system-ui, sans-serif"; ctx.textAlign = "center";
        ctx.fillText(f.s, f.x, f.y - p * 36); ctx.globalAlpha = 1;
      } else if (f.k === "ring") {
        ctx.globalAlpha = 0.8 * (1 - p); ctx.strokeStyle = "#e8edf8"; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(f.x, f.y, 6 + p * 22, 0, TAU); ctx.stroke(); ctx.globalAlpha = 1;
      } else if (f.k === "flash") {
        ctx.globalAlpha = 1 - p; ctx.fillStyle = f.c; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1;
      }
    }
  }

  function rita() {
    ritaBakgrund();
    for (var i = 0; i < s.mal.length; i++) ritaMal(s.mal[i]);
    ritaFx(); ritaHud();
    if (s.lage === "spel" && s.bannerT > 0 && s.mal.length === 0) {
      ctx.globalAlpha = Math.min(1, s.bannerT * 2); ctx.fillStyle = "#e8edf8"; ctx.font = "800 44px system-ui, sans-serif"; ctx.textAlign = "center";
      ctx.fillText(s.banner, W / 2, H / 2); ctx.globalAlpha = 1;
    }
  }

  /* ------------------------------------------------------------ Storlek, indata, start */
  function storlek() {
    var b = ram.clientWidth || W, dpr = window.devicePixelRatio || 1, h = b * H / W;
    cv.width = Math.round(b * dpr); cv.height = Math.round(h * dpr); cv.style.height = h + "px";
    ctx.setTransform(cv.width / W, 0, 0, cv.height / H, 0, 0);
  }

  cv.addEventListener("pointerdown", function (e) {
    e.preventDefault();
    var r = cv.getBoundingClientRect();
    skjut((e.clientX - r.left) * W / r.width, (e.clientY - r.top) * H / r.height);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "p" || e.key === "P" || e.key === "Escape") paus(!s.paus);
  });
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
  visaOv("Bug Hunt",
    "Klicka eller tryck för att skjuta. Du har 3 skott per runda. Hinner en bugg ut ur bild mister du integritet, och det gör du också om du skjuter en patch. Tre förluster och systemet är infekterat." +
    (minskad ? " Du har valt minskad rörelse och spelet har snabba rörelser, så hoppa gärna över det." : "") +
    (s.rekord ? " Ditt rekord: " + s.rekord + "." : ""),
    "Spela", starta);
  ovKnapp.blur();
  window.requestAnimationFrame(varv);

  /* Enkel läsning av läget, bara för tester. */
  window.__bughunt = { stat: function () {
    return JSON.parse(JSON.stringify({ lage: s.lage, poang: s.poang, runda: s.runda, liv: s.liv, skott: s.skott, rekord: s.rekord, paus: s.paus,
      mal: s.mal.map(function (m) { return { typ: m.typ, x: m.x, y: m.y, dod: m.dod, flyr: m.flyr }; }) }));
  } };
})();
