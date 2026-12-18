// Sårbarheter.se – veckobrev. Cloudflare Worker + D1. Inga beroenden.
// Rutter: POST /prenumerera, GET /bekrafta?t=, GET|POST /avsluta?t=. Veckobrevet skickas av cron (scheduled).

const MAX_SYSTEM = 3;                 // gratis: högst 3 system per adress
const BEKRAFTA_PAUS_MS = 10 * 60 * 1000;
let schemaKlar = false;

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    try {
      if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(req, env) });
      if (url.pathname === "/prenumerera" && req.method === "POST") return await prenumerera(req, env);
      if (url.pathname === "/bekrafta" && req.method === "GET") return await bekrafta(url, env);
      if (url.pathname === "/avsluta") return await avsluta(req, url, env);
      if (url.pathname === "/") return new Response("Sårbarheter.se API", { headers: { "content-type": "text/plain; charset=utf-8" } });
      return new Response("Hittades inte", { status: 404 });
    } catch (e) {
      console.log("Fel:", e && e.stack || e);
      return json({ fel: "Något gick fel. Försök igen om en stund." }, 500, req, env);
    }
  },
  async scheduled(_ev, env, ctx) { ctx.waitUntil(skickaVeckobrev(env)); },
};

/* ---------- hjälp ---------- */
function cors(req, env) {
  const o = req.headers.get("Origin") || "";
  const ok = [env.SITE_URL, "https://www." + env.SITE_URL.replace(/^https?:\/\//, "")];
  const h = { "Vary": "Origin", "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "content-type" };
  if (ok.includes(o)) h["Access-Control-Allow-Origin"] = o;
  return h;
}
function json(obj, status, req, env) {
  return new Response(JSON.stringify(obj), { status: status || 200, headers: { "content-type": "application/json; charset=utf-8", ...cors(req, env) } });
}
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
function slump() { const b = new Uint8Array(24); crypto.getRandomValues(b); return Array.from(b, x => x.toString(16).padStart(2, "0")).join(""); }
const nu = () => new Date().toISOString();
const SYSTEM_RE = /^(?:[a-z0-9_-]{1,30}|v:[a-z0-9 ._&+\-]{1,60})$/;
const EPOST_RE = /^[^\s@]{1,64}@[^\s@]{1,190}\.[^\s@]{2,}$/;

async function schema(env) {
  if (schemaKlar) return;
  await env.DB.prepare(`CREATE TABLE IF NOT EXISTS subscribers (
    id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL UNIQUE, systems TEXT NOT NULL,
    token TEXT NOT NULL UNIQUE, confirmed INTEGER NOT NULL DEFAULT 0, pro_intresse INTEGER NOT NULL DEFAULT 0,
    created TEXT NOT NULL, confirmed_at TEXT, last_mail TEXT, last_sent TEXT)`).run();
  schemaKlar = true;
}

async function skickaMejl(env, mejl) {
  if (!env.RESEND_API_KEY) { console.log("RESEND_API_KEY saknas, mejl skickas inte"); return false; }
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST", headers: { Authorization: "Bearer " + env.RESEND_API_KEY, "content-type": "application/json" },
    body: JSON.stringify({ from: env.FROM, ...mejl }),
  });
  if (!r.ok) console.log("Resend fel", r.status, await r.text());
  return r.ok;
}

/* ---------- anmälan ---------- */
async function prenumerera(req, env) {
  let b; try { b = await req.json(); } catch { return json({ fel: "Ogiltig begäran." }, 400, req, env); }
  if (b.webbplats) return json({ ok: true }, 200, req, env);            // honeypot: bottar fyller i dolt fält
  const email = String(b.email || "").trim().toLowerCase();
  if (email.length > 254 || !EPOST_RE.test(email)) return json({ fel: "Kontrollera e-postadressen." }, 400, req, env);
  let sys = Array.isArray(b.system) ? b.system.map(s => String(s).trim().toLowerCase()) : [];
  sys = [...new Set(sys)];
  if (!sys.length) return json({ fel: "Välj minst ett system." }, 400, req, env);
  if (sys.length > MAX_SYSTEM) return json({ fel: `Gratis ingår högst ${MAX_SYSTEM} system.` }, 400, req, env);
  if (!sys.every(s => SYSTEM_RE.test(s))) return json({ fel: "Ogiltigt system." }, 400, req, env);
  const pro = b.pro ? 1 : 0;

  await schema(env);
  const timme = new Date(Date.now() - 3600e3).toISOString();
  const { n } = await env.DB.prepare("SELECT COUNT(*) AS n FROM subscribers WHERE last_mail > ?").bind(timme).first();
  if (n >= Number(env.MAX_PER_TIMME || 100)) return json({ fel: "Många anmäler sig just nu. Försök igen om en stund." }, 429, req, env);

  const finns = await env.DB.prepare("SELECT * FROM subscribers WHERE email = ?").bind(email).first();
  let token;
  if (finns) {
    // Svara likadant oavsett (avslöjar inte vem som redan är anmäld). Ändrar inget för redan bekräftade adresser.
    if (finns.confirmed || Date.now() - Date.parse(finns.last_mail || finns.created) < BEKRAFTA_PAUS_MS) return json({ ok: true }, 200, req, env);
    token = finns.token;
    await env.DB.prepare("UPDATE subscribers SET systems = ?, pro_intresse = ?, last_mail = ? WHERE id = ?")
      .bind(JSON.stringify(sys), pro, nu(), finns.id).run();
  } else {
    token = slump();
    await env.DB.prepare("INSERT INTO subscribers (email, systems, token, pro_intresse, created, last_mail) VALUES (?, ?, ?, ?, ?, ?)")
      .bind(email, JSON.stringify(sys), token, pro, nu(), nu()).run();
  }
  const lank = `${env.API_URL}/bekrafta?t=${token}`;
  await skickaMejl(env, {
    to: [email], subject: "Bekräfta din anmälan till Sårbarheter.se",
    text: `Hej!\n\nNågon (förhoppningsvis du) har anmält den här adressen till veckobrevet från Sårbarheter.se.\n\nBekräfta anmälan här:\n${lank}\n\nOm det inte var du kan du ignorera det här mejlet, så sker ingenting.\n\nSårbarheter.se`,
    html: `<p>Hej!</p><p>Någon (förhoppningsvis du) har anmält den här adressen till veckobrevet från Sårbarheter.se.</p>` +
          `<p><a href="${esc(lank)}"><b>Bekräfta anmälan</b></a></p><p>Om det inte var du kan du ignorera det här mejlet, så sker ingenting.</p><p>Sårbarheter.se</p>`,
  });
  return json({ ok: true }, 200, req, env);
}

function tillSidan(env, sida) { return Response.redirect(`${env.SITE_URL}/veckobrev/${sida}/`, 302); }

async function bekrafta(url, env) {
  const t = url.searchParams.get("t") || "";
  if (!/^[a-f0-9]{48}$/.test(t)) return tillSidan(env, "ogiltig");
  await schema(env);
  const r = await env.DB.prepare("UPDATE subscribers SET confirmed = 1, confirmed_at = COALESCE(confirmed_at, ?) WHERE token = ?").bind(nu(), t).run();
  return tillSidan(env, r.meta && r.meta.changes ? "bekraftad" : "ogiltig");
}

async function avsluta(req, url, env) {
  const t = url.searchParams.get("t") || "";
  if (/^[a-f0-9]{48}$/.test(t)) { await schema(env); await env.DB.prepare("DELETE FROM subscribers WHERE token = ?").bind(t).run(); }
  if (req.method === "POST") return new Response("ok");                 // one-click (List-Unsubscribe-Post)
  return tillSidan(env, /^[a-f0-9]{48}$/.test(t) ? "avslutad" : "ogiltig");
}

/* ---------- veckobrev ---------- */
function beror(i, sys) {
  const lev = (i.vendor || "").toLowerCase();
  return sys.some(s => s.startsWith("v:") ? lev === s.slice(2) : (i.taggar || []).includes(s));
}

export function byggBrev(poster, env, mottagare, grans) {
  const sys = JSON.parse(mottagare.systems);
  const lista = poster.filter(i => beror(i, sys))
    .sort((a, b) => (b.kev - a.kev) || (a.niva - b.niva) || String(b.date).localeCompare(String(a.date))).slice(0, 10);
  if (!lista.length) return null;
  const avs = `${env.API_URL}/avsluta?t=${mottagare.token}`;
  const rad = i => ({
    t: `${i.kev ? "UTNYTTJAS" : "Ej bekräftat utnyttjad"} · ${i.niva_text} · ${i.vendor} ${i.product} · ${i.cve} · CVSS ${i.score_txt}\n${(i.name || "").slice(0, 160)}\n${env.SITE_URL}/cve/${i.cve}/`,
    h: `<p style="margin:0 0 14px"><b>${esc(i.vendor)} ${esc(i.product)}</b> · ${esc(i.cve)}<br>` +
       `<span style="color:${i.kev ? "#b42318" : "#555"}">${i.kev ? "UTNYTTJAS" : "Ej bekräftat utnyttjad"}</span> · ${esc(i.niva_text)} · CVSS ${esc(i.score_txt)}<br>` +
       `${esc((i.name || "").slice(0, 160))}<br><a href="${esc(env.SITE_URL)}/cve/${esc(i.cve)}/">Läs mer och se vad ni bör göra</a></p>`,
  });
  const rader = lista.map(rad);
  const rubrik = `${lista.length} ${lista.length === 1 ? "sårbarhet" : "sårbarheter"} som berör era system`;
  return {
    subject: `Sårbarheter.se: ${rubrik}`,
    text: `${rubrik} (kritiska och höga sedan ${grans}):\n\n${rader.map(r => r.t).join("\n\n")}\n\nDetta är en automatisk sammanställning av öppna data och ersätter inte egen bedömning. Följ tillverkarens anvisningar.\n\nAvsluta prenumerationen: ${avs}\n`,
    html: `<div style="font-family:Arial,sans-serif;max-width:600px;font-size:15px;line-height:1.45"><h2 style="font-size:18px">${esc(rubrik)}</h2>` +
          `<p style="color:#555">Kritiska och höga sårbarheter sedan ${esc(grans)} för de system du valt.</p>${rader.map(r => r.h).join("")}` +
          `<hr><p style="color:#777;font-size:12px">Automatisk sammanställning av öppna data. Ersätter inte egen bedömning; följ tillverkarens anvisningar.<br>` +
          `<a href="${esc(avs)}">Avsluta prenumerationen</a></p></div>`,
    headers: { "List-Unsubscribe": `<${avs}>`, "List-Unsubscribe-Post": "List-Unsubscribe=One-Click" },
  };
}

async function skickaVeckobrev(env) {
  await schema(env);
  await env.DB.prepare("DELETE FROM subscribers WHERE confirmed = 0 AND created < ?").bind(new Date(Date.now() - 7 * 864e5).toISOString()).run();
  const r = await fetch(`${env.SITE_URL}/data.json`, { cf: { cacheTtl: 0 } });
  if (!r.ok) { console.log("Kunde inte läsa data.json", r.status); return; }
  const data = await r.json();
  if (data.demo) return;
  const grans = new Date(Date.now() - 7 * 864e5).toISOString().slice(0, 10);
  const nya = (data.sarbarheter || []).filter(i => i.niva <= 2 && String(i.date || i.pub_sort || "").slice(0, 10) >= grans);
  if (!nya.length) return;
  const { results } = await env.DB.prepare("SELECT id, email, systems, token FROM subscribers WHERE confirmed = 1").all();
  const mejl = [], skickade = [];
  for (const m of results || []) {
    const b = byggBrev(nya, env, m, grans);
    if (b) { mejl.push({ from: env.FROM, to: [m.email], ...b }); skickade.push(m.id); }
  }
  let antal = 0;
  for (let i = 0; i < mejl.length && i < 4500; i += 100) {          // max 45 anrop (gräns för gratis-Workers: 50)
    const res = await fetch("https://api.resend.com/emails/batch", {
      method: "POST", headers: { Authorization: "Bearer " + env.RESEND_API_KEY, "content-type": "application/json" },
      body: JSON.stringify(mejl.slice(i, i + 100)),
    });
    if (res.ok) antal += Math.min(100, mejl.length - i); else console.log("Resend batch-fel", res.status, await res.text());
  }
  console.log(`Veckobrev: ${nya.length} nya poster, skickade ${antal} av ${mejl.length} mejl`);
}
