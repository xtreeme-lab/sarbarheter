# Sårbarheter.se

Statisk sajt som visar bekräftat utnyttjade sårbarheter (CISA KEV) och nya kritiska sårbarheter (NVD) med CVSS (NVD) och EPSS (FIRST).
`generate.py` bygger mappen `site/`, GitHub Actions kör det var 30:e minut och publicerar på GitHub Pages.

Dokumentation finns i mappen [`docs/`](docs/Home.md). Se även [CONTRIBUTING.md](CONTRIBUTING.md) och [SECURITY.md](SECURITY.md).

## Testa på din egen dator
1. Installera Python 3.10+ och kör `pip install -r requirements.txt`
2. `python generate.py --demo` (påhittad data, inget nätverk)
3. `cd site` och `python -m http.server 8000`, öppna http://localhost:8000

## Publicera (en gång)
1. På GitHub, i repot `sarbarheter`: **Add file > Upload files**. Dra in ALLA filer och mappar från zip-filen.
   Mappen `.github` är dold i Utforskaren: visa dolda filer, annars laddas inte bygget upp.
2. **Settings > Pages > Source: GitHub Actions**.
3. (Rekommenderas) skaffa en gratis NVD-nyckel på https://nvd.nist.gov/developers/request-an-api-key och lägg den under
   **Settings > Secrets and variables > Actions > New repository secret**, namn `NVD_API_KEY`.
   Skriv ALDRIG nyckeln i någon fil.
4. **Actions**-fliken: kör "Bygg och publicera sajten" med *Run workflow*. Därefter sköts det automatiskt.

## Domänen
Under **Settings > Pages > Custom domain** anger du `xn--srbarheter-15a.se` (sårbarheter.se). Peka DNS dit (Cloudflare eller Loopia):
CNAME `www` till `<ditt-användarnamn>.github.io`, samt A-poster för rotdomänen enligt GitHubs guide.
Låt sarbarheter.se vidarebefordra till huvuddomänen.

## Att göra
- Läs igenom texterna Om och Integritet innan ni lanserar.
- Senare: e-postaviseringar, konton och betalning.

## Tester

`python -m unittest discover -s tests -v` kör kontroller av riskmodellen, produktnamn, CERT-SE-flödet och katalogmatchningen. Inga extra beroenden.
