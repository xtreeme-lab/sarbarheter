# Bidra till Sårbarheter.se

Tack för att du vill hjälpa till. Sajten är en statisk sida som byggs av `generate.py`, och allt som visas ska kunna kontrolleras mot en öppen källa.

## Så gör du
1. Öppna gärna ett ärende först (Issues) om ändringen är stor, så att vi hinner prata om den.
2. Forka repot, gör en gren och skicka en pull request mot `main`. Ingen kan pusha direkt till `main` utan att vara tillagd som medarbetare.
3. Förklara kort vad som ändras och varför. Vid ändringar i det som syns: bifoga gärna en skärmbild.

## Köra lokalt
```
pip install -r requirements.txt
python generate.py --demo        # påhittad data, inget nätverk
cd site && python -m http.server 8000
python -m unittest discover -s tests
```
Testerna ska gå igenom innan du skickar in. Beroenden hålls till `requests`, `jinja2` och `markupsafe`.

## Riktlinjer
- **Svenska** i texter som visas. Skriv "ni" när vi vänder oss till företag. Skriv kort och enkelt.
- **Källor.** Fakta i guider och beskrivningar ska ha en länk till en primärkälla (CERT-SE, CISA, FIRST, NVD, MITRE med flera).
- **Ingen extern kod eller teckensnitt** som laddas från tredje part, och inga cookies. Sajten ska fungera utan JavaScript där det går.
- **Inga hemligheter i repot.** API-nycklar ligger bara som GitHub Secrets. Se `docs/Sakerhetsregler.md`.
- **Ingen automatisk återpublicering av andras texter.** Nyhetslistor visar bara rubrik, länk och källa.
- Större förändringar som besökare märker läggs in som ett inlägg i `nyheter_egna.json` (Nytt på Sårbarheter.se).

Hur man lägger till en guide eller ett tema står i `docs/Lagg-till-guide-eller-tema.md`.

## Licens
Repot har inte någon licens ännu. Det betyder att andra får läsa koden men inte återanvända den utan tillstånd. Du behåller rätten till det du bidrar med, men skicka bara in sådant du själv har rätt att dela.
