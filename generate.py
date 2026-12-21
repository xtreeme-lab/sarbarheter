#!/usr/bin/env python3
"""Bygger hela webbplatsen Sårbarheter.se som statiska filer i mappen site/.

    python generate.py            hämtar riktiga data (CISA, NVD, FIRST) och bygger sidan
    python generate.py --demo     bygger med påhittad exempeldata, helt utan internet

Förhandsgranska:  cd site  och sedan  python -m http.server 8000  ->  http://localhost:8000

Miljövariabler (alla valfria):
    NVD_API_KEY      gratisnyckel från nvd.nist.gov, gör hämtningen av CVSS mycket snabbare
    SITE_URL         sidans adress, används i sitemap och som kanonisk adress
    SITE_DOMAIN      domänen i punycode om en CNAME-fil ska skrivas (GitHub Pages)
    CONTACT_EMAIL    visas på Om-sidan om den är satt
    NVD_TIDSBUDGET   max sekunder som får gå åt till NVD per körning (standard 600)
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

import catalog
import cvss
import cwenamn

HERE = Path(__file__).resolve().parent

KEV_URLS = [
    "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
    "https://raw.githubusercontent.com/cisagov/kev-data/refs/heads/develop/known_exploited_vulnerabilities.json",
]
NVD_API = "https://services.nvd.nist.gov/rest/json/cves/2.0"
CVE_ORG_API = "https://cveawg.mitre.org/api/cve/"
EPSS_API = "https://api.first.org/data/v1/epss"
HEADERS = {"User-Agent": "sarbarheter.se/1.0 (+https://xn--srbarheter-15a.se)"}

NVD_API_KEY = os.environ.get("NVD_API_KEY", "").strip() or None
SITE_URL = os.environ.get("SITE_URL", "https://xn--srbarheter-15a.se").rstrip("/")
SITE_DOMAIN = os.environ.get("SITE_DOMAIN", "").strip()
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "").strip()
NVD_TIDSBUDGET = int(os.environ.get("NVD_TIDSBUDGET", "600"))
NVD_PAUS = 0.7 if NVD_API_KEY else 6.5      # NVD tillåter 50 anrop/30 s med nyckel, 5 utan

DAGAR_BAKAT = 90      # sårbarheter som lades till i CISA:s lista senaste 90 dagarna
MAX_VISADE = 150      # högst så här många kort
MIN_VISADE = 30       # minst så här många även om det varit lugnt
STAT_DAGAR = 30       # statistik och diagram räknas på senaste 30 dagarna
NYA_DAGAR = 7         # "NY"-märket
ICKE_KEV_DAGAR = 14   # nya kritiska sårbarheter som inte (ännu) är bekräftat utnyttjade: publicerade senaste 14 dagarna
NYASTE_OVRIGA = 40   # plus så många av de nyaste övriga kritiska
MAX_ICKE_KEV = 60     # högst så här många sådana kort

TZ = ZoneInfo("Europe/Stockholm")


def logga(*a):
    print(*a, file=sys.stderr, flush=True)


# ------------------------------------------------------------------ Hämtning
def hamta_kev():
    fel = []
    for url in KEV_URLS:
        try:
            r = requests.get(url, timeout=30, headers=HEADERS)
            r.raise_for_status()
            data = r.json().get("vulnerabilities", [])
            if data:
                return data, url.split("/")[2]
            fel.append(f"{url.split('/')[2]}: tom lista")
        except Exception as e:  # noqa: BLE001
            fel.append(f"{url.split('/')[2]}: {e}")
    raise SystemExit("Kunde inte hämta CISA:s lista, avbryter så att den publicerade sidan lämnas orörd.\n  " + "\n  ".join(fel))


CERTSE_FLODE = "https://www.cert.se/feed.rss"
CERTSE_DAGAR = 7      # visa blixtmeddelanden som är högst så här gamla
CERTSE_BLINK_DAGAR = 3  # blinkar bara de första dagarna


def tolka_certse(xml_text, idag):
    """Plockar ut blixtmeddelanden (BMåå-nnn) ur CERT-SE:s RSS. Returnerar [{bm, titel, lank, datum}], nyast först.
    Bara rubrik, datum och länk sparas, ingen text kopieras. Länken måste gå till cert.se."""
    import xml.etree.ElementTree as ET
    from email.utils import parsedate_to_datetime
    from urllib.parse import urlparse
    ut = []
    root = ET.fromstring(xml_text)
    for it in root.iter("item"):
        titel = (it.findtext("title") or "").strip()
        m = re.match(r"^(BM\d{2}-\d{3})\b[\s:–-]*(.*)$", titel)
        lank = (it.findtext("link") or "").strip()
        if not m or urlparse(lank).scheme != "https" or (urlparse(lank).hostname or "") not in ("cert.se", "www.cert.se"):
            continue
        try:
            d = parsedate_to_datetime(it.findtext("pubDate") or "").astimezone(TZ).date()
        except (TypeError, ValueError):
            continue
        if 0 <= (idag - d).days <= CERTSE_DAGAR:
            ut.append({"bm": m.group(1), "titel": m.group(2).strip() or titel, "lank": lank, "datum": d.isoformat(),
                       "ny": (idag - d).days <= CERTSE_BLINK_DAGAR})
    ut.sort(key=lambda x: x["datum"], reverse=True)
    return ut[:2]


def hamta_certse(idag):
    """Hämtar färska blixtmeddelanden från CERT-SE. Misslyckas det visas ingen ruta, bygget påverkas inte."""
    try:
        r = requests.get(CERTSE_FLODE, timeout=20, headers=HEADERS)
        r.raise_for_status()
        lista = tolka_certse(r.content, idag)
        logga(f"CERT-SE: {len(lista)} färska blixtmeddelanden")
        return lista
    except Exception as e:   # nätfel, trasig XML, ändrat flöde
        logga("CERT-SE: kunde inte läsa flödet:", type(e).__name__)
        return []


def _hamta_bytes(url):
    r = requests.get(url, timeout=20, headers=HEADERS)
    r.raise_for_status()
    return r.content


def hamta_epss(cves, datum=None):
    """Returnerar {cve: {"epss", "perc", "datum"}}. Fel ger tomt resultat, inte avbrott."""
    ut = {}
    for i in range(0, len(cves), 100):
        bit = cves[i:i + 100]
        params = {"cve": ",".join(bit)}
        if datum:
            params["date"] = datum
        try:
            r = requests.get(EPSS_API, params=params, timeout=30, headers=HEADERS)
            r.raise_for_status()
            for rad in r.json().get("data", []):
                ut[rad["cve"]] = {"epss": float(rad["epss"]), "perc": float(rad.get("percentile") or 0),
                                  "datum": rad.get("date", "")}
        except Exception as e:  # noqa: BLE001
            logga(f"EPSS: hämtning misslyckades ({e}), fortsätter utan")
            break
    return ut


def rensa_beskrivning(text, vendor="", product=""):
    """Städar CISA:s beskrivningstext: ensamt citationstecken i början (utan motsvarande slut) och upprepat
    namn i början ("UnrealIRCd UnrealIRCd contains" blir "UnrealIRCd contains")."""
    t = (text or "").strip()
    if t[:1] in "\"“" and t.count("\"") + t.count("“") + t.count("”") == 1:
        t = t[1:].lstrip()
    m = re.match(r"^(\S+(?: \S+)?) \1\b", t, re.I)     # samma ord (eller ordpar) två gånger i början
    if m:
        t = m.group(1) + t[m.end():]
    return t


def klipp(text, n):
    """Kortar till högst n tecken vid hel mening eller helt ord, aldrig mitt i ett ord."""
    text = (text or "").strip()
    if len(text) <= n:
        return text
    bit = text[:n]
    m = max(bit.rfind(". "), bit.rfind("! "), bit.rfind("? "))
    if m >= n * 0.5:
        return bit[:m + 1]
    return bit[:bit.rfind(" ")].rstrip(" ,;:-") + "…" if " " in bit else bit + "…"


def _cpe_vendor_produkt(cve):
    """Plockar leverantör och produkt ur första CPE-raden i NVD-posten (om det finns någon)."""
    for konf in cve.get("configurations", []) or []:
        for nod in konf.get("nodes", []) or []:
            for m in nod.get("cpeMatch", []) or []:
                delar = (m.get("criteria") or "").split(":")
                if len(delar) > 5 and delar[3] not in ("", "*", "-"):
                    def snygg(t):
                        return ("" if t in ("*", "-") else t.replace("_", " ").strip().upper() if len(t) <= 3 else t.replace("_", " ").strip().title())
                    return snygg(delar[3]), snygg(delar[4])
    return "", ""


def _lev_fran_cve_org(cid, lev_cache):
    """Leverantör och produkt enligt den som rapporterat sårbarheten (CVE.org). Sparas i lev_cache."""
    if cid in lev_cache:
        return lev_cache[cid]
    try:
        r = requests.get(CVE_ORG_API + cid, headers=HEADERS, timeout=15)
        if r.status_code != 200:
            return None                      # försöker igen vid nästa körning
        for a in (r.json().get("containers", {}).get("cna", {}).get("affected", []) or []):
            lev, prod = (a.get("vendor") or "").strip(), (a.get("product") or "").strip()
            if lev.lower() in ("n/a", "unknown", "") and prod.lower() in ("n/a", "unknown", ""):
                continue
            lev = "" if lev.lower() in ("n/a", "unknown") else lev
            prod = "" if prod.lower() in ("n/a", "unknown") else prod
            lev_cache[cid] = [lev, prod]
            return lev_cache[cid]
        lev_cache[cid] = ["", ""]            # finns inte angivet, fråga inte igen
    except Exception as e:  # noqa: BLE001
        logga(f"CVE.org {cid}: {e}")
    return lev_cache.get(cid)


def hamta_nvd_nya(idag, kev_ids, lev_cache=None):
    """Nya kritiska sårbarheter (CVSS kritisk) från NVD som ännu inte finns i CISA:s lista.
    Returnerar (lista med KEV-lika poster, {cve: nvd-post}). Fel ger tomma resultat, inte avbrott."""
    hdr = dict(HEADERS)
    if NVD_API_KEY:
        hdr["apiKey"] = NVD_API_KEY
    nu = datetime.now(timezone.utc).replace(tzinfo=None)
    start = (nu - timedelta(days=ICKE_KEV_DAGAR)).strftime("%Y-%m-%dT00:00:00.000")
    slut = nu.strftime("%Y-%m-%dT%H:%M:%S.000")
    lev_cache = {} if lev_cache is None else lev_cache
    funna, posts = {}, {}
    antal_poster = 0
    # Hämtar ALLA nya poster och väljer ut de kritiska här. NVD:s eget filter (cvssV3Severity) missar poster
    # där bara tillverkaren/CNA har angett betyget, vilket är vanligt de första dagarna.
    for sev in (None,):
        index = 0
        for _ in range(12):
            try:
                r = requests.get(NVD_API, headers=hdr, timeout=90, params={
                    "pubStartDate": start, "pubEndDate": slut,
                    "resultsPerPage": 2000, "startIndex": index})
            except Exception as e:  # noqa: BLE001
                logga(f"NVD nya: {e}")
                break
            if r.status_code != 200:
                logga(f"NVD nya: HTTP {r.status_code} ({sev})")
                break
            data = r.json()
            antal_poster += len(data.get("vulnerabilities", []))
            for rad in data.get("vulnerabilities", []):
                cve = rad.get("cve", {})
                cid = cve.get("id", "")
                if not cid or cid in kev_ids or cid in funna or cve.get("vulnStatus") == "Rejected":
                    continue
                post = {"ts": time.time()}
                post.update(cvss.tolka_nvd({"vulnerabilities": [rad]}))
                if (post.get("score") or 0) < 9.0:
                    continue
                besk = next((d.get("value", "") for d in cve.get("descriptions", []) if d.get("lang") == "en"), "")
                lev, prod = _cpe_vendor_produkt(cve)
                forsta = re.split(r"(?<=[.!?])\s", besk.strip(), maxsplit=1)[0] if besk else cid
                refs = _referenser(cve)   # [(url, typ)]
                funna[cid] = {
                    "cveID": cid, "vendorProject": lev or "Okänd leverantör", "product": ("" if prod == lev else prod) or "–",
                    "vulnerabilityName": klipp(forsta, 140), "shortDescription": klipp(besk, 500),
                    "dateAdded": post["published"], "dueDate": "", "requiredAction": "",
                    "knownRansomwareCampaignUse": "", "notes": " ; ".join(u for u, _ in refs), "_ref_typ": dict(refs), "_kev": False}
                posts[cid] = post
            index += data.get("resultsPerPage", 0)
            if index >= data.get("totalResults", 0):
                break
            time.sleep(NVD_PAUS)
        time.sleep(NVD_PAUS)
    # NVD hinner ofta inte koppla en ny sårbarhet till en produkt: fråga då CVE.org (max 150 per körning)
    saknar = sorted((v for v in funna.values() if v["vendorProject"] == "Okänd leverantör"),
                    key=lambda v: v["dateAdded"], reverse=True)
    hamtade = 0
    for v in saknar:
        if v["cveID"] not in lev_cache:
            if hamtade >= 150:
                break
            hamtade += 1
            time.sleep(0.2)
        res = _lev_fran_cve_org(v["cveID"], lev_cache)
        if res and (res[0] or res[1]):
            v["vendorProject"] = res[0] or "Okänd leverantör"
            v["product"] = res[1] or "–"
            if res[0] and res[1].lower() == res[0].lower():
                v["product"] = "–"
    lista = list(funna.values())
    # Sådana som berör vanliga system i företag först, därefter nyast
    lista.sort(key=lambda v: (bool(catalog.matcha(v["vendorProject"], v["product"], v["vulnerabilityName"])),
                              v["dateAdded"]), reverse=True)
    # Alla som matchar vanliga system (högst MAX_ICKE_KEV) plus de allra nyaste övriga,
    # så att en ny kritisk sårbarhet inte försvinner bara för att kön är lång
    traff = [v for v in lista if catalog.matcha(v["vendorProject"], v["product"], v["vulnerabilityName"])][:MAX_ICKE_KEV]
    ovriga = sorted((v for v in lista if v not in traff), key=lambda v: v["dateAdded"], reverse=True)
    lista = traff + ovriga[:NYASTE_OVRIGA]
    logga(f"NVD nya: läste {antal_poster} nya poster, {len(funna)} kritiska (CVSS 9,0+) som inte är bekräftat utnyttjade, visar {len(lista)}")
    # Kompakt förteckning över ALLA, så att inget går förlorat: sökbar på sajten utan att fylla sidan
    arkiv = []
    for v in sorted(funna.values(), key=lambda v: (v["dateAdded"], posts[v["cveID"]].get("score") or 0), reverse=True):
        arkiv.append({"c": v["cveID"], "l": "" if v["vendorProject"] == "Okänd leverantör" else v["vendorProject"],
                      "p": "" if v["product"] == "–" else v["product"], "n": v["vulnerabilityName"][:110],
                      "s": posts[v["cveID"]].get("score"), "d": v["dateAdded"][:10],
                      "t": catalog.matcha(v["vendorProject"], v["product"], v["vulnerabilityName"])})
    return lista, {v["cveID"]: posts[v["cveID"]] for v in lista}, arkiv


def _behover_nvd(post, nu):
    if not post:
        return True
    alder = nu - post.get("ts", 0)
    # Saknas betyg försöker vi igen efter en timme, annars uppdaterar vi var tredje dag.
    return alder > 3600 if post.get("score") is None else alder > 3 * 86400


def hamta_nvd(cves, cache):
    """Fyller cachen med CVSS, vektor, CWE och publiceringsdatum från NVD (långsamt, med paus)."""
    nu = time.time()
    att_hamta = [c for c in cves if _behover_nvd(cache.get(c), nu)]
    if not att_hamta:
        logga("NVD: allt finns redan i cachen")
        return
    logga(f"NVD: {len(att_hamta)} poster att hämta ({'med' if NVD_API_KEY else 'utan'} API-nyckel)")
    hdr = dict(HEADERS)
    if NVD_API_KEY:
        hdr["apiKey"] = NVD_API_KEY
    start, klara, fel_i_rad = time.time(), 0, 0
    for cve in att_hamta:
        if time.time() - start > NVD_TIDSBUDGET:
            logga(f"NVD: tidsbudgeten på {NVD_TIDSBUDGET} s är slut, resten tas vid nästa körning")
            break
        try:
            r = requests.get(NVD_API, params={"cveId": cve}, headers=hdr, timeout=30)
        except Exception as e:  # noqa: BLE001
            fel_i_rad += 1
            logga(f"NVD: {cve}: {e}")
            if fel_i_rad >= 3:
                break
            continue
        if r.status_code in (403, 429):
            logga(f"NVD: stoppade anropen (HTTP {r.status_code}), försöker igen vid nästa körning")
            break
        if r.status_code != 200:
            logga(f"NVD: {cve}: HTTP {r.status_code}")
            continue
        fel_i_rad = 0
        post = {"ts": time.time()}
        post.update(cvss.tolka_nvd(r.json()))
        cache[cve] = post
        klara += 1
        time.sleep(NVD_PAUS)
    logga(f"NVD: hämtade {klara} poster")


# ------------------------------------------------------------------ Beräkningar
def dagar_mellan(datum, idag):
    try:
        return (idag - datetime.strptime(datum, "%Y-%m-%d").date()).days
    except (ValueError, TypeError):
        return None


NIVAER = {1: ("KRITISK", "p-crit"), 2: ("HÖG", "p-high"), 3: ("MEDEL", "p-med"), 4: ("LÄGRE", "p-low")}


def _niva_forklaring(niva, kev, poang, ransom, epss, score):
    """En mening som förklarar varför nivån inte är högre. Ändrar inte beräkningen, bara texten."""
    if niva == 1:
        return ""
    if not kev:
        if niva == 2:
            return ("Hög och inte Kritisk eftersom ingen har bekräftat att sårbarheten utnyttjas. "
                    "Nya sårbarheter får inte nivån Kritisk förrän utnyttjande är bekräftat, även om CVSS är högt.")
        return ("Ingen har bekräftat att sårbarheten utnyttjas, och varken CVSS eller EPSS är tillräckligt hög för nivån Hög.")
    saknas = []
    if not ransom:
        saknas.append("ingen känd ransomware-koppling")
    if epss is None:
        saknas.append("EPSS saknas")
    elif epss < 0.1:
        saknas.append(f"låg EPSS ({epss * 100:.1f} %)".replace(".", ","))
    elif epss < 0.5:
        saknas.append(f"EPSS under 50 % ({epss * 100:.0f} %)")
    if score is None:
        saknas.append("CVSS-betyg saknas ännu")
    elif score < 9.0:
        saknas.append(f"CVSS under 9,0 ({score:.1f})".replace(".", ","))
    return ("Utnyttjas redan, men nivån är " + NIVAER[niva][0].lower() + " eftersom poängen är "
            + str(poang) + " av de 5 som krävs för Kritisk" + (": " + ", ".join(saknas) if saknas else "") + ".")


def riskniva(ransom, epss, score, kev=True):
    """Offentlig, förklarbar risknivå. Alla poster är redan aktivt utnyttjade (1 poäng).
    Ransomware +2, EPSS >=50 % +2 (>=10 % +1), CVSS >=9,0 +2 (>=7,0 +1).
    Kritisk >=5, Hög 3-4, Medel 2, Lägre 1."""
    if not kev:
        # Inte bekräftat utnyttjad: aldrig "Kritisk". Hög vid CVSS >= 9,0 eller EPSS >= 50 %, annars Medel/Lägre.
        skal = ["inte bekräftat utnyttjad ännu"]
        if score is not None:
            skal.append(f"CVSS {score:.1f}" + (" (kritisk)" if score >= 9 else " (hög)" if score >= 7 else ""))
        else:
            skal.append("CVSS-betyg saknas ännu")
        if epss is not None and epss >= 0.1:
            skal.append(f"{'mycket hög' if epss >= 0.5 else 'förhöjd'} EPSS ({epss * 100:.0f} %)")
        niva = 2 if (score or 0) >= 9.0 or (epss or 0) >= 0.5 else 3 if (score or 0) >= 7.0 or (epss or 0) >= 0.1 else 4
        text, klass = NIVAER[niva]
        return {"niva": niva, "niva_text": text, "niva_klass": klass, "poang": 0, "niva_skal": skal,
                "niva_hint": _niva_forklaring(niva, False, 0, ransom, epss, score)}
    poang, skal = 1, []
    if ransom:
        poang += 2
        skal.append("används i ransomware-kampanjer")
    if epss is not None:
        if epss >= 0.5:
            poang += 2
            skal.append(f"mycket hög EPSS ({epss * 100:.0f} %)")
        elif epss >= 0.1:
            poang += 1
            skal.append(f"förhöjd EPSS ({epss * 100:.0f} %)")
    if score is not None:
        if score >= 9.0:
            poang += 2
            skal.append(f"CVSS {score:.1f} (kritisk)")
        elif score >= 7.0:
            poang += 1
            skal.append(f"CVSS {score:.1f} (hög)")
    else:
        skal.append("CVSS-betyg saknas ännu")
    niva = 1 if poang >= 5 else 2 if poang >= 3 else 3 if poang >= 2 else 4
    text, klass = NIVAER[niva]
    return {"niva": niva, "niva_text": text, "niva_klass": klass, "poang": poang, "niva_skal": skal,
            "niva_hint": _niva_forklaring(niva, True, poang, ransom, epss, score)}


# Sidor som inte är tillverkarens egna: hoppas över när vi letar efter tillverkarens meddelande
_EJ_TILLVERKARE = ("nvd.nist.gov", "cve.org", "mitre.org", "cisa.gov", "exploit-db.com", "packetstormsecurity", "openwall.com",
                   "ycombinator.com", "vuldb.com", "securityfocus.com", "twitter.com", "x.com", "reddit.com", "youtube.com")


def _ar_cisa_radgivning(url):
    """CISA:s egna läsbara rådgivningssidor (inte kataloger, rådata eller GitHub)."""
    return bool(re.match(r"https?://(www\.)?cisa\.gov/news-events/(ics-advisories|ics-medical-advisories|cybersecurity-advisories)/[^/?#]+/?$", (url or "").strip(), re.I))


def _bra_lank(url):
    """Sant om länken kan vara ett säkerhetsmeddelande: inte en kontaktsida, rådata eller någon myndighets/forum-sida."""
    u = (url or "").strip()
    if not u.startswith(("https://", "http://")):
        return False
    delar = u.split("/")
    host = delar[2].lower() if len(delar) > 2 else ""
    sokvag = "/" + "/".join(delar[3:]).lower()
    if _ar_cisa_radgivning(u):
        return True
    if any(d in host for d in _EJ_TILLVERKARE) or "cisa" in host:
        return False
    if "cisagov" in sokvag or "/csaf" in sokvag:                       # CISA:s egna rådata på GitHub
        return False
    if re.search(r"/(contact|contact-us|kontakt|about|support-contact)(/|\.|$)", sokvag):
        return False
    if re.search(r"\.(json|xml|zip|csv|txt|pdf)$", sokvag.split("?")[0]) and "advisor" not in sokvag:
        return False
    return True


def _referenser(cve, max_antal=3):
    """Bra länkar ur NVD:s referenser som [(url, typ)]: typ 'adv' (Vendor Advisory), 'patch' (Patch/Mitigation) eller 'annan'.
    De märkta kommer först. Omärkta kan vara vad som helst, så de får ingen tillverkarstämpel (se hjalplankar)."""
    ordning = {"adv": 0, "patch": 1, "cisa": 2, "annan": 3}
    funna = {}
    for r in cve.get("references", []):
        url = (r.get("url") or "").strip()
        if not _bra_lank(url) or url in funna:
            continue
        tags = r.get("tags") or []
        funna[url] = "cisa" if _ar_cisa_radgivning(url) else "adv" if "Vendor Advisory" in tags else "patch" if ("Patch" in tags or "Mitigation" in tags) else "annan"
    return sorted(funna.items(), key=lambda kv: ordning[kv[1]])[:max_antal]


# Tillverkarnas egna sidor för säkerhetsmeddelanden (för vanliga system i katalogen)
SAKERHETSSIDOR = {
    "windows": ("Microsoft Security Update Guide", "https://msrc.microsoft.com/update-guide/"),
    "exchange": ("Microsoft Security Update Guide", "https://msrc.microsoft.com/update-guide/"),
    "m365": ("Microsoft Security Update Guide", "https://msrc.microsoft.com/update-guide/"),
    "sharepoint": ("Microsoft Security Update Guide", "https://msrc.microsoft.com/update-guide/"),
    "msedge": ("Microsoft Security Update Guide", "https://msrc.microsoft.com/update-guide/"),
    "fortinet": ("Fortinet PSIRT", "https://www.fortiguard.com/psirt"),
    "cisco": ("Cisco Security Advisories", "https://sec.cloudapps.cisco.com/security/center/publicationListing.x"),
    "anyconnect": ("Cisco Security Advisories", "https://sec.cloudapps.cisco.com/security/center/publicationListing.x"),
    "paloalto": ("Palo Alto Networks Security Advisories", "https://security.paloaltonetworks.com/"),
    "apple": ("Apple Security Releases", "https://support.apple.com/en-us/100100"),
    "chrome": ("Chrome Releases", "https://chromereleases.googleblog.com/"),
    "firefox": ("Mozilla Security Advisories", "https://www.mozilla.org/en-US/security/advisories/"),
    "adobe": ("Adobe Security Bulletins", "https://helpx.adobe.com/security.html"),
    "wordpress": ("WordPress säkerhetsnyheter", "https://wordpress.org/news/category/security/"),
    "nodejs": ("Node.js säkerhetsmeddelanden", "https://nodejs.org/en/blog/vulnerability"),
}


def _info_fran(v):
    lev = (v.get("vendorProject") or "").strip()
    return f"Information från {lev}" if lev and lev != "Okänd leverantör" else "Information från företaget"


def hjalplankar(v, taggar, lank):
    """Länkar under 'Vad ska jag göra?'. Bara sådant vi kan stå för: märkt tillverkarmeddelande, rättelse, länk på tillverkarens
    egen domän, tillverkarens säkerhetssida för vanliga system, och CERT-SE."""
    ut, cisa = [], []
    lev = re.sub(r"[^a-z0-9]", "", (v.get("vendorProject") or "").lower())
    for namn, url in lank:
        if namn.startswith("Information från"):
            ut.append((namn, url))
        elif namn.startswith("CISA:s rådgivning"):
            cisa.append((namn, url))
        elif namn == "Rättelse":
            ut.append(("Rättelse (patch)", url))
        elif namn.startswith("Källa") and len(lev) >= 3:
            host = url.split("/")[2].lower().removeprefix("www.")
            if lev in re.sub(r"[^a-z0-9]", "", host):
                ut.append((host, url))
    for t in taggar:
        if t in SAKERHETSSIDOR:
            n, u = SAKERHETSSIDOR[t]
            if u not in [x[1] for x in ut]:
                ut.append((n, u))
    ut.extend(cisa[:1])
    ut.append(("CERT-SE", "https://www.cert.se/"))
    # Två länkar med samma rubrik som pekar olika: lägg till domänen så att man ser skillnaden
    antal = {}
    for n, _ in ut:
        antal[n] = antal.get(n, 0) + 1
    def _tydlig(n, u):
        if antal[n] <= 1:
            return n
        host = u.split("/")[2].lower().removeprefix("www.")
        if n == host:     # rubriken är redan domänen: visa sökvägen i stället för domänen två gånger
            sokv = "/" + "/".join(u.split("/")[3:]).split("?")[0].strip("/")
            return host + (sokv if len(sokv) > 1 else "")[:40]
        return f"{n} ({host})"
    ut = [(_tydlig(n, u), u) for n, u in ut]
    return ut[:5]


def lankar(v):
    cve = v.get("cveID", "")
    ut = [
        ("NVD", f"https://nvd.nist.gov/vuln/detail/{cve}"),
        ("CVE.org", f"https://www.cve.org/CVERecord?id={cve}"),
    ]
    if v.get("_kev", True):
        ut.append(("CISA KEV", f"https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext={cve}"))
    extra = []
    for url in re.findall(r"https?://[^\s;,<>\"']+", v.get("notes", "") or ""):
        url = url.rstrip(".)")
        if url.startswith(("https://nvd.nist.gov", "https://www.cve.org")) or not _bra_lank(url):
            continue
        if _ar_cisa_radgivning(url):
            ut.append(("CISA:s rådgivning (engelska)", url))
            continue
        if url not in [u for _, u in extra]:
            extra.append(("", url))
    typ = v.get("_ref_typ") or {}
    for k, (_, url) in enumerate(extra[:3]):
        if v.get("_kev", True):
            ut.append((_info_fran(v) if k == 0 else f"Källa {k + 1}", url))
        else:
            t = typ.get(url, "annan")
            ut.append((_info_fran(v) if t == "adv" else "Rättelse" if t == "patch" else f"Källa {k + 1}" if k else "Källa", url))
    return ut


def _perc_txt(perc):
    """Percentil som text. Aldrig '100 %' för något som inte är exakt 100: 99,9 i stället för upprundat."""
    p = perc * 100
    if p >= 100:
        return "100"
    if p >= 99:
        return f"{min(p, 99.9):.1f}".replace(".", ",")
    return str(round(p))


def rensa_produkt(vendor, product):
    """Tar bort platshållare och upprepning av tillverkaren i produktnamnet, så att rubriker blir
    "Grafana" och inte "Grafana Grafana", och "Barracuda Networks Email Security Gateway" i stället för
    "Barracuda Networks Barracuda Email Security Gateway". Tom sträng om det inte finns något extra."""
    vendor, product = (vendor or "").strip(), (product or "").strip()
    if product in ("", "–", "-", "—"):
        return ""
    v, p = vendor.lower(), product.lower()
    if p == v:
        return ""
    for prefix in (v, v.split()[0] if v.split() and len(v.split()[0]) >= 4 else ""):
        if prefix and p.startswith(prefix + " "):
            rest = product[len(prefix):].strip()
            return rest if rest and rest.lower() != v else ""
    return product


def rekommendation(v, item):
    """Allmänna råd på svenska. Automatiskt genererade, följ alltid tillverkarens egna anvisningar."""
    prod = f"{v.get('vendorProject', '')} {rensa_produkt(v.get('vendorProject', ''), v.get('product', ''))}".strip()
    if not v.get("_kev", True):
        return [f"Kontrollera om ni använder {prod}. Sårbarheten är ny och kritisk, men vi har inte sett bekräftelse på att den utnyttjas ännu.",
                "Se tillverkarens meddelande (länkarna under Källor) och installera uppdateringen så snart den finns. "
                "Angripare börjar ofta utnyttja nya kritiska sårbarheter inom dagar.",
                "Kan ni inte uppdatera direkt: begränsa åtkomsten från internet och titta efter ovanliga inloggningar i loggarna.",
                "Sårbarheten kan senare läggas till i CISA:s lista över utnyttjade sårbarheter. Då visas den som utnyttjad här."]
    steg = [f"Kontrollera om ni använder {prod}. Sårbarheten utnyttjas redan av angripare, så det är bråttom."]
    action = (v.get("requiredAction") or "").lower()
    steg.append("Installera tillverkarens uppdatering eller följ tillverkarens anvisningar (se länken under Källor).")
    if "discontinue" in action:
        steg.append("Finns ingen åtgärd från tillverkaren: sluta använda produkten eller stäng av den från internet.")
    steg.append("Kan ni inte uppdatera direkt: ta bort åtkomsten från internet, begränsa vilka som kan nå systemet "
                "(till exempel via VPN eller IP-begränsning) och titta efter ovanliga inloggningar i loggarna.")
    if item["ransom"]:
        steg.append("Sårbarheten har använts i ransomware-kampanjer. Kontrollera att ni har säkerhetskopior som "
                    "inte nås från det vanliga nätet.")
    steg.append("Misstänker ni att någon redan utnyttjat sårbarheten: kontakta er IT-leverantör och följ era rutiner "
                "för incidenter. CERT-SE har råd och information.")
    return steg


def typ_av_fel(nvd_cwe, kev_cwe):
    """Första svaghetstypen (CWE) som vi har en svensk förklaring för, annars None."""
    for w in list(nvd_cwe or []) + list(kev_cwe or []):
        m = re.match(r"CWE-(\d+)$", w) if isinstance(w, str) else None
        if m and cwenamn.forklaring(int(m.group(1))):
            n = int(m.group(1))
            return {"id": w, "namn": cwenamn.namn(n), "text": cwenamn.forklaring(n)}
    return None


def bygg_item(v, nvd, epss, bas, idag):
    cve = v["cveID"]
    c = nvd.get(cve) or {}
    e = epss.get(cve)
    score = c.get("score")
    e_val = e["epss"] if e else None
    kev = v.get("_kev", True)
    ransom = v.get("knownRansomwareCampaignUse") == "Known"
    mar = re.match(r"CVE-(\d{4})-", cve)
    cve_ar = int(mar.group(1)) if mar else 0
    pub = c.get("published", "") or ""
    d_sedan = dagar_mellan(v.get("dateAdded", ""), idag)
    d_kvar = None
    if v.get("dueDate"):
        d = dagar_mellan(v["dueDate"], idag)
        d_kvar = -d if d is not None else None
    axes = cvss.axes_fran_vektor(c["vector"]) if c.get("vector") else []
    sev_en, sev_farg = cvss.sev_en_farg(score)
    b = bas.get(cve)
    delta = round((e_val - b) * 100, 2) if e_val is not None and b is not None else None
    ver = c.get("ver", "")
    vendor, product, namn = v.get("vendorProject", ""), v.get("product", ""), v.get("vulnerabilityName", "")
    taggar = catalog.matcha(vendor, product, namn)
    product = rensa_produkt(vendor, product)   # bara för visning, matchningen ovan använder originalet
    namnmap = dict(catalog.KATALOG)

    p = {  # bara vanliga värden, så att posten kan skrivas till data.json och få en signatur
        "cve": cve, "vendor": vendor, "product": product, "name": namn,
        "desc": rensa_beskrivning(v.get("shortDescription", ""), vendor, product), "action": v.get("requiredAction", ""),
        "date": v.get("dateAdded", ""), "due": v.get("dueDate", ""),
        "dagar_sedan": d_sedan, "dagar_kvar": d_kvar,
        "kev": kev, "ny": kev and d_sedan is not None and d_sedan <= NYA_DAGAR,
        "ransom": ransom, "pub": pub,
        "pub_sort": pub or (v.get("dateAdded", "") if cve_ar >= idag.year - 1 else f"{cve_ar}-01-01"),
        "cve_ar": cve_ar, "cve_gammal": bool(cve_ar) and cve_ar < idag.year - 1,
        "score": score, "score_txt": f"{score:.1f}" if score is not None else "–", "cvss_ver": ver,
        "vector": c.get("vector", ""), "expl": c.get("expl"), "impact": c.get("impact"),
        "vsrc": cvss.vektorkalla(c.get("src", ""), c.get("typ", "")),
        "cwe": [cvss.cwe_info(w) for w in c.get("cwe", [])],
        "sev_en": sev_en, "sev_farg": sev_farg,
        "sev_sv": cvss.SV_SEV.get(sev_en, sev_en),
        "chips": [{"k": cvss.SV_KORT.get(cvss.KORTNAMN.get(nm, nm), cvss.KORTNAMN.get(nm, nm)), "v": cvss.SV_VARDE.get(tx, tx),
                   "c": "hi" if f >= 0.7 else "mid" if f >= 0.35 else "lo"}
                  for nm, tx, f in axes],
        "radar_not": ("Axlarna visar CVSS-specifikationens vikter för varje värde, 100 % = mest gynnsamt för en angripare. "
                      + ("För CVSS 4.0 är värdena ungefärliga. " if ver == "4.0" else "")
                      + ("Scope saknar vikt och visas som 0 eller 100 %. " if ver.startswith("3") else "")
                      + "Formen är en visualisering, inte ett mått på risk."),
        "epss": e_val, "epss_pct2": round(e_val * 100, 2) if e_val is not None else None,
        "epss_perc": round(e["perc"] * 100) if e else None, "epss_perc_txt": _perc_txt(e["perc"]) if e else "", "epss_datum": e["datum"] if e else "",
        "epss_delta": delta,
        "taggar": taggar, "taggar_namn": [namnmap[t] for t in taggar if t in namnmap],
        "lankar": lankar(v),
    }
    p["typ"] = typ_av_fel(c.get("cwe"), v.get("cwes"))
    p.update(riskniva(ransom, e_val, score, kev))
    p["rek"] = rekommendation(v, p)
    p["rek_lankar"] = hjalplankar(v, taggar, p["lankar"])
    p["sig"] = hashlib.md5(json.dumps(p, sort_keys=True, default=str).encode()).hexdigest()[:12]
    p["radar"] = Markup(cvss.radar_svg(axes)) if axes else ""   # efter signaturen, den är redan beroende av vektorn
    return p


def urval_av_kev(kev, idag):
    sorterade = sorted(enumerate(kev), key=lambda t: (t[1].get("dateAdded", ""), t[0]), reverse=True)
    lista = [v for _, v in sorterade if (dagar_mellan(v.get("dateAdded", ""), idag) or 0) <= DAGAR_BAKAT][:MAX_VISADE]
    if len(lista) < MIN_VISADE:
        lista = [v for _, v in sorterade[:MIN_VISADE]]
    return lista


# ------------------------------------------------------------------ Skriv sidan
def _rss(items, titel, beskrivning, sjalv, nu_dt):
    """RSS 2.0: en rad per sårbarhet, länk till vår egen sida."""
    from email.utils import format_datetime
    from xml.sax.saxutils import escape
    rader = []
    for i in items[:100]:
        dag = (i.get("date") or i.get("pub_sort") or "")[:10]
        try:
            pub = format_datetime(datetime.strptime(dag, "%Y-%m-%d").replace(hour=12, tzinfo=timezone.utc))
        except ValueError:
            pub = format_datetime(nu_dt.astimezone(timezone.utc))
        namn = f"{i['vendor']} {i['product']}".strip(" –") or i["cve"]
        marke = "UTNYTTJAS" if i["kev"] else "Ej bekräftat utnyttjad"
        lank = f"{SITE_URL}/cve/{i['cve']}/"
        besk = (f"{marke} · {i['niva_text']} · CVSS {i['score_txt']}"
                + (f" · EPSS {i['epss_pct2']} %" if i.get("epss_pct2") is not None else "")
                + (" · används av ransomware" if i["ransom"] else "")
                + f"\n\n{i.get('desc') or i.get('name') or ''}")
        rader.append(f"  <item>\n    <title>{escape('[' + marke + '] ' + namn + ' – ' + i['cve'])}</title>\n    <link>{escape(lank)}</link>\n"
                     f"    <guid isPermaLink=\"true\">{escape(lank)}</guid>\n    <pubDate>{pub}</pubDate>\n"
                     f"    <description>{escape(besk)}</description>\n  </item>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n<channel>\n'
            f"  <title>{escape(titel)}</title>\n  <link>{SITE_URL}/</link>\n  <description>{escape(beskrivning)}</description>\n"
            f"  <language>sv</language>\n  <lastBuildDate>{format_datetime(nu_dt.astimezone(timezone.utc))}</lastBuildDate>\n"
            f'  <atom:link href="{SITE_URL}/{sjalv}" rel="self" type="application/rss+xml"/>\n' + "\n".join(rader) + "\n</channel>\n</rss>\n")


def _csv(items):
    """CSV för Excel (semikolon, UTF-8 med BOM). Maskinläsbart finns i data.json."""
    import csv
    import io
    ut = io.StringIO()
    w = csv.writer(ut, delimiter=";", lineterminator="\r\n")
    w.writerow(["CVE", "Tillverkare", "Produkt", "Namn", "Utnyttjas (CISA)", "Risknivå", "CVSS", "EPSS %", "Ransomware",
                "Publicerad", "Tillagd i CISA", "Åtgärda senast", "Länk"])
    def ren(x):  # skydd mot formelinjektion i Excel: text som börjar med = + - @ får ett inledande '
        x = str(x)
        return "'" + x if x[:1] in ("=", "+", "@") or (x[:1] == "-" and len(x) > 1 and not x[1:2].isdigit()) else x
    for i in items:
        w.writerow([ren(c) for c in [i["cve"], i["vendor"], i["product"], i.get("name", ""), "ja" if i["kev"] else "nej", i["niva_text"],
                    i["score_txt"], i.get("epss_pct2") if i.get("epss_pct2") is not None else "", "ja" if i["ransom"] else "nej",
                    (i.get("pub") or "")[:10], i["date"] if i["kev"] else "", i.get("due", ""), f"{SITE_URL}/cve/{i['cve']}/"]])
    return "\ufeff" + ut.getvalue()


def json_vardering(i):
    return {k: val for k, val in i.items() if k not in ("radar",)}


def las_veckobrev():
    try:
        return json.loads((HERE / "veckobrev.json").read_text(encoding="utf-8"))
    except Exception:
        return {"pa": False, "api": ""}


def las_handelser():
    try:
        return bool(json.loads((HERE / "handelser.json").read_text(encoding="utf-8")).get("pa"))
    except Exception:
        return False


def bygg_sajt(items, ctx, ut, demo):
    try:
        an = json.loads((HERE / "analys.json").read_text(encoding="utf-8"))
    except Exception:
        an = {}
    # Ingen statistik i demoläge (påhittad data)
    ctx = dict(ctx, vb=las_veckobrev(), cf_token="" if demo else (an.get("cloudflare_token") or ""))
    env = Environment(loader=FileSystemLoader(str(HERE / "templates")),
                      autoescape=select_autoescape(["html", "xml"]), trim_blocks=True, lstrip_blocks=True)

    def skriv(sokvag, mall, root, **extra):
        html = env.get_template(mall).render(r=root, **ctx, **extra)
        fil = ut / sokvag
        fil.parent.mkdir(parents=True, exist_ok=True)
        fil.write_text(html, encoding="utf-8")

    idag_txt = ctx["genererad_dag"]
    idag_dt = datetime.strptime(idag_txt, "%Y-%m-%d").date()
    urval = [i for i in items if i["kev"] and i["dagar_sedan"] is not None and i["dagar_sedan"] <= STAT_DAGAR] or items
    niva = Counter(i["niva"] for i in urval)
    stats = {"totalt": len(urval), "kritisk_hog": niva[1] + niva[2], "kritisk": niva[1], "hog": niva[2],
             "ransom": sum(1 for i in urval if i["ransom"]), "nya": sum(1 for i in urval if i["ny"]),
             "idag": sum(1 for i in items if i["kev"] and i["dagar_sedan"] is not None and i["dagar_sedan"] <= 1),
             "ejutn": sum(1 for i in items if not i["kev"]),
             "arkiv": len(ctx.get("arkiv", [])),
             "nykrit": sum(1 for a in ctx.get("arkiv", []) if a["d"] >= (idag_dt - timedelta(days=1)).isoformat())}
    topp = Counter(i["vendor"] for i in urval).most_common(6)
    fordelning = [("Kritisk", niva[1], "p-crit"), ("Hög", niva[2], "p-high"),
                  ("Medel", niva[3], "p-med"), ("Lägre", niva[4], "p-low")]
    ar_lista = sorted({i["cve_ar"] for i in items if i["cve_ar"]}, reverse=True)

    levraknare = Counter(i["vendor"] for i in items if i["vendor"] not in ("Okänd leverantör", "", "–"))
    sysdata = {"cat": {sid: snamn for _g, rader in catalog.GRUPPER for sid, snamn, _rx in rader},
               "lev": [n for n, _ in levraknare.most_common(400)]}
    import kunskap
    import statdata
    import tillverkare
    tlista = tillverkare.bygg(items)
    tv_slug = {t['namn']: t['slug'] for t in tlista}
    def _ld(d):
        d = {"@context": "https://schema.org", "inLanguage": "sv", **d}
        return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    skriv("index.html", "index.html", "", lista=items, hero=items[0] if items else None, stats=stats,
          topp=topp, tv_slug=tv_slug, max_topp=topp[0][1] if topp else 1, fordelning=fordelning, ar_lista=ar_lista,
          grupper=catalog.GRUPPER, sysdata=sysdata, sida_titel="De allvarligaste sårbarheterna just nu, i klartext",
          sida_beskrivning="Svensk översikt över bekräftat utnyttjade och nya kritiska sårbarheter. Välj vilka system ni "
                           "använder och se bara det som berör er. Med CVSS, EPSS och länkar till CERT-SE.",
          kanonisk="/",
          schema=_ld({"@type": "WebSite", "name": "Sårbarheter.se", "url": SITE_URL,
                      "description": "Svensk översikt över bekräftat utnyttjade och nya kritiska sårbarheter."}))
    for i in items:
        skriv(f"cve/{i['cve']}/index.html", "cve.html", "../../", i=i,
              sida_titel=f"{i['cve']} – {i['vendor']} {i['product']}",
              sida_beskrivning=f"{i['cve']}: {i['name']}. Risknivå {i['niva_text'].lower()}, "
                               f"CVSS {i['score_txt']}, EPSS {i['epss_pct2'] if i['epss_pct2'] is not None else '–'} %.",
              kanonisk=f"/cve/{i['cve']}/")
    skriv("nya-kritiska/index.html", "nya_kritiska.html", "../", sida_titel="Alla nya kritiska sårbarheter",
          sida_beskrivning="Alla nya kritiska sårbarheter (CVSS 9,0 eller högre) från NVD de senaste två veckorna som inte är bekräftat utnyttjade, med sök och sortering.",
          kanonisk="/nya-kritiska/", noindex=True, stats=stats)
    skriv("spel/index.html", "spel.html", "../", sida_titel="Bug Hunt",
          sida_beskrivning="Ett litet spel för en kafferast: skjut buggar och virus, slå ditt rekord.",
          kanonisk="/spel/", noindex=True)
    skriv("nyheter/index.html", "nyheter.html", "../", sida_titel="Nyheter om sårbarheter och it-säkerhet",
          sida_beskrivning="Nytt på Sårbarheter.se och rubriker om dataintrång, ransomware och it-incidenter från svenska medier, "
                           "med länk till originalet.",
          kanonisk="/nyheter/")
    # den gamla adressen skickar vidare
    gammal = ut / "handelser" / "index.html"
    gammal.parent.mkdir(parents=True, exist_ok=True)
    gammal.write_text('<!doctype html><html lang="sv"><meta charset="utf-8"><title>Nyheter</title>'
                      '<meta name="robots" content="noindex"><link rel="canonical" href="' + SITE_URL + '/nyheter/">'
                      '<meta http-equiv="refresh" content="0; url=../nyheter/">'
                      '<p>Sidan har flyttat: <a href="../nyheter/">Nyheter</a>.</p></html>', encoding="utf-8")
    def _lpost(i):
        d = datetime.strptime(i["date"][:10], "%Y-%m-%d").date() if i.get("date") else idag_dt
        return statdata.post({"cveID": i["cve"], "vendorProject": i["vendor"], "product": i["product"],
                              "knownRansomwareCampaignUse": "Known" if i["ransom"] else ""}, d, {i["cve"]})
    sorterade = sorted(urval, key=lambda i: (i.get("date") or "", i["cve"]), reverse=True)
    drill_niva = {n: [_lpost(i) for i in sorterade if i["niva"] == n] for n in (1, 2, 3, 4)}
    drill_lev = {namn: [_lpost(i) for i in sorterade if i["vendor"] == namn] for namn, _ in topp}
    skriv("statistik/index.html", "statistik.html", "../", sida_titel="Hotbild och statistik",
          sida_beskrivning="Hotbild och statistik: nya utnyttjade sårbarheter per vecka, drabbade tillverkare på karta, vanligaste sårbarhetstyperna och fördelning av risknivåer. Klicka dig vidare till enskilda sårbarheter.",
          kanonisk="/statistik/", stats=stats, topp=topp, max_topp=topp[0][1] if topp else 1, fordelning=fordelning,
          drill_niva=drill_niva, drill_lev=drill_lev)
    skriv("kunskap/index.html", "kunskap.html", "../", s=None, kunlista=kunskap.SIDOR, kun=kunskap.PER_SLUG,
          kungrupper=kunskap.GRUPPER, borja=kunskap.BORJA_HAR,
          sida_titel="Kunskap om sårbarheter", sida_beskrivning="Korta förklaringar på svenska av CVSS, EPSS, CISA:s lista över utnyttjade sårbarheter, ransomware och patchning.",
          kanonisk="/kunskap/")
    for ks in kunskap.SIDOR:
        skriv(f"kunskap/{ks['slug']}/index.html", "kunskap.html", "../../", s=ks, kunlista=kunskap.SIDOR, kun=kunskap.PER_SLUG,
              sida_titel=ks["titel"], sida_beskrivning=ks["beskrivning"], kanonisk=f"/kunskap/{ks['slug']}/",
              schema=_ld({"@type": "Article", "headline": ks["titel"], "description": ks["beskrivning"],
                          "mainEntityOfPage": f"{SITE_URL}/kunskap/{ks['slug']}/", "dateModified": ks["kontrollerad"],
                          "publisher": {"@type": "Organization", "name": "Sårbarheter.se", "url": SITE_URL}}))
    skriv("tillverkare/index.html", "tillverkare.html", "../", t=None, tlista=tlista, sida_titel="Tillverkare och deras sårbarheter",
          sida_beskrivning="Tillverkare med flera allvarliga sårbarheter, till exempel utnyttjade eller kritiska, samlade på ett ställe.",
          kanonisk="/tillverkare/")
    for t in tlista:
        skriv(f"tillverkare/{t['slug']}/index.html", "tillverkare.html", "../../", t=t, tlista=tlista,
              sida_titel=f"Sårbarheter i {t['namn']}",
              sida_beskrivning=f"{t['antal']} sårbarheter i produkter från {t['namn']}, varav {t['utnyttjade']} bekräftat utnyttjade. "
                               f"Med risknivå och länk till detaljer.",
              kanonisk=f"/tillverkare/{t['slug']}/")
    skriv("om/index.html", "om.html", "../", sida_titel="Om Sårbarheter.se",
          sida_beskrivning="Vad Sårbarheter.se är, var uppgifterna kommer ifrån och hur risknivåerna räknas ut.",
          kanonisk="/om/")
    skriv("integritet/index.html", "integritet.html", "../", sida_titel="Integritet och cookies",
          sida_beskrivning="Hur Sårbarheter.se hanterar personuppgifter och cookies.", kanonisk="/integritet/")
    if ctx["vb"].get("pa"):
        sidor = {"tack": ("Kolla din e-post", "Vi har skickat ett mejl med en länk. Klicka på länken för att bekräfta anmälan. Syns inget mejl, titta i skräpposten."),
                 "bekraftad": ("Anmälan bekräftad", "Tack! Ni får ett veckobrev på måndagar när något kritiskt eller högt berör de system du valt. Inget mejl skickas veckor utan nyheter."),
                 "avslutad": ("Prenumerationen är avslutad", "Din e-postadress är borttagen från veckobrevet."),
                 "ogiltig": ("Länken fungerar inte", "Länken har gått ut eller har redan använts. Anmäl er igen från startsidan om du vill ha veckobrevet.")}
        for nyckel, (rubrik, text) in sidor.items():
            skriv(f"veckobrev/{nyckel}/index.html", "veckobrev.html", "../../", sida_titel=rubrik, sida_beskrivning=rubrik,
                  rubrik=rubrik, text=text, kanonisk=f"/veckobrev/{nyckel}/", noindex=True)
    skriv("404.html", "404.html", "/", sida_titel="Sidan finns inte", sida_beskrivning="Sidan hittades inte.", kanonisk="/")

    # Statiska filer
    shutil.copytree(HERE / "static", ut / "static", dirs_exist_ok=True)

    # data.json – samma uppgifter i maskinläsbar form (grund för en framtida app eller API)
    (ut / "data.json").write_text(json.dumps({
        "genererad": ctx["genererad_iso"], "antal": len(items), "demo": demo,
        "kalla": ctx["kalla"], "sarbarheter": [json_vardering(i) for i in items],
    }, ensure_ascii=False, indent=1, default=str), encoding="utf-8")

    nu_dt = datetime.strptime(ctx["genererad_iso"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    nyast = sorted(items, key=lambda i: (i["pub_sort"], i["date"]), reverse=True)
    (ut / "feed.xml").write_text(_rss(nyast, "Sårbarheter.se – allvarliga sårbarheter",
                                      "Bekräftat utnyttjade och nya kritiska sårbarheter, på svenska.", "feed.xml", nu_dt), encoding="utf-8")
    (ut / "feed-utnyttjade.xml").write_text(_rss([i for i in nyast if i["kev"]], "Sårbarheter.se – bekräftat utnyttjade",
                                                 "Sårbarheter som CISA bekräftat att angripare utnyttjar.", "feed-utnyttjade.xml", nu_dt), encoding="utf-8")
    (ut / "sarbarheter.csv").write_text(_csv(nyast), encoding="utf-8")
    (ut / "kritiska.json").write_text(json.dumps(ctx.get("arkiv", []), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # sitemap och robots
    if not demo:
        urls = ["/", "/om/", "/integritet/", "/kunskap/", "/statistik/", "/tillverkare/"] + [f"/tillverkare/{t['slug']}/" for t in tlista] + ["/nyheter/"] + [f"/kunskap/{k['slug']}/" for k in kunskap.SIDOR] + [f"/cve/{i['cve']}/" for i in items]
        rader = [f"  <url><loc>{SITE_URL}{u}</loc><lastmod>{idag_txt}</lastmod></url>" for u in urls]
        (ut / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                        + "\n".join(rader) + "\n</urlset>\n", encoding="utf-8")
        (ut / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    else:
        (ut / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    (ut / ".nojekyll").write_text("", encoding="utf-8")
    if SITE_DOMAIN and not demo:
        (ut / "CNAME").write_text(SITE_DOMAIN + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--demo", action="store_true", help="använd påhittad exempeldata (inget nätverk)")
    ap.add_argument("--ut", default=str(HERE / "site"), help="mapp att skriva sidan till (standard: site)")
    ap.add_argument("--cache", default=str(HERE / "cache"), help="mapp för NVD-cache (standard: cache)")
    ap.add_argument("--utan-nvd", action="store_true", help="hoppa över NVD (snabbt test, inga CVSS-betyg)")
    args = ap.parse_args()

    nu_dt = datetime.now(TZ)
    idag = nu_dt.date()
    ut, cache_dir = Path(args.ut), Path(args.cache)

    if args.demo:
        import demo
        kev, nvd, epss, bas = demo.data(idag)
        arkiv = demo.arkiv(idag)
        kalla = "demo"
        certse = [{"bm": "BM00-000", "titel": "Exempel på blixtmeddelande (demo)", "lank": "https://www.cert.se/", "datum": idag.isoformat(), "ny": True}]
        urval = urval_av_kev(kev, idag)
        nya, nya_nvd, nya_epss = demo.nya(idag)
        nvd.update(nya_nvd)
        epss.update(nya_epss)
        urval = urval + nya
    else:
        kev, kalla = hamta_kev()
        certse = hamta_certse(idag)
        urval = urval_av_kev(kev, idag)
        cves = [v["cveID"] for v in urval]
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache_fil = cache_dir / "nvd.json"
        nvd = {}
        if cache_fil.exists():
            try:
                nvd = json.loads(cache_fil.read_text(encoding="utf-8"))
            except (ValueError, OSError):
                logga("NVD: cachen var trasig och nollställs")
        if not args.utan_nvd:
            try:
                hamta_nvd(cves, nvd)
            finally:
                cache_fil.write_text(json.dumps(nvd, ensure_ascii=False), encoding="utf-8")
        nya, arkiv = [], []
        if not args.utan_nvd:
            lev_fil = cache_dir / "leverantorer.json"
            lev_cache = {}
            try:
                lev_cache = json.loads(lev_fil.read_text(encoding="utf-8")) if lev_fil.exists() else {}
            except (ValueError, OSError):
                lev_cache = {}
            nya, nya_nvd, arkiv = hamta_nvd_nya(idag, {v["cveID"] for v in kev}, lev_cache)
            try:
                lev_fil.write_text(json.dumps(lev_cache, ensure_ascii=False), encoding="utf-8")
            except OSError:
                pass
            nvd.update(nya_nvd)       # används bara i minnet, de sparas inte i cachen
        urval = urval + nya
        cves = [v["cveID"] for v in urval]
        epss = hamta_epss(cves)
        gammal = hamta_epss(cves, (idag - timedelta(days=7)).isoformat())
        bas = {c: d["epss"] for c, d in gammal.items()}

    items = [bygg_item(v, nvd, epss, bas, idag) for v in urval]
    # bekräftat utnyttjade först, därefter övriga (samma gruppering som i webbläsaren)
    items.sort(key=lambda i: (1 if i["kev"] else 0, i["date"] if i["kev"] else i["pub_sort"], i["pub_sort"], -i["niva"], i["epss"] or 0), reverse=True)

    if ut.exists():
        shutil.rmtree(ut)
    ut.mkdir(parents=True)
    ctx = {
        "kalla": kalla, "demo": args.demo, "site_url": SITE_URL, "kontakt": CONTACT_EMAIL,
        "genererad": nu_dt.strftime("%Y-%m-%d %H:%M"), "genererad_dag": idag.isoformat(),
        "genererad_iso": nu_dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "bygg_id": nu_dt.strftime("%Y%m%d%H%M"), "ar": idag.year,
        "arkiv": arkiv, "certse_bm": certse, "antal_katalog": len(kev), "saknar_cvss": sum(1 for i in items if i["score"] is None),
    }
    try:
        import statdata
        ctx["sd"] = statdata.bygg(kev, idag, lokala={i["cve"] for i in items})
    except Exception as e:      # diagram och karta är extra, ett fel där ska aldrig stoppa bygget
        logga(f"Statistik: diagram och karta hoppades över ({e})")
        ctx["sd"] = None
    # Händelser i Sverige: rubriker från svenska medier. Fel ger tom lista, aldrig avbrutet bygge.
    ctx["hd_pa"] = las_handelser()
    import nyheter as _ny
    ctx["egna"] = _ny.egna(HERE / "nyheter_egna.json")
    ctx["hd"] = {"lista": [], "varlden": [], "grupper": [], "ok": 0}
    if ctx["hd_pa"]:
        try:
            import nyheter
            if args.demo:
                lista, ok = nyheter.demo(idag), 1
            else:
                lista, ok = nyheter.samla(lambda u: _hamta_bytes(u), nu_dt, TZ)
                logga(f"Händelser: {len(lista)} rubriker från {ok} källor")
            sv = [x for x in lista if x.get("region") != "varlden"]
            ctx["hd"] = {"lista": sv, "varlden": [x for x in lista if x.get("region") == "varlden"],
                         "grupper": nyheter.grupper(sv), "ok": ok}
        except Exception as e:
            logga(f"Händelser hoppades över ({type(e).__name__})")
    bygg_sajt(items, ctx, ut, args.demo)
    logga(f"Klart: {len(items)} sårbarheter, {ctx['saknar_cvss']} saknar CVSS ännu, skrivet till {ut}")


if __name__ == "__main__":
    main()
