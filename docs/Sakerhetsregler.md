# Säkerhetsregler

## Det här får aldrig hamna i repot
- API-nycklar och tokens (NVD, Resend, och eventuella framtida betaltjänster). De ligger som GitHub Secrets eller Worker-hemligheter.
- Lösenord, privata nycklar, personuppgifter eller adresslistor.
- Nycklar får inte heller skrivas i ärenden, pull requests eller chattar. Har en nyckel delats av misstag: återkalla den och skapa en ny.

Cloudflare Web Analytics-token i sidan är inte hemlig.

## Kod
- Mallar använder Jinja2 med autoescape. `|safe` används bara på vår egen guide-text och på JSON-LD där `</` är kringgått.
- JavaScript sätter text med `textContent`, aldrig `innerHTML` på data från källor.
- Externa länkar har `rel="noopener noreferrer"`.
- Inga tredjepartsskript utöver Cloudflare Web Analytics.
- Arbetsflödet har minimala rättigheter.

## Konton
- Tvåstegsverifiering på GitHub, Cloudflare och Loopia.
- Branch protection på `main`. Medarbetare får Write, inte Admin.
- Godkänn inte tredjepartstjänster som begär bred åtkomst till Cloudflare- eller GitHub-kontot utan att veta vad de gör.

## Innehåll
- Namnge inte drabbade organisationer från ransomware-läckor utan juridisk bedömning.
- Kopiera inte andras artiklar. Visa rubrik, länk och källa.
- Guider om juridik (till exempel NIS2) ska ha myndighetskällor, tydligt säga att de inte är juridisk rådgivning och granskas av någon med juridisk kunskap.

Se även [SECURITY.md](../SECURITY.md) för hur man rapporterar ett fel.
