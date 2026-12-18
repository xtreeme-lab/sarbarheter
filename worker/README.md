# Veckobrev – mejltjänsten

En liten Cloudflare Worker med en D1-databas. Den tar emot anmälningar från sajten, skickar bekräftelsemejl,
och skickar veckobrev varje måndag (cron). Sajten visar formuläret först när `veckobrev.json` har `"pa": true`.

## Så sätter du upp den
1. **Resend** (e-postutskick, gratis nivå): skapa konto på resend.com, lägg till domänen `xn--srbarheter-15a.se` under *Domains* och lägg in de DNS-poster Resend visar i Cloudflare (DNS only). Skapa en *API key* med rättigheten *Sending access*. Dela den aldrig i chatten.
2. **Databas**: Cloudflare > *Storage & databases* > *D1* > *Create database*, namn `sarbarheter`. Kopiera *Database ID* till `database_id` i `wrangler.toml` (det är inte hemligt).
3. **Worker**: Cloudflare > *Workers & Pages* > *Create application* > *Import a repository* > välj `sarbarheter`, *Root directory* `worker`, deploy-kommando `npx wrangler deploy`.
4. **Hemlig nyckel**: Worker > *Settings* > *Variables and Secrets* > *Add* > typ *Secret*, namn `RESEND_API_KEY`, värde = nyckeln från Resend.
5. Sätt `"pa": true` i `veckobrev.json` och pusha, så visas formuläret.

Tabellen skapas automatiskt vid första anmälan.

## Bra att veta
- Gratis: högst 3 system per adress, bara kritiska och höga sårbarheter, ett mejl i veckan, inget mejl veckor utan träffar.
- Dubbel bekräftelse: ingen får brev innan länken i bekräftelsemejlet klickats. Obekräftade adresser raderas efter 7 dagar.
- Spärr mot missbruk: högst `MAX_PER_TIMME` bekräftelsemejl per timme, dolt fält för bottar.
- Gratisversionen av Workers tillåter ca 4 500 mottagare per utskick. Därefter behövs betalplan (några dollar i månaden) eller ändring i koden.
- Ändra systemen för en adress: avsluta via länken i mejlet och anmäl igen.
