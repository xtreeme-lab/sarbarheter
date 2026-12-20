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
                "<b>Nätfiske (phishing):</b> bluffmejl eller sms som lurar någon att lämna lösenord eller öppna en skadlig fil.",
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
                "<b>Tvåfaktorsinloggning:</b> ett extra steg utöver lösenordet, till exempel en kod i en app. Då räcker det inte att någon stjäl lösenordet.",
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
]

PER_SLUG = {s["slug"]: s for s in SIDOR}
