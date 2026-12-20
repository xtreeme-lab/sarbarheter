"""Tillverkarsidor: en sida per tillverkare som har minst MIN_POSTER sårbarheter på sajten, plus ett index.
Bara sammanställning av sådant som redan finns i listan, inga egna bedömningar av tillverkaren."""
import re
import unicodedata
from collections import Counter

import leverantorer

MIN_POSTER = 3
OKANDA = ("Okänd leverantör", "", "–")


def slug(namn):
    s = unicodedata.normalize("NFKD", namn.lower().replace("å", "a").replace("ä", "a").replace("ö", "o"))
    s = s.encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "okand"


def landtext(vendor):
    k = leverantorer.land_for(vendor)
    if k == "oppen":
        return "öppen källkod"
    if k:
        return leverantorer.LANDNAMN.get(k, k)
    return ""


def bygg(items, min_poster=MIN_POSTER):
    """Returnerar lista av tillverkare, flest sårbarheter först. Varje post har 'slug', 'namn', 'poster' (nyast först)."""
    per = {}
    for i in items:
        if i.get("vendor") in OKANDA:
            continue
        per.setdefault(i["vendor"], []).append(i)
    ut, anvanda = [], set()
    for namn, lista in sorted(per.items(), key=lambda kv: (-len(kv[1]), kv[0].lower())):
        if len(lista) < min_poster:
            continue
        s, n = slug(namn), 2
        while s in anvanda:
            s, n = f"{slug(namn)}-{n}", n + 1
        anvanda.add(s)
        poster = sorted(lista, key=lambda i: (i.get("date") or "", i["cve"]), reverse=True)
        prod = Counter(i["product"] for i in lista if i.get("product")).most_common(6)
        ut.append({"slug": s, "namn": namn, "land": landtext(namn), "poster": poster, "produkter": prod,
                   "antal": len(lista), "utnyttjade": sum(1 for i in lista if i["kev"]),
                   "ransom": sum(1 for i in lista if i["ransom"]),
                   "kritisk_hog": sum(1 for i in lista if i["niva"] <= 2)})
    return ut
