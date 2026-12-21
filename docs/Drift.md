# Drift

## Bygge och publicering
- Arbetsflödet `.github/workflows/build.yml` kör vid push till `main`, manuellt och enligt schema (`*/30 * * * *`).
- Steg: checkout, Python 3.12, `pip install -r requirements.txt`, återställ NVD-cache, `python generate.py`, ladda upp `site/` och publicera med Pages.
- Rättigheter: `contents: read`, `pages: write`, `id-token: write`. Mer behövs inte.
- Följ bygget under fliken **Actions**. Misslyckas ett bygge ligger den senaste publicerade versionen kvar.
- Bygget går vidare utan NVD- eller EPSS-data om de ligger nere, så en tillfälligt kort lista kan förekomma.

## Hemligheter
| Namn | Var | Används till |
|---|---|---|
| `NVD_API_KEY` | GitHub: Settings → Secrets and variables → Actions | Högre gräns mot NVD |
| `RESEND_API_KEY` | Cloudflare Worker: Settings → Variables and Secrets (typ Secret) | Veckobrev, endast om det slås på |

Skriv aldrig en nyckel i en fil, ett ärende eller en chatt. Se [Säkerhetsregler](Sakerhetsregler.md).

## Domän och DNS
- Domänen registreras hos Loopia. DNS ligger hos Cloudflare (Free).
- Posterna för `sårbarheter.se` är **DNS only** (grått moln), eftersom GitHub Pages utfärdar certifikatet.
- Under Settings → Pages anges egen domän `xn--srbarheter-15a.se` och "Enforce HTTPS".
- En TXT-post på `@` verifierar domänen i Google Search Console. **Ta inte bort den.**
- `sarbarheter.se` (utan å) ska omdirigera (301) till huvuddomänen med en Cloudflare-regel.
- Cloudflare Web Analytics är på (utan cookies).

## Veckobrev (avstängt)
Koden finns i `worker/` men formuläret visas inte förrän `veckobrev.json` har `"pa": true`. Före lansering ska integritetstexten kompletteras och granskas av en jurist. Stegen står i `worker/README.md`.

## Rutiner att kontrollera
- Schemalagda körningar i publika repon kan stängas av efter lång tid utan aktivitet. Kontrollera att bygget fortfarande körs.
- Uppdatera versionerna av Actions (`checkout`, `setup-python`, `cache`, `upload-pages-artifact`, `deploy-pages`) då och då.
- Kontrollera byggloggen efter rader som "Händelser: N rubriker från M källor".
- Aktivera tvåstegsverifiering på GitHub, Cloudflare och Loopia.
- Rekommenderat skydd för `main`: kräv pull request före sammanslagning, och ge medarbetare rollen Write, inte Admin.
