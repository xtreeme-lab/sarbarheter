"""Kunskapsbanken: korta förklaringssidor på svenska. Innehållet är vårt eget och skrivs som HTML-textstycken.
Håll det kort, korrekt och med länk till källan. Ändra här, inte i mallen."""

SIDOR = [
    {
        "slug": "cvss",
        "titel": "Vad är CVSS?",
        "kort": "Skalan 0–10 för hur allvarlig en sårbarhet är i sig.",
        "beskrivning": "CVSS är ett betyg från 0 till 10 som beskriver hur allvarlig en sårbarhet är tekniskt. Så läser du det och vad det inte säger.",
        "ingress": "CVSS (Common Vulnerability Scoring System) är ett betyg från 0 till 10 som beskriver hur allvarlig en sårbarhet är <i>tekniskt</i>.",
        "sektioner": [
            ("Skalan", [
                "Betyget delas in i fyra nivåer: <b>Låg</b> (0,1–3,9), <b>Medel</b> (4,0–6,9), <b>Hög</b> (7,0–8,9) och <b>Kritisk</b> (9,0–10,0).",
                "Betyget räknas ut från hur sårbarheten kan nås (till exempel över internet utan inloggning), hur svår den är att utnyttja och vad en angripare kan göra med den: läsa, ändra eller stänga ner.",
            ]),
            ("Vad CVSS inte säger", [
                "CVSS säger inget om <b>hur sannolikt det är</b> att någon faktiskt utnyttjar sårbarheten. Många sårbarheter med högt betyg utnyttjas aldrig, och en del med medelbetyg används i verkliga attacker.",
                "Därför tittar Sårbarheter.se också på om sårbarheten <a href=\"../cisa-kev/\">bekräftats utnyttjad</a> och på <a href=\"../epss/\">EPSS</a>. Se <a href=\"../../om/\">hur risknivån räknas ut</a>.",
            ]),
            ("Version och källa", [
                "Vi visar det betyg som NVD (USA:s nationella sårbarhetsdatabas) anger. Betyget kan sakna eller ändras när analysen uppdateras. Det finns flera versioner av CVSS (till exempel 3.1 och 4.0), och betyg från olika versioner går inte att jämföra rakt av.",
                "Källa: <a href=\"https://www.first.org/cvss/\" target=\"_blank\" rel=\"noopener noreferrer\">FIRST, CVSS</a>.",
            ]),
        ],
        "rel": ["epss", "cisa-kev", "patcha"],
    },
    {
        "slug": "epss",
        "titel": "Vad är EPSS?",
        "kort": "Sannolikheten att en sårbarhet utnyttjas den närmaste månaden.",
        "beskrivning": "EPSS är en uppskattad sannolikhet att en sårbarhet utnyttjas inom 30 dagar. Så läser du procent och percentil.",
        "ingress": "EPSS (Exploit Prediction Scoring System) är en statistisk uppskattning av hur sannolikt det är att en sårbarhet utnyttjas av angripare under de kommande 30 dagarna.",
        "sektioner": [
            ("Hur du läser det", [
                "<b>Procent:</b> EPSS på 12 % betyder att modellen uppskattar 12 procents chans att sårbarheten utnyttjas inom 30 dagar. De allra flesta sårbarheter har under 1 %.",
                "<b>Percentil:</b> visar hur sårbarheten ligger till jämfört med alla andra. Percentil 95 betyder att 95 % av alla sårbarheter har lägre EPSS. Den kan se hög ut även när procenten är låg.",
            ]),
            ("Begränsningar", [
                "EPSS är en <b>uppskattning</b>, inte ett facit. Värdet ändras över tid, och en ny sårbarhet kan ha lågt värde de första dagarna. Om sårbarheten redan <a href=\"../cisa-kev/\">bekräftats utnyttjad</a> väger det tyngre än EPSS.",
                "EPSS säger inget om hur illa det blir hos just er. Det gör inte heller <a href=\"../cvss/\">CVSS</a>. Använd dem tillsammans.",
            ]),
            ("Källa", [
                "EPSS tas fram av FIRST och uppdateras dagligen. Källa: <a href=\"https://www.first.org/epss/\" target=\"_blank\" rel=\"noopener noreferrer\">FIRST, EPSS</a>.",
            ]),
        ],
        "rel": ["cvss", "cisa-kev", "patcha"],
    },
    {
        "slug": "cisa-kev",
        "titel": "Vad är CISA:s lista över utnyttjade sårbarheter (KEV)?",
        "kort": "Listan över sårbarheter som bevisligen används av angripare.",
        "beskrivning": "CISA KEV är en lista över sårbarheter som bekräftats utnyttjas i verkliga attacker. Vad den betyder, och vad den inte täcker.",
        "ingress": "KEV (Known Exploited Vulnerabilities) är en lista som den amerikanska myndigheten CISA för över sårbarheter där det finns belägg för att angripare utnyttjar dem i verkliga attacker.",
        "sektioner": [
            ("Varför den är viktig", [
                "En sårbarhet på listan är inte bara teoretiskt farlig. Någon använder den redan. Därför bör sådana sårbarheter åtgärdas först, i första hand på system som är nåbara från internet.",
                "Amerikanska civila myndigheter måste åtgärda posterna på listan inom en angiven tid, en tidsfrist. Listan är offentlig och används över hela världen som ett urval av det som är mest brådskande. Den är inte ett svenskt krav.",
            ]),
            ("Vad den inte täcker", [
                "Listan är <b>inte komplett</b>. En sårbarhet som utnyttjas men inte finns på listan kan fortfarande vara farlig, och nya sårbarheter hamnar där först när CISA fått belägg. Därför visar Sårbarheter.se också nya kritiska sårbarheter som <i>ännu inte</i> bekräftats utnyttjade, tydligt märkta.",
                "Listan säger inte heller om det berör just era system. Använd <a href=\"../../#mitt\">Era system</a> för att se vad som kan gälla er.",
            ]),
            ("Datum och USA-frist", [
                "På Sårbarheter.se visas datumet då posten lades till på CISA:s lista för sådant som utnyttjas. Sårbarheten kan vara äldre än så. Då märks den med årtalet, till exempel \"CVE 2024\".",
                "På varje sårbarhet står CISA:s tidsfrist. Den gäller amerikanska myndigheter och är inget krav för svenska företag. Står det \"USA-frist passerad\" har tiden gått ut. Det betyder inte att något har hänt hos er, bara att CISA ansåg att det var brådskande.",
                "Källa: <a href=\"https://www.cisa.gov/known-exploited-vulnerabilities-catalog\" target=\"_blank\" rel=\"noopener noreferrer\">CISA, Known Exploited Vulnerabilities Catalog</a>.",
            ]),
        ],
        "rel": ["ransomware", "patcha", "epss"],
    },
    {
        "slug": "ransomware",
        "titel": "Ransomware och sårbarheter",
        "kort": "Vad märkningen RANSOMWARE betyder och vad du gör.",
        "beskrivning": "Märkningen RANSOMWARE betyder att CISA känner till att sårbarheten använts i ransomware-kampanjer. Vad du bör göra.",
        "ingress": "Ransomware är skadlig kod som krypterar ett företags filer och sedan kräver pengar för att låsa upp dem. Angripare kommer ofta in genom sårbarheter i system som är nåbara från internet.",
        "sektioner": [
            ("Vad märkningen betyder", [
                "RANSOMWARE på ett kort betyder att CISA anger att sårbarheten <b>är känd för att ha använts i ransomware-kampanjer</b>. Fältet är satt av CISA och kan ändras över tid. Saknas märkningen betyder det inte att sårbarheten är ofarlig, bara att CISA inte angett något.",
                "Sårbarheter med ransomware-koppling ger extra poäng i vår risknivå.",
            ]),
            ("Det här gör ni", [
                "Uppdatera eller stäng av det berörda systemet så snart som möjligt, se <a href=\"../patcha/\">hur ni patchar</a>.",
                "Kontrollera att ni har <b>säkerhetskopior som inte nås från vanliga nätverket</b> och att ni har prövat att återställa från dem. Angripare stjäl också ofta uppgifter innan de krypterar och hotar sedan att publicera dem, så backup räcker inte ensam.",
                "Ha inloggning med tvåfaktor på fjärråtkomst och e-post, och begränsa vilka som är administratörer.",
                "Om ni misstänker intrång: se <a href=\"../intrang/\">vad ni gör om ni blivit drabbade</a> och CERT-SE:s sida för vägledning och rapportering.",
            ]),
            ("Källor", [
                "<a href=\"https://www.cert.se/\" target=\"_blank\" rel=\"noopener noreferrer\">CERT-SE</a> och <a href=\"https://www.cisa.gov/stopransomware\" target=\"_blank\" rel=\"noopener noreferrer\">CISA, #StopRansomware</a>.",
            ]),
        ],
        "rel": ["intrang", "cisa-kev", "patcha", "cvss"],
    },
    {
        "slug": "patcha",
        "titel": "Så patchar ett litet företag, i rätt ordning",
        "kort": "En enkel arbetsordning när en kritisk sårbarhet dyker upp.",
        "beskrivning": "En enkel arbetsordning för små företag: ta reda på vad ni har, börja med det som utnyttjas och är nåbart från internet, och kontrollera efteråt.",
        "ingress": "Ni behöver inte åtgärda allt på en gång. Det viktiga är att göra det rätta först.",
        "sektioner": [
            ("1. Ta reda på vad ni har", [
                "Skriv en enkel lista: brandvägg och VPN, e-postserver, webbplats, fjärråtkomst, servrar, datorer och backup. Ni kan inte rätta det ni inte vet att ni har. Använd <a href=\"../../#mitt\">Era system</a> för att se vad som berör er.",
            ]),
            ("2. Ta det som utnyttjas och är nåbart från internet först", [
                "Börja med sårbarheter som <a href=\"../cisa-kev/\">bekräftats utnyttjade</a> i system som kan nås utifrån, som brandväggar, VPN, e-post och fjärråtkomst. Därefter nya kritiska sårbarheter i samma typ av system. Sist sådant som bara finns på interna datorer.",
            ]),
            ("3. Uppdatera eller begränsa", [
                "Installera tillverkarens uppdatering. Finns ingen ännu, följ tillverkarens tillfälliga råd: stäng av funktionen, begränsa åtkomsten från internet eller sätt upp en regel som blockerar. Finns ingen åtgärd alls och produkten inte längre får stöd: byt ut den eller ta bort den från internet.",
                "Testa gärna uppdateringen på ett mindre system först om ni har ett, men dröj inte med sådant som utnyttjas redan.",
            ]),
            ("4. Kontrollera efteråt", [
                "Kontrollera att versionen verkligen är uppdaterad. Titta i loggarna efter ovanliga inloggningar eller nya användare, särskilt från tiden innan ni uppdaterade. Utnyttjades sårbarheten redan hos er är en uppdatering inte nog.",
            ]),
            ("5. Gör det till en rutin", [
                "Sätt av en fast stund varje vecka. Slå på automatiska uppdateringar där det går och prenumerera på <a href=\"../../om/#floden\">flödet</a> eller följ CERT-SE:s meddelanden. Den här sidan är allmän vägledning. Följ alltid tillverkarens egna anvisningar.",
            ]),
        ],
        "rel": ["ordlista", "intrang", "ransomware", "cisa-kev"],
    },
    {
        "slug": "risknivaer",
        "titel": "Så räknas risknivån på Sårbarheter.se",
        "kort": "Hur vi sätter nivån Kritisk, Hög, Medel eller Lägre.",
        "beskrivning": "Så räknar Sårbarheter.se ut risknivån: poäng för utnyttjande, ransomware, EPSS och CVSS, och varför nya sårbarheter aldrig blir Kritiska förrän utnyttjande är bekräftat.",
        "ingress": "Risknivån är sajtens egen sammanfattning av hur bråttom en sårbarhet är i förhållande till de andra. Den är inte en standard och ersätter inte tillverkarens anvisningar.",
        "sektioner": [
            ("Sårbarheter som bekräftats utnyttjade", [
                "Alla sårbarheter märkta <b>Utnyttjas</b> används redan i verkligheten, annars skulle de inte finnas på <a href=\"../cisa-kev/\">CISA:s lista</a>. Nivån visar hur bråttom det är jämfört med de andra på listan.",
                "Varje post får <b>1 poäng</b>. Dessutom <b>+2</b> om den används av ransomware, <b>+2</b> om <a href=\"../epss/\">EPSS</a> är minst 50 % (<b>+1</b> vid minst 10 %) och <b>+2</b> om <a href=\"../cvss/\">CVSS</a> är minst 9,0 (<b>+1</b> vid minst 7,0). Saknas CVSS-betyget räknas det inte med.",
                "<b>Kritisk</b> är 5 poäng eller mer, <b>Hög</b> 3–4, <b>Medel</b> 2 och <b>Lägre</b> 1.",
            ]),
            ("Nya kritiska som ännu inte bekräftats utnyttjade", [
                "Det är nya sårbarheter med CVSS 9,0 eller högre, publicerade de senaste två veckorna, som CISA inte lagt på sin lista. De får <b>aldrig nivån Kritisk</b>, men <b>Hög</b> om CVSS är minst 9,0 eller EPSS minst 50 %, annars Medel eller Lägre.",
                "Läggs de senare till på CISA:s lista blir de \"Utnyttjas\" och räknas om.",
            ]),
            ("Varför en utnyttjad sårbarhet kan få låg nivå", [
                "En sårbarhet som utnyttjas men har lågt CVSS, låg EPSS och ingen känd ransomware-koppling kan få nivån Medel eller Lägre. Då är den fortfarande utnyttjad och bör åtgärdas, men den är mindre bråttom än en kritisk. Under varje post står en mening som förklarar varför nivån inte är högre.",
            ]),
        ],
        "rel": ["cvss", "epss", "cisa-kev"],
    },
    {
        "slug": "zero-day",
        "titel": "Vad är en zero-day?",
        "kort": "En sårbarhet som utnyttjas innan det finns en rättning.",
        "beskrivning": "En zero-day är en sårbarhet som angripare utnyttjar innan tillverkaren hunnit släppa en rättning. Vad det betyder och vad du kan göra.",
        "ingress": "En zero-day är en sårbarhet som utnyttjas av angripare <i>innan</i> tillverkaren har hunnit släppa en rättning. Tillverkaren har haft noll dagar på sig.",
        "sektioner": [
            ("Varför det är extra obehagligt", [
                "Det finns ingen uppdatering att installera, så den vanliga lösningen, att patcha, räcker inte. Angripare som hittat en zero-day kan använda den en tid innan någon märker det.",
                "Det mesta som drabbar företag är ändå <b>kända</b> sårbarheter där det finns en rättning som ännu inte installerats. Zero-days är färre, men de syns ofta på <a href=\"../cisa-kev/\">CISA:s lista över utnyttjade sårbarheter</a> eftersom de redan används i attacker.",
            ]),
            ("Vad kan ni göra?", [
                "<b>Installera rättningen så fort den kommer.</b> När tillverkaren släppt en uppdatering är sårbarheten inte längre en zero-day, men den utnyttjas fortfarande tills ni har patchat.",
                "<b>Begränsa det som är nåbart från internet.</b> Det som inte är exponerat kan inte angripas utifrån. Följ tillverkarens tillfälliga råd (till exempel att stänga av en funktion) när en rättning saknas.",
                "<b>Ha backup och möjlighet att upptäcka intrång.</b> Loggar och en backup som angripare inte når gör att ni klarar en attack även när ni inte hunnit förebygga den. Läs mer om <a href=\"../patcha/\">patchning</a>.",
            ]),
            ("Källa", [
                "Källa: <a href=\"https://www.cisa.gov/known-exploited-vulnerabilities-catalog\" target=\"_blank\" rel=\"noopener noreferrer\">CISA, Known Exploited Vulnerabilities Catalog</a>.",
            ]),
        ],
        "rel": ["cisa-kev", "patcha", "rce"],
    },
    {
        "slug": "rce",
        "titel": "Vad är RCE (fjärrkodkörning)?",
        "kort": "När en angripare kan köra egen kod på ert system utifrån.",
        "beskrivning": "RCE, remote code execution, betyder att en angripare kan köra egen kod på ett system på distans. Varför det ofta är kritiskt och vad ni kan göra.",
        "ingress": "RCE (remote code execution, fjärrkodkörning) betyder att en angripare på distans kan få ett system att köra kod som angriparen själv bestämmer.",
        "sektioner": [
            ("Varför det ofta är kritiskt", [
                "Kan en angripare köra egen kod har hen i praktiken kontroll över systemet: läsa och ändra data, installera skadlig kod eller ta sig vidare i nätverket. Är sårbarheten nåbar utan inloggning är den extra allvarlig.",
                "Därför får RCE ofta högt <a href=\"../cvss/\">CVSS</a>, och sårbarheter som används i <a href=\"../ransomware/\">ransomware-attacker</a> är ofta av den här typen.",
            ]),
            ("Vanliga orsaker", [
                "Fjärrkodkörning uppstår ofta genom injektion (text från användaren blir en del av ett kommando eller en kod som körs), osäker deserialisering eller minnesfel. Se vilka typer som är vanligast på <a href=\"../../statistik/\">statistiksidan</a>.",
            ]),
            ("Vad kan ni göra?", [
                "<b>Patcha först det som är nåbart från internet.</b> Det är där en RCE utan inloggning gör mest skada. Se <a href=\"../patcha/\">patchning</a>.",
                "<b>Begränsa åtkomsten.</b> Lägg administrationsgränssnitt bakom VPN eller IP-begränsning, och dela upp nätverket så att ett intrång inte når allt.",
                "<b>Följ tillverkarens råd</b> när en rättning saknas, till exempel att stänga av en funktion tills uppdateringen kommer.",
            ]),
            ("Källa", [
                "Källa: <a href=\"https://cwe.mitre.org/data/definitions/94.html\" target=\"_blank\" rel=\"noopener noreferrer\">MITRE, CWE-94 Code Injection</a>.",
            ]),
        ],
        "rel": ["zero-day", "cvss", "ransomware"],
    },
    {
        "slug": "xss",
        "titel": "Vad är XSS (cross-site scripting)?",
        "kort": "När en angripare får skript att köras på en betrodd webbsida.",
        "beskrivning": "XSS, cross-site scripting, låter en angripare köra skript i andra besökares webbläsare på en sajt de litar på. Hur det fungerar och vad man gör.",
        "ingress": "XSS (cross-site scripting) betyder att en angripare får in egen skriptkod på en webbsida, så att den körs i <i>andra besökares</i> webbläsare som om den kom från sajten själv.",
        "sektioner": [
            ("Hur det fungerar", [
                "Webbsidan visar text som någon skickat in, till exempel en kommentar eller en sökfras, utan att rensa bort skriptkod. När en annan besökare öppnar sidan körs skriptet.",
                "Skriptet kan stjäla inloggningar (sessionen), agera som besökaren eller visa falskt innehåll. Är offret en administratör kan det leda till att hela sajten tas över.",
            ]),
            ("Hur allvarligt är det?", [
                "XSS får ofta ett medelhögt <a href=\"../cvss/\">CVSS</a>, men betyget säger inte allt. En XSS som träffar en administratör i ett publiceringssystem eller i ett tillägg på en <a href=\"../../kunskap/\">WordPress-sajt</a> kan vara mycket värre än siffran antyder.",
            ]),
            ("Vad kan ni göra?", [
                "<b>Uppdatera</b> publiceringssystem och tillägg, eftersom de flesta XSS-sårbarheter rättas av tillverkaren.",
                "<b>För utvecklare:</b> koda om all text som visas (output encoding) och använd en Content Security Policy som begränsar vilka skript som får köras.",
                "<b>För användare:</b> var försiktig med länkar du inte litar på, särskilt när du är inloggad.",
            ]),
            ("Källa", [
                "Källa: <a href=\"https://owasp.org/www-community/attacks/xss/\" target=\"_blank\" rel=\"noopener noreferrer\">OWASP, Cross Site Scripting</a> och <a href=\"https://cwe.mitre.org/data/definitions/79.html\" target=\"_blank\" rel=\"noopener noreferrer\">MITRE, CWE-79</a>.",
            ]),
        ],
        "rel": ["sql-injektion", "cvss", "patcha"],
    },
    {
        "slug": "sql-injektion",
        "titel": "Vad är SQL-injektion?",
        "kort": "När text från en användare ändrar databasfrågan och ger tillgång till data.",
        "beskrivning": "SQL-injektion betyder att en angripare får text att bli en del av en databasfråga och kan läsa eller ändra data. Hur det fungerar och hur man skyddar sig.",
        "ingress": "SQL-injektion betyder att text som en användare skriver in blir en <i>del av</i> en databasfråga, så att en angripare kan ändra vad frågan gör.",
        "sektioner": [
            ("Hur det fungerar", [
                "Ett program bygger en databasfråga genom att klistra ihop text, till exempel ett användarnamn. Skriver angriparen in särskild text i fältet ändras frågan, och databasen gör något annat än det var tänkt.",
                "Följden kan vara att angriparen läser uppgifter hen inte ska se, ändrar eller raderar data, kringgår en inloggning eller i vissa fall tar sig vidare till själva servern.",
            ]),
            ("Vad kan ni göra?", [
                "<b>Uppdatera</b> program och tillägg som har rättats. SQL-injektion hittas ofta i webbapplikationer och tillägg.",
                "<b>För utvecklare:</b> använd parametriserade frågor (prepared statements) i stället för att klistra ihop text, och ge databaskontot bara de rättigheter som behövs.",
                "<b>Som extra skydd</b> kan en webbapplikationsbrandvägg (WAF) stoppa vanliga försök, men den ersätter inte en rättning.",
            ]),
            ("Källa", [
                "Källa: <a href=\"https://owasp.org/www-community/attacks/SQL_Injection\" target=\"_blank\" rel=\"noopener noreferrer\">OWASP, SQL Injection</a> och <a href=\"https://cwe.mitre.org/data/definitions/89.html\" target=\"_blank\" rel=\"noopener noreferrer\">MITRE, CWE-89</a>.",
            ]),
        ],
        "rel": ["xss", "rce", "patcha"],
    },

    {
        "slug": "kom-igang",
        "titel": "Så använder ni Sårbarheter.se",
        "kort": "Tre minuter: se vad som berör er och vad ni ska göra.",
        "beskrivning": "Så använder du Sårbarheter.se: välj era system, läs ett kort, skicka vidare en sammanfattning och följ nyheter utan att besöka sidan.",
        "ingress": "Sajten visar sårbarheter som angripare redan utnyttjar, och nya kritiska som ännu inte bekräftats utnyttjade. Du behöver ingen IT-kunskap för att komma igång.",
        "sektioner": [
            ("1. Se vad som berör er", [
                "Tryck på <b>Era system</b> i menyn och välj det ni använder, till exempel Windows, Microsoft 365 eller en brandvägg. Snabbvalen längst upp i rutan fyller i en vanlig uppsättning åt er. Sedan markeras det som gäller er med <b>ERA SYSTEM</b>, och ni kan visa bara de sårbarheterna.",
                "Era val sparas bara i er egen webbläsare och skickas ingenstans.",
            ]),
            ("2. Läs en sårbarhet", [
                "Varje rad har en <b>risknivå</b> (Kritisk, Hög, Medel eller Lägre) och märken som <b>UTNYTTJAS</b> (angripare använder den redan) eller <b>EJ BEKRÄFTAT UTNYTTJAD</b>. Tryck på raden för att öppna den.",
                "Inne i raden finns en förklaring av vad felet är, varför nivån blev som den blev och ett avsnitt <b>Vad ska jag göra?</b> med enkla steg. Orden förklaras i <a href=\"../ordlista/\">ordlistan</a>.",
            ]),
            ("3. Skicka vidare", [
                "Osäker på vad ni ska göra? Välj era system och öppna rutan Era system. Tryck på <b>Kopiera lägesbild</b> för en kort sammanfattning att klistra in i ett mejl eller en chatt till den som sköter er IT.",
                "Vill ni ha något att skriva ut eller skicka som fil? Tryck på <b>Skapa rapport</b>. Rapporten visar det som berör era system och vad ni ska göra, och kan skrivas ut eller sparas som PDF. Den skapas i er webbläsare och skickas ingenstans.",
            ]),
            ("4. Följ utan att besöka sidan", [
                "Det finns flöden (RSS, CSV och JSON) som ni kan koppla till era egna verktyg. Se <a href=\"../../om/#floden\">Om tjänsten</a>. På <a href=\"../../nyheter/\">Nyheter</a> finns rubriker om it-attacker i Sverige och världen, och <a href=\"../../statistik/\">Hotbild och statistik</a> visar hur läget ser ut över tid.",
            ]),
            ("Utseende och inställningar", [
                "Kugghjulet uppe till höger öppnar Inställningar. Under <b>Utseende</b> väljer ni färg (Standardläge, Ljust, Retro, Svart-vitt eller Text-TV) och text (Standardtext, med seriffer, skrivmaskin, militär 1950-tal eller stor och tydlig). Valen sparas bara i er egen webbläsare.",
            ]),
            ("Mobilen", [
                "På mobil är sidan förenklad. Knappen <b>Filter</b> visar fler val, och <b>Förklaringar</b> ovanför listan förklarar de vanligaste orden.",
            ]),
        ],
        "rel": ["ordlista", "patcha", "risknivaer"],
    },
    {
        "slug": "ordlista",
        "titel": "Ordlista: begrepp om sårbarheter och it-säkerhet",
        "kort": "Korta förklaringar av CVE, CWE, patch, exploit och fler ord.",
        "beskrivning": "Ordlista med korta förklaringar på svenska av sårbarhet, CVE, CWE, patch, exploit, ransomware, DDoS, tvåfaktor, CVSS, EPSS och KEV.",
        "ingress": "Korta förklaringar av orden som används på sajten, utan facktermer där det går.",
        "sektioner": [
            ("Om sårbarheter", [
                "<b>Sårbarhet:</b> en svag punkt i ett program eller en enhet som en angripare kan utnyttja.",
                "<b>CVE:</b> ett id-nummer, till exempel CVE-2026-12345, som pekar ut en enskild känd sårbarhet så att alla pratar om samma sak. Numren delas ut inom CVE-programmet (se <a href=\"https://www.cve.org/\" target=\"_blank\" rel=\"noopener noreferrer\">cve.org</a>).",
                "<b>CWE:</b> en typ av fel i programvara, till exempel SQL-injektion. Många olika sårbarheter kan ha samma CWE. Se <a href=\"../xss/\">XSS</a> och <a href=\"../sql-injektion/\">SQL-injektion</a>.",
                "<b>Patch, uppdatering:</b> tillverkarens rättning som tar bort sårbarheten. Se <a href=\"../patcha/\">hur ni patchar</a>.",
                "<b>Exploit, utnyttja:</b> en metod eller kod som använder en sårbarhet för att ta sig in eller göra skada.",
                "<b>Zero-day:</b> en sårbarhet som utnyttjas innan det finns en rättning. Se <a href=\"../zero-day/\">zero-day</a>.",
                "<b>RCE:</b> fjärrkodkörning, att en angripare kan köra egen kod på ett system utifrån. Se <a href=\"../rce/\">RCE</a>.",
            ]),
            ("Om hot", [
                "<b>Ransomware:</b> skadlig kod som låser företagets filer och kräver pengar. Se <a href=\"../ransomware/\">ransomware</a>.",
                "<b>DDoS (överbelastningsattack):</b> en enorm mängd trafik som gör en tjänst eller webbplats otillgänglig en stund. Det handlar oftast om att tjänsten stängs ner, inte att data stjäls.",
                "<b>Nätfiske (phishing):</b> bluffmejl eller sms som lurar någon att lämna lösenord eller öppna en skadlig fil. Se <a href=\"../natfiske/\">nätfiske</a>.",
                "<b>Intrång:</b> när någon obehörig tar sig in i ett system. Se <a href=\"../intrang/\">om ni blivit drabbade</a>.",
            ]),
            ("Siffror och listor på sajten", [
                "<b>CVSS:</b> betyg 0–10 för hur allvarlig en sårbarhet är tekniskt. Se <a href=\"../cvss/\">CVSS</a>.",
                "<b>EPSS:</b> sannolikheten i procent att en sårbarhet utnyttjas inom 30 dagar. Se <a href=\"../epss/\">EPSS</a>.",
                "<b>KEV, Utnyttjas:</b> CISA:s lista över sårbarheter som angripare bevisligen använder. Se <a href=\"../cisa-kev/\">KEV</a>.",
                "<b>Risknivå:</b> sajtens egen sammanfattning, från Kritisk till Lägre. Se <a href=\"../risknivaer/\">hur den räknas</a>.",
                "<b>NVD:</b> USA:s nationella sårbarhetsdatabas. <b>CISA:</b> USA:s myndighet för cybersäkerhet. <b>CERT-SE:</b> Sveriges nationella centrum för it-incidenter, som ger råd och varningar.",
            ]),
            ("Skydd", [
                "<b>Tvåfaktorsinloggning:</b> ett extra steg utöver lösenordet, till exempel en kod i en app. Då räcker det inte att någon stjäl lösenordet. Se <a href=\"../tvafaktor/\">tvåfaktorsinloggning</a>.",
                "<b>ANTS:</b> CERT-SE:s kostnadsfria tjänst som varnar svenska verksamheter om sårbarheter i deras egna system på internet. Se <a href=\"../ants/\">ANTS</a>.",
                "<b>Backup:</b> en kopia av data som ligger skyddad, helst utanför ert vanliga nätverk, och som ni har prövat att återställa från.",
                "<b>Brandvägg:</b> släpper in och ut rätt trafik mellan ert nätverk och internet. <b>VPN:</b> en krypterad anslutning in till företagets nätverk, till exempel för hemarbete. Båda är ofta nåbara från internet, och därför vanliga mål.",
            ]),
        ],
        "rel": ["kom-igang", "cvss", "epss"],
    },
    {
        "slug": "intrang",
        "titel": "Vad gör vi om vi har blivit drabbade?",
        "kort": "Första stegen vid misstänkt intrång eller ransomware.",
        "beskrivning": "Första stegen på svenska om ett företag misstänker intrång eller ransomware: begränsa, samla fakta, kontakta rätt personer och rapportera.",
        "ingress": "Misstänker ni att någon har tagit sig in hos er? Gör det här i ordning. Sidan är allmän vägledning och ersätter inte råd från er IT-leverantör eller CERT-SE.",
        "sektioner": [
            ("1. Begränsa", [
                "Koppla bort de misstänkta datorerna från nätverket (dra ut nätverkskabeln eller stäng av wifi). Stäng inte av dem helt om ni kan låta bli, eftersom minnet kan innehålla ledtrådar. Stäng ner åtkomst utifrån, till exempel VPN, om det är oklart hur angriparen kom in.",
            ]),
            ("2. Samla fakta och spara bevis", [
                "Skriv ner vad ni ser, när det började och vilka system som är berörda. Spara loggar, felmeddelanden och eventuella krav som skickats. Ta skärmbilder. Rensa inget som kan behövas senare.",
            ]),
            ("3. Kontakta rätt personer", [
                "Ring er IT-leverantör eller driftpartner direkt. Informera ledningen. Har ni en cyberförsäkring, hör av er till försäkringsbolaget tidigt, eftersom de ofta har en jourlinje och egna krav.",
                "Läs <a href=\"https://www.cert.se/\" target=\"_blank\" rel=\"noopener noreferrer\">CERT-SE</a> för vägledning och rapportering av it-incidenter.",
            ]),
            ("4. Rapportering och krav", [
                "Har personuppgifter hamnat hos någon obehörig kan ni vara skyldiga att anmäla det till IMY, vanligen inom 72 timmar efter att ni upptäckt det (enligt dataskyddsförordningen). Se <a href=\"https://www.imy.se/\" target=\"_blank\" rel=\"noopener noreferrer\">IMY</a>.",
                "Verksamheter som omfattas av särskilda säkerhetskrav, till exempel inom samhällsviktiga tjänster, kan ha egna rapporteringsskyldigheter. Kontrollera vad som gäller er.",
                "Överväg en polisanmälan, särskilt vid utpressning.",
            ]),
            ("5. Återställ och lär", [
                "Återställ från backup som ni vet är ren, ändra lösenord från en enhet som inte är berörd och slå på tvåfaktor. Ta reda på hur angriparen kom in, ofta via en <a href=\"../patcha/\">sårbarhet som inte åtgärdats</a>, och täpp till det innan ni går tillbaka till normal drift.",
                "Betala inte utan att först ha pratat med era rådgivare. Det finns ingen garanti att ni får tillbaka datan, och det kan göra er till ett nytt mål.",
            ]),
        ],
        "rel": ["ransomware", "patcha", "ordlista"],
    },
    {
        "slug": "ants",
        "titel": "ANTS: kostnadsfria varningar från CERT-SE om era egna system",
        "kort": "CERT-SE:s tjänst som varnar svenska verksamheter när något på deras system på internet behöver åtgärdas.",
        "beskrivning": "Vad ANTS från CERT-SE är, vem som kan ansluta, vad ni får, hur ni anmäler er och hur tjänsten skiljer sig från Sårbarheter.se.",
        "ingress": "ANTS står för automatiska notifieringar om tekniska sårbarheter. Det är en kostnadsfri tjänst från CERT-SE som varnar när något i er verksamhets system på internet kan behöva åtgärdas.",
        "sektioner": [
            ("Vad tjänsten gör", [
                "CERT-SE följer Sveriges allmänna angreppsyta på internet. När de hittar något hos en ansluten verksamhet som kan behöva åtgärdas, till exempel en server med en känd sårbarhet, en osäker inställning eller en enhet som är ansluten till ett övertaget botnät, skickas en notifiering till den e-postadress som verksamheten har uppgett.",
                "Notifieringar skickas en gång per dag, normalt på morgonen. Den sista dagen i varje månad skickas en testnotifiering till alla anslutna. Sedan maj 2025 varnar ANTS också när en enhet misstänks vara komprometterad, alltså att någon obehörig kan ha tagit över den.",
            ]),
            ("Vem kan ansluta sig", [
                "ANTS är kostnadsfri och tillgänglig för alla svenska verksamheter, både offentliga och privata. Det gäller alltså även små företag.",
                "CERT-SE beskriver tjänsten som ett komplement till det systematiska säkerhetsarbetet. Den ersätter inte egna uppdateringar eller en egen översikt över vilka system ni har.",
            ]),
            ("Så kommer ni igång", [
                "Anmäl ert intresse via e-post till <a href=\"mailto:cert@cert.se\">cert@cert.se</a>. Uppge vilka tillgångar ni har på internet, i form av IP-adresser och domännamn, samt AS-nummer om ni har ett. Ni behöver också ange en e-postadress till en funktionsbrevlåda som notifieringarna kan skickas till.",
                "Rutinen kan ändras, så läs alltid de aktuella instruktionerna på <a href=\"https://www.cert.se/tjanster/ants/\" target=\"_blank\" rel=\"noopener noreferrer\">CERT-SE:s sida om ANTS</a> innan ni skickar in.",
                "Vet ni inte vilka IP-adresser och domäner ni har, fråga er it-leverantör eller ert webbhotell. Det är en nyttig översikt att ha oavsett.",
            ]),
            ("Så skiljer det sig från Sårbarheter.se", [
                "Sårbarheter.se visar vilka sårbarheter som utnyttjas i världen och låter er välja era system för att se vad som berör er. Vi vet inte vad ni faktiskt har kopplat mot internet, och vi skannar aldrig någons system. ANTS gör tvärtom: CERT-SE tittar på just era adresser och varnar om något där behöver åtgärdas.",
                "Använd gärna båda. Sårbarheter.se hjälper er att förstå och prioritera, och ANTS kan upptäcka det ni själva har missat.",
            ]),
            ("När en notifiering kommer", [
                "CERT-SE:s riktlinjer säger att sårbara tjänster skyndsamt behöver åtgärdas, oftast genom att installera en säkerhetsuppdatering eller följa tillverkarens råd. Se <a href=\"../patcha/\">så patchar ett litet företag</a>.",
                "Tänk också på att tjänsten har varit sårbar och nåbar. CERT-SE påpekar att angripare ofta har hunnit etablera sig innan sårbarheten åtgärdas, och att fotfästet kan finnas kvar efter uppdateringen. Undersök därför om något har hänt. Se <a href=\"../intrang/\">vad ni gör om ni har blivit drabbade</a>, eller kontakta CERT-SE på cert@cert.se.",
            ]),
        ],
        "rel": ["patcha", "intrang", "ransomware"],
    },
    {
        "slug": "tvafaktor",
        "titel": "Tvåfaktorsinloggning och lösenord: det viktigaste först",
        "kort": "Så att ett stulet lösenord inte räcker för att ta över ett konto.",
        "beskrivning": "Vad tvåfaktorsinloggning (MFA) är, vilka metoder som är bäst, vilka konton ni ska börja med och hur ni hanterar lösenord.",
        "ingress": "Lösenord stjäls, gissas och läcker. Tvåfaktorsinloggning (även kallad MFA, flerfaktorsautentisering) gör att ett stulet lösenord inte räcker för att ta över ett konto. Det är en av de enklaste och mest verkningsfulla åtgärderna ni kan göra.",
        "sektioner": [
            ("Vad det är", [
                "Inloggning med två olika sorters bevis: något ni <b>vet</b> (lösenordet) och något ni <b>har</b> (telefonen eller en säkerhetsnyckel) eller <b>är</b> (fingeravtryck eller ansikte). En angripare måste då få tag i båda.",
            ]),
            ("Varför det spelar roll", [
                "Nätfiske är en av de vanligaste vägarna in. CERT-SE pekar ut tvåfaktorsinloggning och en genomtänkt lösenordspolicy som viktiga åtgärder mot det. Se <a href=\"../natfiske/\">nätfiske</a>.",
                "Angripare provar dessutom lösenord som läckt från andra tjänster på nya ställen. Använder ni samma lösenord på flera ställen räcker ett enda läckage för att komma åt flera konton.",
            ]),
            ("Vilken metod är bäst?", [
                "Ungefär i fallande ordning: <b>säkerhetsnyckel eller passkey</b> (kan inte luras ut på en falsk inloggningssida), därefter <b>kod eller godkännande i en autentiseringsapp</b>, och sist <b>sms-kod</b>. Sms är sämre eftersom meddelanden kan fångas upp eller telefonnumret flyttas till en annan telefon, men det är mycket bättre än ingenting.",
                "CERT-SE lyfter fram så kallad phishing-resistent MFA, till exempel fysiska säkerhetsnycklar eller smarta kort, för det som är mest skyddsvärt.",
            ]),
            ("Börja med de här kontona", [
                "<b>1. E-post</b>, särskilt för ekonomi, ledning och it-ansvariga. Den som tar över e-posten kan återställa lösenord till nästan allt annat.",
                "<b>2. Administratörskonton</b> i molntjänster (till exempel Microsoft 365 eller Google Workspace), hos domän- och webbhotell, och i kod- och driftverktyg.",
                "<b>3. Fjärråtkomst</b>: VPN, fjärrskrivbord och allt annat som går att nå från internet.",
                "<b>4. Allt övrigt</b> som stöder det: bank, bokföring, sociala medier och företagets övriga tjänster.",
            ]),
            ("Lösenord som fungerar", [
                "Ett eget, långt lösenord för varje tjänst. Det går bara att hålla ordning på med en <b>lösenordshanterare</b>, som skapar och minns dem åt er. Skydda själva hanteraren med tvåfaktorsinloggning.",
                "Byt direkt om det finns misstanke om att ett lösenord har läckt, och byt också på andra ställen där det användes.",
                "Där tvåfaktorsinloggning inte stöds: använd ett unikt och långt lösenord.",
            ]),
            ("Det här går ofta fel", [
                "<b>Godkänn aldrig en inloggning ni inte själva har startat.</b> Får ni upprepade förfrågningar på telefonen utan att ha försökt logga in, neka dem och byt lösenord. Angripare skickar ibland förfrågan efter förfrågan i hopp om att någon till slut trycker ja.",
                "<b>Spara återställningskoderna</b> på en säker plats, och ha helst en reservmetod. Annars låser ni ut er själva när telefonen försvinner.",
                "<b>Det räcker inte att bara slå på det för några.</b> Ett enda konto utan skydd är ofta det angriparna hittar.",
            ]),
        ],
        "rel": ["natfiske", "intrang", "patcha"],
    },
    {
        "slug": "natfiske",
        "titel": "Nätfiske: så känner ni igen det och vad ni gör",
        "kort": "Bluffmeddelanden som lurar någon att lämna lösenord eller öppna en skadlig fil.",
        "beskrivning": "Så känner ni igen nätfiske i e-post, sms och QR-koder, vad ni gör med ett misstänkt meddelande och vad ni gör om någon redan har klickat.",
        "ingress": "Nätfiske (phishing) är meddelanden som ser ut att komma från någon ni litar på, men som är till för att lura er att lämna ifrån er lösenord, betala eller öppna en skadlig fil. CERT-SE beskriver nätfiske som en av de mest effektiva metoderna för angripare att få obehörig åtkomst till system och känslig information.",
        "sektioner": [
            ("Så känner ni igen det", [
                "<b>Titta på avsändarens adress</b>, inte bara namnet. Det som står efter @ avslöjar den verkliga avsändaren. Namnet går att ställa in till vad som helst.",
                "<b>Brådska och hot.</b> ”Ert konto stängs i dag”, ”betala nu”, ”er faktura är försenad”. Bedragare vill att ni ska agera innan ni hinner tänka.",
                "<b>Oväntade bilagor och länkar.</b> En skyddad PDF där ni ska klicka på ”Open”, eller en HTML-fil som öppnar en inloggningssida, är återkommande knep som CERT-SE har varnat för. En inloggningssida som öppnas från en fil på datorn, där adressen är en sökväg i stället för en webbadress, är falsk.",
                "<b>Uppmaning att logga in för att ”uppdatera” eller ”verifiera”</b> kontot. Gå i stället själv till tjänstens webbplats.",
                "<b>Inte bara e-post.</b> Sms (smishing), telefonsamtal och QR-koder (quishing) används på samma sätt. Skanna bara QR-koder från avsändare ni känner till.",
                "Meddelandena kan se mycket trovärdiga ut och komma från någon ni har haft kontakt med tidigare. Magkänslan är en bra varningssignal.",
            ]),
            ("Det här gör ni med ett misstänkt meddelande", [
                "Klicka inte på länkar och öppna inga bilagor.",
                "Kontrollera avsändaren på ett annat sätt, till exempel genom att ringa ett nummer ni redan har, inte numret i meddelandet.",
                "Vill ni logga in i en tjänst, skriv adressen själva eller använd ert bokmärke.",
                "Säg till it-ansvarig eller er it-leverantör så att andra kan varnas. Det är bra om ni inte raderar mejlet förrän de har tittat på det.",
            ]),
            ("Har någon redan klickat eller lämnat uppgifter?", [
                "<b>Säg till direkt.</b> Ju tidigare it-ansvarig får veta, desto mindre skada hinner ske. Ingen ska behöva skämmas, det händer även erfarna.",
                "<b>Byt lösenord</b> för kontot, och för andra konton där samma lösenord används, och logga ut alla aktiva inloggningar.",
                "<b>Gå igenom kontot.</b> CERT-SE rekommenderar att ni går igenom konfigurationen av ett drabbat konto. Kontrollera till exempel regler som vidarebefordrar eller döljer e-post, och vilka appar och enheter som har fått åtkomst.",
                "<b>Har pengar eller kortuppgifter påverkats</b>, kontakta banken omedelbart.",
                "<b>Polisanmäl.</b> CERT-SE rekommenderar att även försök till nätfiske polisanmäls.",
                "Läs mer i <a href=\"../intrang/\">vad ni gör om ni har blivit drabbade</a>. Behöver ni stöd direkt kan ni kontakta CERT-SE på cert@cert.se eller 010-382 80 00.",
            ]),
            ("Så minskar ni risken i organisationen", [
                "<b>Tvåfaktorsinloggning</b> på alla konton som går, så att ett stulet lösenord inte räcker. Se <a href=\"../tvafaktor/\">tvåfaktorsinloggning och lösenord</a>.",
                "<b>Berätta för medarbetarna</b> hur nätfiske ser ut, och återkom med jämna mellanrum. CERT-SE rekommenderar regelbunden utbildning och övningar, särskilt i säker e-posthantering.",
                "<b>Gör det lätt att säga till.</b> Den som klickat fel och vågar berätta direkt är en tillgång, inte ett problem.",
            ]),
        ],
        "rel": ["tvafaktor", "intrang", "ransomware"],
    },
]


# Indelning på Kunskapssidan. Varje guide ska finnas i exakt en grupp (kontrolleras av test).
GRUPPER = [
    {"namn": "Kom igång", "text": "Så använder ni sajten och förstår orden.", "guider": ["kom-igang", "ordlista"]},
    {"namn": "Begrepp", "text": "Siffrorna och listorna på Sårbarheter.se.", "guider": ["cvss", "epss", "cisa-kev", "risknivaer", "zero-day"]},
    {"namn": "Hot och felmönster", "text": "Vad angripare gör och vilka fel de utnyttjar.", "guider": ["ransomware", "natfiske", "rce", "xss", "sql-injektion"]},
    {"namn": "Åtgärder", "text": "Det ni kan göra, i praktiken.", "guider": ["patcha", "tvafaktor", "ants", "intrang"]},
]

# "Börja här" högst upp på Kunskapssidan.
BORJA_HAR = [
    {"rubrik": "Jag har ett litet företag", "text": "Ingen egen it-avdelning. Fyra guider som ger mest skydd per timme.",
     "guider": ["tvafaktor", "patcha", "natfiske", "intrang"]},
    {"rubrik": "Jag sköter it", "text": "Så prioriterar ni, och vad som finns att få hjälp av.",
     "guider": ["risknivaer", "cisa-kev", "ants", "patcha"]},
]

# Extra länkar under Läs mer, så att de nya guiderna hittas från de gamla.
EXTRA_REL = {
    "patcha": ["ants", "tvafaktor"],
    "ransomware": ["natfiske", "tvafaktor"],
    "intrang": ["natfiske", "ants"],
    "ordlista": ["natfiske", "tvafaktor", "ants"],
    "kom-igang": ["natfiske", "tvafaktor"],
}

# Datum då texten senast gicks igenom mot källorna. Uppdatera när en guide ändras i sak.
KONTROLLERAD = {s["slug"]: "2026-12-21" for s in SIDOR}

_LANK = 'target="_blank" rel="noopener noreferrer"'

# Primärkällor, visas som lista längst ned i guiden: (text, adress).
KALLOR = {
    "cvss": [("FIRST: Common Vulnerability Scoring System", "https://www.first.org/cvss/"),
             ("NVD: CVSS-betyg", "https://nvd.nist.gov/vuln-metrics/cvss")],
    "epss": [("FIRST: Exploit Prediction Scoring System", "https://www.first.org/epss/")],
    "cisa-kev": [("CISA: Known Exploited Vulnerabilities Catalog", "https://www.cisa.gov/known-exploited-vulnerabilities-catalog"),
                 ("CISA: BOD 22-01", "https://www.cisa.gov/news-events/directives/bod-22-01-reducing-significant-risk-known-exploited-vulnerabilities")],
    "risknivaer": [("CISA KEV", "https://www.cisa.gov/known-exploited-vulnerabilities-catalog"),
                   ("FIRST EPSS", "https://www.first.org/epss/"),
                   ("NVD", "https://nvd.nist.gov/")],
    "ransomware": [("CERT-SE: Hantera utpressningsangrepp", "https://www.cert.se/tema/ransomware/")],
    "patcha": [("CERT-SE: Riktlinjer kopplade till CERT-SE:s tjänster", "https://www.cert.se/tjanster/riktlinjer/")],
    "rce": [("MITRE CWE-94: Code Injection", "https://cwe.mitre.org/data/definitions/94.html"),
            ("MITRE CWE-78: OS Command Injection", "https://cwe.mitre.org/data/definitions/78.html")],
    "xss": [("MITRE CWE-79: Cross-site Scripting", "https://cwe.mitre.org/data/definitions/79.html"),
            ("OWASP: Cross Site Scripting (XSS)", "https://owasp.org/www-community/attacks/xss/")],
    "sql-injektion": [("MITRE CWE-89: SQL Injection", "https://cwe.mitre.org/data/definitions/89.html"),
                      ("OWASP: SQL Injection", "https://owasp.org/www-community/attacks/SQL_Injection")],
    "intrang": [("CERT-SE: Hantera utpressningsangrepp", "https://www.cert.se/tema/ransomware/"),
                ("CERT-SE: Hantera nätfiske", "https://www.cert.se/tema/natfiske/")],
    "ants": [("CERT-SE: Automatiska notifieringar om tekniska sårbarheter (ANTS)", "https://www.cert.se/tjanster/ants/"),
             ("CERT-SE: Vanliga frågor och svar om utskick", "https://www.cert.se/utskick-faq/"),
             ("CERT-SE: Riktlinjer kopplade till CERT-SE:s tjänster", "https://www.cert.se/tjanster/riktlinjer/"),
             ("CERT-SE: Proaktiv skanning", "https://www.cert.se/tjanster/skanning/"),
             ("CERT-SE: Ny funktion i ANTS, komprometterade enheter", "https://www.cert.se/2025/05/ny-funktion-i-ants-notifiering-om-komprometterade-enheter.html")],
    "tvafaktor": [("CERT-SE: Hantera nätfiske", "https://www.cert.se/tema/natfiske/"),
                  ("CERT-SE: Råd kring säkerhet i e-post", "https://www.cert.se/2026/03/sakerhet-i-epost.html")],
    "natfiske": [("CERT-SE: Hantera nätfiske", "https://www.cert.se/tema/natfiske/"),
                 ("CERT-SE: Råd kring säkerhet i e-post", "https://www.cert.se/2026/03/sakerhet-i-epost.html"),
                 ("CERT-SE: Svårupptäckt nätfiske med HTML-filer", "https://www.cert.se/2022/10/flera-fall-av-svarupptackt-natfiske-oka-vaksamheten.html"),
                 ("CERT-SE: Nätfiske med falska avsändare och PDF-bilagor", "https://cert.se/2023/06/natfiske-spoofade-avsandare-och-pdf-bilagor"),
                 ("Polisen: Nätfiske, phishing", "https://polisen.se/utsatt-for-brott/polisanmalan/bedragerier/bedragerier/natfiske-phishing/")],
}

# Fördjupning som är hopfälld i guiden: (rubrik, [stycken]).
DJUPARE = {
    "cvss": [
        ("Så byggs betyget", [
            "I CVSS 3.1 beräknas betyget från en vektor med åtta mått: hur sårbarheten nås (AV), hur komplex den är att utnyttja (AC), vilka rättigheter som krävs (PR), om en användare måste göra något (UI), om skadan når utanför det sårbara systemet (S), och påverkan på sekretess, riktighet och tillgänglighet (C, I, A). Vektorn <code>CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H</code> ger till exempel 9,8.",
        ]),
        ("Flera sorters betyg", [
            "Det betyg som oftast visas är basbetyget. I CVSS 3.1 finns också temporala och miljöbaserade mått som justerar för hur läget ser ut just nu och i just er miljö. CVSS 4.0, som kom 2023, använder i stället grupperna Base, Threat, Environmental och Supplemental.",
        ]),
    ],
    "epss": [
        ("Procent och percentil", [
            "EPSS ger en sannolikhet mellan 0 och 1, som vi visar i procent, för att sårbarheten utnyttjas i verkligheten inom de närmaste 30 dagarna. Modellen publicerar också en percentil, som visar hur sårbarheten rankas jämfört med alla andra. Värdena uppdateras dagligen, så ett tal kan stiga fort när exploit-kod dyker upp.",
        ]),
    ],
    "cisa-kev": [
        ("Vad som krävs för att hamna på listan", [
            "CISA tar upp en sårbarhet i katalogen när den har ett CVE-nummer, det finns belägg för att den utnyttjas aktivt och det finns tydliga råd om hur den åtgärdas. Listan styr de amerikanska federala civila myndigheternas åtgärdsfrister genom direktivet BOD 22-01 från 2021, men används i praktiken av organisationer över hela världen.",
            "Katalogen har ett fält som anger om sårbarheten är känd för att användas i ransomware-kampanjer. Det är därifrån vi hämtar den markeringen.",
        ]),
    ],
    "risknivaer": [
        ("Det här är en förenkling", [
            "Risknivån är sajtens egen sammanfattning av tre öppna källor och tar inte hänsyn till vilka system ni har, hur de är nåbara eller vilka skydd ni redan har. Den är ett sätt att sortera, inte en riskbedömning av er verksamhet. Är ni osäkra, fråga er it-leverantör eller kontakta CERT-SE.",
        ]),
    ],
    "ransomware": [
        ("CERT-SE:s råd vid pågående angrepp", [
            "CERT-SE rekommenderar att ni tar hjälp av experter om kompetensen saknas internt, isolerar påverkade enheter och konton och återkallar aktiva sessioner. De avråder från att betala lösensumman, eftersom det inte finns några garantier för att system återställs, att filer avkrypteras eller att angriparna inte kommer tillbaka.",
        ]),
    ],
    "patcha": [
        ("Att patcha räcker inte alltid", [
            "CERT-SE påpekar att tjänster som har varit sårbara och nåbara från internet kan ha blivit komprometterade innan uppdateringen installerades, och att angripare kan lämna kvar ett fotfäste som överlever patchen. Efter en brådskande patch av en nåbar tjänst bör ni därför också undersöka om något har hänt. Se <a href=\"../intrang/\">vad ni gör om ni har blivit drabbade</a>.",
        ]),
    ],
    "rce": [
        ("Vanliga orsaker", [
            "Fjärrkodkörning uppstår ofta genom kodinjektion (CWE-94), där indata tolkas som kod, kommandoinjektion i operativsystemet (CWE-78), eller osäker avserialisering av data från en opålitlig källa (CWE-502). Gemensamt är att programmet litar på något som en angripare kan påverka.",
        ]),
    ],
    "xss": [
        ("Tre varianter och hur man skyddar sig", [
            "<b>Lagrad</b> XSS sparas på servern och drabbar alla som öppnar sidan. <b>Reflekterad</b> XSS ligger i en länk och slår mot den som klickar. <b>DOM-baserad</b> XSS uppstår i webbläsarens egen kod.",
            "Det viktigaste skyddet är att behandla all indata som text och koda om den för rätt sammanhang när den visas, samt att låta ramverket göra det automatiskt. En innehållspolicy (CSP) är ett extra lager.",
        ]),
    ],
    "sql-injektion": [
        ("Det som skyddar", [
            "Det pålitliga skyddet är parametriserade frågor (prepared statements), där indata aldrig blandas in i själva frågetexten. Att försöka rensa bort farliga tecken är sårbart och bör inte vara det enda skyddet. Ge dessutom databasanvändaren bara de rättigheter som behövs.",
        ]),
    ],
    "ants": [
        ("Proaktiv skanning", [
            "När ni har anslutit er, åtgärdat era notifieringar och varit utan nya i minst en vecka kan ni mejla CERT-SE och be om en sammanställning av känd angreppsyta. Se CERT-SE:s sida om proaktiv skanning.",
        ]),
        ("Vad övervakningen syftar till", [
            "CERT-SE:s övervakning av Sveriges angreppsyta syftar till att minska onödiga angreppspunkter, och till att de som behövs ska vara tillförlitliga: utan kända brister och utan bekräftat osäkra inställningar.",
        ]),
    ],
    "tvafaktor": [
        ("Skyddet kan kringgås", [
            "Tvåfaktorsinloggning är inget magiskt skydd. Angripare kan sätta upp en falsk inloggningssida som vidarebefordrar både lösenord och kod i realtid, och äldre inloggningssätt som inte stöder tvåfaktor kan lämna en bakdörr öppen om de inte stängts av. Säkerhetsnycklar och passkeys är byggda för att motstå just den första varianten.",
        ]),
    ],
    "natfiske": [
        ("För dig som administrerar e-post", [
            "CERT-SE rekommenderar administratörer att blockera inkommande e-post utifrån som utger sig för att komma från den egna organisationen, och att se till att alla domäner med e-postadresser har SPF påslaget. Se CERT-SE:s råd kring säkerhet i e-post för hela listan.",
            "Skicka gärna misstänkta meddelanden med alla så kallade mail headers till CERT-SE på cert@cert.se.",
        ]),
    ],
}

_MAN = ["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september", "oktober", "november", "december"]


def datum_sv(iso):
    ar, man, dag = iso.split("-")
    return f"{int(dag)} {_MAN[int(man) - 1]} {ar}"


_GRUPP_AV = {slug: g["namn"] for g in GRUPPER for slug in g["guider"]}
for _s in SIDOR:
    _s["grupp"] = _GRUPP_AV.get(_s["slug"], "")
    _s["kontrollerad"] = KONTROLLERAD[_s["slug"]]
    _s["kontrollerad_text"] = datum_sv(_s["kontrollerad"])
    _s["kallor"] = KALLOR.get(_s["slug"], [])
    _s["djupare"] = DJUPARE.get(_s["slug"], [])
    for _k in EXTRA_REL.get(_s["slug"], []):
        if _k not in _s["rel"] and _k != _s["slug"]:
            _s["rel"].append(_k)


PER_SLUG = {s["slug"]: s for s in SIDOR}
