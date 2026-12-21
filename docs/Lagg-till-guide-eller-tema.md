# Lägg till en guide eller ett tema

## Ny guide i Kunskap
1. Öppna `kunskap.py` och lägg till en post sist i listan `SIDOR` med fälten `slug`, `titel`, `kort`, `beskrivning`, `ingress`, `sektioner` och `rel`.
   - `sektioner` är en lista med `(rubrik, [stycken])`. Styckena är HTML. Länka mellan guider med `href="../annan-slug/"`.
   - `rel` är en lista med slugar som visas under "Läs mer".
2. Lägg guiden i en grupp i `GRUPPER` (exakt en), och vid behov i `BORJA_HAR`.
3. Lägg `KALLOR` (lista med text och https-adress), och gärna `DJUPARE` (hopfälld fördjupning). `KONTROLLERAD` sätts till dagens datum när ni har gått igenom texten mot källorna.
4. Fakta ska ha en primärkälla. Juridiska ämnen ska granskas av en jurist.
5. Kör `python -m unittest discover -s tests`. Testerna kontrollerar att länkar pekar på riktiga guider och att varje guide ligger i exakt en grupp.
6. Lägg ett inlägg överst i `nyheter_egna.json` med `datum`, `rubrik`, `text` och `lank` (till exempel `kunskap/`).
7. Pusha. Bygget publicerar guiden och lägger den i sitemap.

## Nytt tema eller ny textstil
- Färgteman ligger i `static/style.css` som `html[data-tema="namn"]` och skriver över CSS-variablerna från `:root`.
- Lägg till tema-namnet i skriptet i `<head>` i `templates/base.html` (den reguljära uttrycket), i inställningsmenyn (radioknapparna) och i `static/tema.js`.
- Kort, radar och logotyp har egna variabler (`--kort-*`, `--kc-*`, `--logo-*`). Testet i `tests/test_tema.py` kontrollerar att varje tema sätter samma grundvariabler.
- Textstilar är `html[data-typ="namn"]`. Använd bara systemteckensnitt.
- Kontrollera i Chromium på dator och mobil att sidan ser rätt ut i alla teman, och att Standardläget är oförändrat.

## Nytt i "Nytt på Sårbarheter.se"
Lägg alltid ett inlägg i `nyheter_egna.json` vid större förändringar som besökare märker, med en länk till rätt sida.
