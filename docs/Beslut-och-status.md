# Beslut och status

Uppdaterad 2026-12-21.

## Beslut
- **Målgrupp:** företag, i första hand små och medelstora. Privatpersoner prioriteras inte.
- **Öppet och gratis.** Första skärmen ska fungera både för den som vill ha snabb överblick (filter, sök) och för ett litet företag (vad berör oss, vad gör vi).
- **Inga konton, ingen betalning** i sajten nu.
- **Ingen AI-chatbot och ingen mobilapp** nu. Sajten ska fungera bra i mobil.
- **Varje rad ska gå att kontrollera mot en öppen källa.** Nyhetslistor visar bara rubrik, länk och källa.
- **Ingen tredjepartskod, inga cookies, inga externa teckensnitt.**
- **Risknivån är sajtens egen sammanfattning.** Att något utnyttjas ger inte automatiskt Kritisk. Förklaras på kortet och i guiden om risknivåer.
- **Språk:** naturlig svenska, "ni" mot företag. Engelska källor märks.
- Vi konkurrerar inte med CERT-SE:s tjänst ANTS (skanning av organisationens egna system) utan länkar till den.

## Byggt
- Startsida med filter, två listor (utnyttjas just nu och nya kritiska), Era system med "Berör er", Kopiera lägesbild och Skapa rapport (utskrift eller PDF).
- Sidor per CVE, tillverkare, Statistik, Nyheter, Alla nya kritiska, flöden (RSS, CSV, JSON).
- Kunskap: 16 guider i fyra grupper med sök, "Börja här", källor och fördjupning.
- Inställningar: fem färgteman och fem textstilar.
- CERT-SE-ruta med blixtmeddelanden.
- Sök- och sidstatistik via Cloudflare utan cookies, Search Console verifierad.

## Kvar att besluta eller göra
- Licens för repot (saknas, andra får bara läsa).
- Kontaktadress på sajten. Krävs för integritetstext, veckobrev och uppförandekod.
- Granskning av integritetstexten av en jurist före veckobrev.
- Veckobrevets uppsättning (Resend, D1, Worker).
- Fler guider: säkerhetskopior, NIS2 för små företag (kräver juridisk granskning).
- Attribution till MITRE/CVE enligt cve.org.
- Titta på sajten med riktiga data i några dagar innan fler funktioner läggs till.
