"""Händelser i Sverige: rubriker om it-attacker och dataintrång från svenska medier.

Bara rubrik, källa, datum och länk sparas och visas. Ingen brödtext eller bild kopieras.
Texten i flödet (ingress) läses bara för att avgöra om en artikel handlar om it-incidenter
och sparas aldrig. Allt som visas är mediernas uppgifter, inte något vi har bekräftat.

Varje källa har flera tänkbara flödesadresser, den första som fungerar används.
Ett fel hos en källa påverkar aldrig bygget: källan hoppas över.
"""
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path
from urllib.parse import urlparse

DAGAR = 14          # visa händelser som är högst så här gamla
MAX_RUBRIKER = 60
MAX_LANGD = 200

# (visningsnamn, domän som länken måste tillhöra, tänkbara flödesadresser, språk "sv" eller "en")
# Engelska källor hamnar under Världen, utom rubriker som nämner Sverige (de hamnar under Sverige).
KALLOR = [
    ("Computer Sweden", "computersweden.se",
     ["https://www.computersweden.se/feed/", "https://www.computersweden.se/rss/", "https://computersweden.se/feed/"]),
    ("DN", "dn.se",
     ["https://www.dn.se/rss/", "https://www.dn.se/nyheter/m/rss/"]),
    ("Aftonbladet", "aftonbladet.se",
     ["https://www.aftonbladet.se/nyheter/rss.xml", "https://www.aftonbladet.se/rss/nyheter.xml"]),
    ("SweClockers", "sweclockers.com",
     ["https://www.sweclockers.com/feeds/nyheter"]),
    ("SVT Nyheter", "svt.se",
     ["https://www.svt.se/nyheter/om/cyberattacker/rss.xml", "https://www.svt.se/nyheter/inrikes/rss.xml", "https://www.svt.se/nyheter/rss.xml"]),
    ("Dagens Samhälle", "dagenssamhalle.se",
     ["https://www.dagenssamhalle.se/rss.xml", "https://www.dagenssamhalle.se/feed/", "https://www.dagenssamhalle.se/rss"]),
    ("BleepingComputer (engelska)", "bleepingcomputer.com",
     ["https://www.bleepingcomputer.com/feed/"], "en"),
    ("The Record (engelska)", "therecord.media",
     ["https://therecord.media/feed", "https://therecord.media/feed/"], "en"),
    ("The Hacker News (engelska)", "thehackernews.com",
     ["https://feeds.feedburner.com/TheHackersNews", "https://thehackernews.com/feeds/posts/default"], "en"),
    ("Krebs on Security (engelska)", "krebsonsecurity.com",
     ["https://krebsonsecurity.com/feed/"], "en"),
]

# Ordning spelar roll: första träffen avgör kategorin.
KATEGORIER = [
    ("Ransomware", r"ransomware|utpressningsvirus|utpressningstroj|krypterade? (?:filer|system)|lösensumma|lösen(?:belopp)?\b.{0,30}(?:hacker|attack|angrip)"),
    ("Dataintrång", r"dataintr[åa]ng|hackerattack|hackad[e]?\b|hackare|hackades|har hackats|intr[åa]ng i (?:systemen|systemet|it-)|cyberattack|it-attack|dataangrepp|dataattack"),
    ("Dataläcka", r"datal[äa]cka|personuppgifter (?:har )?l[äa]ckt|l[äa]ckta (?:uppgifter|personuppgifter|kunddata)|uppgifter (?:har )?l[äa]ckt|kunduppgifter.{0,20}(?:stulna|l[äa]ckt)"),
    ("DDoS", r"\bddos\b|överbelastningsattack"),
    ("It-incident", r"it-incident|it-haveri|it-st[öo]rning|it-problem|it-driftst[öo]rning|säkerhetsincident|cyberincident|it-säkerhetsincident"),
    ("Sårbarhet", r"s[åa]rbarhet(?:en)?\b.{0,40}(?:utnyttj|attack|hacker)|zero-?day|nolldagars"),
]
_KAT = [(n, re.compile(rx, re.I)) for n, rx in KATEGORIER]

# Engelska källor: samma kategorinamn. Rubriker som nämner Sverige hamnar under Sverige, övriga under Världen.
SVERIGE = re.compile(r"\bswed(?:en|ish|es)\b|\bsweden's\b|stockholm|gothenburg|g[öo]teborg|malm[öo]|uppsala", re.I)
KATEGORIER_EN = [
    ("Ransomware", r"ransomware|ransom demand|extortion"),
    ("Dataläcka", r"data (?:breach|leak)|leaked|stolen data|exposed (?:data|records)|personal data"),
    ("Dataintrång", r"cyber ?attack|hack(?:ed|ers?|ing)?\b|breach|intrusion|compromis"),
    ("DDoS", r"\bddos\b|denial[- ]of[- ]service"),
    ("Sårbarhet", r"zero-?day|vulnerabilit|actively exploited"),
    ("It-incident", r"outage|it incident|cyber incident"),
]
_KAT_EN = [(n, re.compile(rx, re.I)) for n, rx in KATEGORIER_EN]


def kategori_en(titel, ingress="", krav_sverige=False):
    """Som kategori(), men för engelska rubriker. Med krav_sverige måste Sverige nämnas i rubriken eller ingressen."""
    if krav_sverige and not SVERIGE.search(titel or "") and not SVERIGE.search(ingress or ""):
        return None
    for text in (titel, ingress):
        for namn, rx in _KAT_EN:
            if rx.search(text or ""):
                return namn
    return None


def kategori(titel, ingress=""):
    """Returnerar kategorins namn om rubriken (eller ingressen) handlar om en it-incident, annars None.
    Rubriken väger tyngst: en träff bara i ingressen räknas, men rubriken testas först."""
    for text in (titel, ingress):
        for namn, rx in _KAT:
            if rx.search(text or ""):
                return namn
    return None


def _rensa(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= MAX_LANGD else s[:MAX_LANGD - 1].rstrip() + "…"


def _datum(txt):
    txt = (txt or "").strip()
    if not txt:
        return None
    try:
        d = parsedate_to_datetime(txt)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(txt.replace("Z", "+00:00"))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d


def _lank_ok(lank, doman):
    p = urlparse(lank or "")
    host = (p.hostname or "").lower()
    return p.scheme == "https" and (host == doman or host.endswith("." + doman))


def tolka(xml_bytes, namn, doman, nu, sprak="sv"):
    """Plockar ut [{titel, kalla, lank, datum, kat}] ur ett RSS- eller Atom-flöde. Ogiltiga poster hoppas över."""
    root = ET.fromstring(xml_bytes)
    ut = []
    poster = [(e, "rss") for e in root.iter("item")] + [(e, "atom") for e in root.iter("{http://www.w3.org/2005/Atom}entry")]
    for e, typ in poster:
        if typ == "rss":
            titel = _rensa(e.findtext("title"))
            lank = (e.findtext("link") or "").strip()
            d = _datum(e.findtext("pubDate") or e.findtext("{http://purl.org/dc/elements/1.1/}date"))
            ingress = _rensa(e.findtext("description"))
        else:
            ns = "{http://www.w3.org/2005/Atom}"
            titel = _rensa(e.findtext(ns + "title"))
            lk = e.find(ns + "link")
            lank = (lk.get("href") if lk is not None else "") or ""
            d = _datum(e.findtext(ns + "published") or e.findtext(ns + "updated"))
            ingress = _rensa(e.findtext(ns + "summary"))
        if not titel or d is None or not _lank_ok(lank, doman):
            continue
        if not (0 <= (nu - d).total_seconds() <= DAGAR * 86400 + 3600):
            continue
        kat = (kategori_en if sprak == "en" else kategori)(titel, ingress)
        region = "sverige" if sprak != "en" or SVERIGE.search(titel) or SVERIGE.search(ingress) else "varlden"
        if kat:
            ut.append({"titel": titel, "kalla": namn, "lank": lank, "datum": d, "kat": kat, "region": region})
    return ut


def samla(hamta, nu, tz):
    """hamta(url) -> bytes (kastar vid fel). Returnerar (lista, antal_fungerande_kallor).
    Dubbletter (samma länk eller samma rubrik) tas bort, nyast först."""
    alla, ok = [], 0
    for kalla in KALLOR:
        namn, doman, urls = kalla[:3]
        sprak = kalla[3] if len(kalla) > 3 else "sv"
        for url in urls:
            try:
                alla += tolka(hamta(url), namn, doman, nu, sprak)
                ok += 1
                break
            except Exception:     # nät, tom svar, trasig XML: pröva nästa adress
                continue
    sett, ut = set(), []
    for x in sorted(alla, key=lambda x: x["datum"], reverse=True):
        nyckel = (x["lank"].split("?")[0], re.sub(r"\W+", "", x["titel"].lower()))
        if nyckel[0] in sett or nyckel[1] in sett:
            continue
        sett.update(nyckel)
        ut.append(dict(x, datum=x["datum"].astimezone(tz).date().isoformat()))
    sv = [x for x in ut if x["region"] == "sverige"][:MAX_RUBRIKER]
    vl = [x for x in ut if x["region"] == "varlden"][:MAX_RUBRIKER]
    return sorted(sv + vl, key=lambda x: x["datum"], reverse=True), ok


def grupper(lista):
    """[(datum, [poster])] nyast först, för listan i mallen."""
    g = {}
    for x in lista:
        g.setdefault(x["datum"], []).append(x)
    return sorted(g.items(), reverse=True)


def demo(idag):
    d = idag.isoformat()
    g = (idag - timedelta(days=1)).isoformat()
    return [
        {"titel": "Exempel: Företag drabbat av dataintrång (demo)", "kalla": "Computer Sweden", "lank": "https://www.computersweden.se/", "datum": d, "kat": "Dataintrång", "region": "sverige"},
        {"titel": "Exempel: Kommun utsatt för ransomware (demo)", "kalla": "DN", "lank": "https://www.dn.se/", "datum": d, "kat": "Ransomware", "region": "sverige"},
        {"titel": "Exempel: Tjänsten nere efter DDoS (demo)", "kalla": "Aftonbladet", "lank": "https://www.aftonbladet.se/", "datum": g, "kat": "DDoS", "region": "sverige"},
        {"titel": "Example: Hospital hit by ransomware (demo)", "kalla": "BleepingComputer (engelska)", "lank": "https://www.bleepingcomputer.com/", "datum": d, "kat": "Ransomware", "region": "varlden"},
        {"titel": "Example: Zero-day exploited in VPN appliances (demo)", "kalla": "The Record (engelska)", "lank": "https://therecord.media/", "datum": g, "kat": "Sårbarhet", "region": "varlden"},
    ]


def egna(sokvag):
    """Våra egna nyheter ur nyheter_egna.json: [{datum, rubrik, text, lank}], nyast först. Ogiltiga poster hoppas över."""
    import json
    try:
        rader = json.loads(Path(sokvag).read_text(encoding="utf-8")).get("poster") or []
    except Exception:
        return []
    ut = []
    for p in rader:
        try:
            datetime.strptime(p["datum"], "%Y-%m-%d")
            if not p.get("rubrik") or not p.get("text"):
                continue
        except (KeyError, ValueError, TypeError):
            continue
        ut.append({"datum": p["datum"], "rubrik": p["rubrik"], "text": p["text"], "lank": p.get("lank") or ""})
    return sorted(ut, key=lambda x: x["datum"], reverse=True)   # stabilt: lika datum behåller filens ordning
