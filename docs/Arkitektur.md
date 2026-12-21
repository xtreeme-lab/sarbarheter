# Arkitektur

## Princip
Sajten är helt statisk. `generate.py` hämtar öppna data, räknar ut risknivåer och skriver färdiga HTML-sidor till mappen `site/`. GitHub Actions kör det ungefär var 30:e minut och publicerar resultatet på GitHub Pages. Det finns ingen server, ingen databas och inga användarkonton.

## Datakällor
- **CISA KEV**: lista över sårbarheter som bevisligen utnyttjas (inklusive om de används i ransomware).
- **NVD (API 2.0)**: CVSS, beskrivningar och nya kritiska sårbarheter. API-nyckeln `NVD_API_KEY` är valfri men rekommenderas.
- **FIRST EPSS**: sannolikhet för utnyttjande inom 30 dagar.
- **CVE.org**: reserv när NVD saknar uppgifter.
- **CERT-SE** (RSS): rubriker och länkar till blixtmeddelanden och nyheter. Vi sparar bara rubrik, länk, källa och datum, aldrig brödtext.

## Risknivåer
Sajtens egen sammanfattning, beskriven för besökare i guiden "Så räknas risknivån" (`kunskap.py`, slug `risknivaer`):
- Utnyttjade: 1 poäng, +2 om ransomware, +2 om EPSS ≥ 50 % (+1 om ≥ 10 %), +2 om CVSS ≥ 9 (+1 om ≥ 7). Kritisk ≥ 5, Hög 3–4, Medel 2, Lägre 1.
- Ej bekräftat utnyttjade blir aldrig Kritisk: Hög om CVSS ≥ 9 eller EPSS ≥ 50 %, Medel om CVSS ≥ 7 eller EPSS ≥ 10 %, annars Lägre.

## Filer
| Fil eller mapp | Innehåll |
|---|---|
| `generate.py` | Huvudprogrammet: hämtar data, räknar, renderar alla sidor och flöden |
| `templates/` | Jinja2-mallar (autoescape på). `base.html` har meny, inställningsmeny och sidfot |
| `static/` | `style.css`, `app.js` (startsidan, filter, Era system, rapport), `tema.js` (färg och text), `kunskap.js` (sök), `statistik.js`, `nya-kritiska.js`, `spel.js` |
| `kunskap.py` | Alla guider i Kunskap, grupper, källor och fördjupningar |
| `nyheter.py`, `handelser.json` | Nyhetsflöden och källor för Nyheter |
| `nyheter_egna.json` | "Nytt på Sårbarheter.se" |
| `cvss.py`, `cwenamn.py`, `catalog.py`, `leverantorer.py`, `tillverkare.py`, `statdata.py` | Beräkning och data: CVSS och radar, CWE-namn, systemkatalog för "Berör er", tillverkare, statistik |
| `worker/` | Cloudflare Worker för veckobrevet (avstängt), se `worker/README.md` |
| `tools/`, `data/` | Verktyg och data för världskartan |
| `logo/` | Loggor och skisser |
| `tests/` | Enhetstester |
| `veckobrev.json` | Av/på för veckobrevsformuläret (`"pa": false`) |

## Utdata
Förutom HTML skriver bygget `feed.xml`, `feed-utnyttjade.xml`, `sarbarheter.csv`, `data.json`, `sitemap.xml` och `robots.txt`.

## Webbläsarkod
Vanlig JavaScript utan ramverk. Valda system och inställningar sparas bara lokalt i webbläsaren (`localStorage`: `sb_ui`, `sb_system`, `sb_tema`, `sb_typ`). Texter från data sätts med `textContent`. Det enda externa skriptet är Cloudflares besöksstatistik (utan cookies).

## Tema och utseende
Färger är CSS-variabler på `:root`. Teman är överskrivningar av variablerna: `html[data-tema="ljust|retro|svartvit|texttv"]`. Textstilar är `html[data-typ="serif|skrivmaskin|militar|tydlig"]`. Endast systemteckensnitt används.

## Testa
`python -m unittest discover -s tests`. Testerna täcker riskmodellen, produktnamn, katalogmatchning, nyheter, tillverkare, teman och Kunskap (länkar, grupper, källor).
