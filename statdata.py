"""Data till statistiksidan: veckodiagram med trend och rutnätskarta över tillverkarnas land.

Allt räknas på CISA:s hela lista (inte bara de poster som visas på startsidan). Ritningen (SVG-koordinater)
görs här så att mallen blir enkel. Inget i den här filen hämtar något från nätet.
"""
import json
import math
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import cwenamn
import leverantorer as L

MAN = ["jan", "feb", "mar", "apr", "maj", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]


def _dag(s):
    return date.fromisoformat((s or "")[:10])


def _kort(d):
    return f"{d.day} {MAN[d.month - 1]}"


def _spann(a, b):
    return f"{a.day}–{b.day} {MAN[b.month - 1]}" if a.month == b.month else f"{_kort(a)}–{_kort(b)}"


def post(v, d, lokala=None):
    """En rad i en detaljlista: CVE med länk (egen sida om den finns, annars NVD), tillverkare och produkt, datum."""
    cve = v.get("cveID") or ""
    lokal = bool(lokala) and cve in lokala
    return {"cve": cve, "lank": f"cve/{cve}/" if lokal else f"https://nvd.nist.gov/vuln/detail/{cve}", "extern": not lokal,
            "vad": " ".join(x for x in (v.get("vendorProject"), v.get("product")) if x), "datum": f"{d.day} {MAN[d.month - 1]} {d.year}",
            "ransom": v.get("knownRansomwareCampaignUse") == "Known", "lev": v.get("vendorProject") or ""}


def _stapel(x, y, w, h, r=4):
    """Stapel med rundade toppar och rak botten (mot basen)."""
    if h <= 0:
        return ""
    r = min(r, h, w / 2)
    return (f"M{x:.1f},{y + h:.1f}V{y + r:.1f}Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f}H{x + w - r:.1f}"
            f"Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f}V{y + h:.1f}Z")


def veckoserie(kev, idag, antal=26, lokala=None):
    """Nya utnyttjade per vecka (måndag till söndag) och glidande medelvärde över fyra veckor."""
    mandag = idag - timedelta(days=idag.weekday())
    forsta = mandag - timedelta(weeks=antal + 2)          # tre veckor extra för medelvärdet
    n = [0] * (antal + 3)
    ransom = [0] * (antal + 3)
    lista = [[] for _ in range(antal + 3)]
    for v in kev:
        try:
            d = _dag(v.get("dateAdded"))
        except ValueError:
            continue
        i = (d - forsta).days // 7
        if 0 <= i < len(n) and d <= idag:
            n[i] += 1
            lista[i].append((d, v))
            if v.get("knownRansomwareCampaignUse") == "Known":
                ransom[i] += 1
    ut = []
    for i in range(3, antal + 3):
        start = forsta + timedelta(weeks=i)
        slut = start + timedelta(days=6)
        pagar = idag < slut
        ut.append({"start": start, "slut": slut, "n": n[i], "ransom": ransom[i], "pagar": pagar,
                   "snitt": sum(n[i - 3:i + 1]) / 4, "vecka": start.isocalendar()[1], "key": start.isoformat(),
                   "poster": [post(v, d, lokala) for d, v in sorted(lista[i], key=lambda x: x[0], reverse=True)]})
    return ut


def trend(veckor):
    """Senaste fyra hela veckorna mot de fyra före. None om det inte går att jämföra."""
    v = [w for w in veckor if not w["pagar"]]
    senaste, fore = sum(w["n"] for w in v[-4:]), sum(w["n"] for w in v[-8:-4])
    if len(v) < 8 or fore == 0:
        return None
    pct = round((senaste - fore) / fore * 100)
    riktning = "lika" if abs(pct) < 10 else ("fler" if pct > 0 else "färre")
    return {"senaste": senaste, "fore": fore, "pct": abs(pct), "riktning": riktning}


def diagram(veckor, bredd=640, hojd=230):
    """SVG-geometri för stapeldiagrammet med trendlinje."""
    vanster, hoger, topp, botten = 34, 8, 12, 26
    pb, ph = bredd - vanster - hoger, hojd - topp - botten
    maxv = max([w["n"] for w in veckor] + [w["snitt"] for w in veckor] + [1])
    ymax = max(10, int(math.ceil(maxv / 10.0) * 10))
    slot = pb / len(veckor)
    bw = slot * 0.66
    y = lambda v: topp + ph - v / ymax * ph
    staplar, punkter, mandader = [], [], []
    senaste_man = None
    for i, w in enumerate(veckor):
        x = vanster + i * slot + (slot - bw) / 2
        h = w["n"] / ymax * ph
        info = f"Vecka {w['vecka']} ({_spann(w['start'], w['slut'])}): {w['n']} nya utnyttjade"
        if w["ransom"]:
            info += f", varav {w['ransom']} med ransomware"
        snitt = f"{w['snitt']:.1f}".replace(".", ",")
        info += f". Snitt fyra veckor: {snitt}"
        if w["pagar"]:
            info += " (veckan pågår)"
        staplar.append({"path": _stapel(x, topp + ph - h, bw, h), "x": vanster + i * slot, "w": slot,
                        "info": info, "pagar": w["pagar"], "n": w["n"], "key": w["key"]})
        punkter.append(f"{vanster + i * slot + slot / 2:.1f},{y(w['snitt']):.1f}")
        if w["start"].day <= 7 and (senaste_man != w["start"].month):
            mandader.append({"x": vanster + i * slot + slot / 2, "t": MAN[w["start"].month - 1]})
            senaste_man = w["start"].month
    rutor = [{"y": y(v), "t": str(int(v))} for v in (0, ymax / 2, ymax)]
    return {"w": bredd, "h": hojd, "vanster": vanster, "hoger": bredd - hoger, "botten_y": topp + ph + 16,
            "staplar": staplar, "linje": " ".join(punkter), "rutor": rutor, "manader": mandader,
            "ymax": ymax, "slut": punkter[-1].split(",") if punkter else None,
            "slutvarde": f"{veckor[-1]['snitt']:.1f}".replace(".", ",") if veckor else ""}


_FORMER = None


def _former():
    """Länderformer (SVG-banor) från data/varldskarta.json. Saknas filen visas kartan utan former."""
    global _FORMER
    if _FORMER is None:
        try:
            _FORMER = json.loads((Path(__file__).resolve().parent / "data" / "varldskarta.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _FORMER = {"vb": [1000, 500], "bas": "", "land": {}}
    return _FORMER


def landkarta(kev, idag, dagar=365, lokala=None):
    """Antal utnyttjade per tillverkarens land de senaste 12 månaderna, färdigt för en världskarta."""
    per = defaultdict(lambda: {"n": 0, "ransom": 0, "lev": Counter(), "rader": []})
    oppen = oklart = totalt = 0
    for v in kev:
        try:
            d = _dag(v.get("dateAdded"))
        except ValueError:
            continue
        if not 0 <= (idag - d).days <= dagar:
            continue
        totalt += 1
        k = L.land_for(v.get("vendorProject"))
        if k == "oppen":
            oppen += 1
        elif k is None:
            oklart += 1
        else:
            p = per[k]
            p["n"] += 1
            p["ransom"] += 1 if v.get("knownRansomwareCampaignUse") == "Known" else 0
            p["lev"][v.get("vendorProject")] += 1
            p["rader"].append((d, v))
    stor = max([p["n"] for p in per.values()] + [1])
    form = _former()

    def info(kod, p):
        namn = L.LANDNAMN[kod]
        s = f"{namn}: {p['n']} utnyttjade senaste 12 månaderna"
        s += f", varav {p['ransom']} med ransomware. " if p["ransom"] else ". "
        return s + "Vanligast: " + ", ".join(f"{a} ({b})" for a, b in p["lev"].most_common(3)) + "."

    lander = []
    for kod, d in form["land"].items():
        p = per.get(kod)
        n = p["n"] if p else 0
        lander.append({"kod": kod, "d": d, "n": n, "o": round(0.45 + 0.55 * math.sqrt(n / stor), 2) if n else 0,
                       "info": info(kod, p) if p else ""})
    chips = [{"kod": k, "namn": L.LANDNAMN[k], "n": p["n"], "info": info(k, p)}
             for k, p in sorted(per.items(), key=lambda kv: -kv[1]["n"])]
    tabell = [{"namn": L.LANDNAMN[k], "n": p["n"], "ransom": p["ransom"],
               "lev": ", ".join(f"{a} ({b})" for a, b in p["lev"].most_common(3))}
              for k, p in sorted(per.items(), key=lambda kv: -kv[1]["n"])]
    paneler = {k: {"namn": L.LANDNAMN[k], "n": p["n"], "ransom": p["ransom"], "lev": p["lev"].most_common(10),
                   "poster": [post(v, d, lokala) for d, v in sorted(p["rader"], key=lambda x: x[0], reverse=True)[:10]]}
               for k, p in sorted(per.items(), key=lambda kv: -kv[1]["n"])}
    return {"vb": form["vb"], "bas": form["bas"], "lander": lander, "chips": chips, "tabell": tabell, "paneler": paneler,
            "totalt": totalt, "oppen": oppen, "oklart": oklart, "karta_n": totalt - oppen - oklart,
            "start_info": chips[0]["info"] if chips else ""}


def cwe_topp(kev, idag, dagar=365, antal=8, lokala=None):
    """Vanligaste svaghetstyperna (CWE) bland sårbarheter som lagts till senaste 12 månaderna.
    En sårbarhet kan ha flera typer och räknas då en gång för varje. Procenten är andelen av de sårbarheter som har en typ angiven."""
    r = Counter()
    ex = defaultdict(list)
    med = 0
    for v in kev:
        try:
            d = _dag(v.get("dateAdded"))
        except ValueError:
            continue
        if not 0 <= (idag - d).days <= dagar:
            continue
        nummer = set()
        for c in v.get("cwes") or []:
            if isinstance(c, str) and c.startswith("CWE-") and c[4:].isdigit():
                nummer.add(int(c[4:]))
        if nummer:
            med += 1
            r.update(nummer)
            for n in nummer:
                ex[n].append((d, v))
    if not med:
        return None
    topp = r.most_common(antal)
    stor = topp[0][1]
    lokala = lokala or set()

    def exempel(n):
        return [post(v, d, lokala) for d, v in sorted(ex[n], key=lambda x: x[0], reverse=True)[:5]]

    rader = [{"num": n, "id": f"CWE-{n}", "namn": cwenamn.namn(n), "forklaring": cwenamn.forklaring(n), "n": c,
              "pct": round(100 * c / med), "bredd": round(100 * c / stor), "exempel": exempel(n),
              "url": f"https://cwe.mitre.org/data/definitions/{n}.html"} for n, c in topp]
    return {"rader": rader, "med": med}


def slutsatser(kev, veckor, idag, cwe=None):
    """Fyra, fem korta meningar om vad som sticker ut just nu. Bara fasta regler på siffrorna, inga bedömningar."""
    ut = []
    t = trend(veckor)
    hela = [w for w in veckor if not w["pagar"]]
    if t:
        if t["riktning"] == "lika":
            ut.append(f"Antalet nya utnyttjade sårbarheter är ungefär detsamma som tidigare: {t['senaste']} de senaste fyra veckorna "
                      f"mot {t['fore']} veckorna före.")
        else:
            ut.append(f"{t['senaste']} nya utnyttjade sårbarheter de senaste fyra veckorna mot {t['fore']} veckorna före, "
                      f"alltså {t['pct']} % {t['riktning']}.")
    # en enda tillverkare som står för det mesta av en vecka (en leverans från CISA)
    for w in reversed(veckor[-6:]):
        if w["n"] < 8:
            continue
        per = Counter()
        for p in w["poster"]:
            per[p["lev"]] += 1
        (namn, antal), = per.most_common(1) or [("", 0)]
        if namn and antal / w["n"] >= 0.5:
            rad = (f"Vecka {w['vecka']} ({_spann(w['start'], w['slut'])}) gäller {antal} av {w['n']} nya {namn}. "
                   "En enskild tillverkare kan ge en topp, så siffran behöver inte betyda en ny våg.")
            if t and w["key"] in {x["key"] for x in hela[-4:]} and t["riktning"] != "lika":
                utan = t["senaste"] - antal
                rad += f" Räknar man bort dem är jämförelsen {utan} mot {t['fore']}."
            ut.append(rad)
            break
    senaste30 = Counter()
    ransom90 = 0
    for v in kev:
        try:
            dagar = (idag - _dag(v.get("dateAdded"))).days
        except ValueError:
            continue
        if 0 <= dagar <= 30:
            senaste30[v.get("vendorProject") or "Okänd leverantör"] += 1
        if 0 <= dagar <= 90 and v.get("knownRansomwareCampaignUse") == "Known":
            ransom90 += 1
    if senaste30:
        (namn, antal), = senaste30.most_common(1)
        ut.append(f"Senaste 30 dagarna lades {sum(senaste30.values())} till, fördelade på {len(senaste30)} tillverkare. "
                  f"Flest gäller {namn} ({antal}).")
    if ransom90:
        ut.append(f"{ransom90} av dem som lagts till senaste 90 dagarna används av ransomware-grupper.")
    if cwe and cwe.get("rader"):
        r = cwe["rader"][0]
        ut.append(f"Vanligaste felet senaste 12 månaderna är {r['namn'].lower()} ({r['pct']} % av dem med angiven typ).")
    return ut


def bygg(kev, idag, lokala=None):
    v = veckoserie(kev, idag, lokala=lokala)
    cwe = cwe_topp(kev, idag, lokala=lokala)
    return {"diagram": diagram(v), "trend": trend(v), "veckor": v, "karta": landkarta(kev, idag, lokala=lokala),
            "cwe": cwe, "slutsatser": slutsatser(kev, v, idag, cwe)}
