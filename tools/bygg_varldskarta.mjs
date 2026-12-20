/* Skapar data/varldskarta.json (länderformer som SVG-banor) till kartan på statistiksidan.
   Körs sällan, bara om kartan ska ändras. Resultatfilen checkas in, så bygget behöver varken Node eller kartdata.
   Källa: Natural Earth (naturalearthdata.com), 1:110m, public domain.
   Kör:  npm i d3-geo
         git clone --depth 1 https://github.com/nvkelso/natural-earth-vector.git
         node tools/bygg_varldskarta.mjs natural-earth-vector/geojson/ne_110m_admin_0_countries.geojson data/varldskarta.json */
import { readFileSync, writeFileSync } from "node:fs";
import { geoNaturalEarth1, geoPath } from "d3-geo";

const [, , inFil, utFil] = process.argv;
const W = 1000, H = 500;
const fc = JSON.parse(readFileSync(inFil, "utf8"));
fc.features = fc.features.filter((f) => f.properties.ADM0_A3 !== "ATA");   // utan Antarktis
const proj = geoNaturalEarth1().fitExtent([[4, 4], [W - 4, H - 4]], fc);
const bana = geoPath(proj).digits(1);

// Länderna som kan ha data får egen bana, övriga slås ihop till en enda bakgrundsbana
const EGNA = ["US", "CA", "GB", "DE", "FR", "CH", "NL", "SE", "DK", "FI", "CZ", "LV", "IL", "IN", "CN", "JP", "KR", "TW", "AU", "RU"];
const kod = (p) => (p.ADM0_A3 === "FRA" ? "FR" : p.ADM0_A3 === "TWN" ? "TW" : p.ISO_A2_EH);
const land = {}, bas = [];
for (const f of fc.features) {
  const d = bana(f);
  if (!d) continue;
  const k = kod(f.properties);
  if (EGNA.includes(k)) land[k] = d; else bas.push(d);
}
writeFileSync(utFil, JSON.stringify({ vb: [W, H], kalla: "Natural Earth, public domain", bas: bas.join(""), land }));
console.log("länder:", Object.keys(land).length, "bakgrund:", bas.length, "bytes:", JSON.stringify({ bas: bas.join(""), land }).length);
