"""CVSS-hjälpfunktioner: tolkning av NVD-svar, vektor -> axlar, radardiagram och CWE-namn."""
import math
import re


def tolka_nvd(data):
    """Plockar ut betyg, vektor, delpoäng, vektorkälla och CWE ur NVD:s svar."""
    vulns = data.get("vulnerabilities", [])
    if not vulns:
        return {}
    cve = vulns[0].get("cve", {})
    metrics = cve.get("metrics", {})
    ut = {}
    for nyckel, ver in (("cvssMetricV40", "4.0"), ("cvssMetricV31", "3.1"),
                        ("cvssMetricV30", "3.0"), ("cvssMetricV2", "2.0")):
        poster = metrics.get(nyckel) or []
        if poster:
            m = next((x for x in poster if x.get("type") == "Primary"), poster[0])
            d = m.get("cvssData", {})
            ut = {"score": d.get("baseScore"), "ver": ver, "vector": d.get("vectorString", ""),
                  "expl": m.get("exploitabilityScore"), "impact": m.get("impactScore"),
                  "src": m.get("source", ""), "typ": m.get("type", "")}
            break
    cwe = []
    for w in cve.get("weaknesses", []):
        for dsc in w.get("description", []):
            val = dsc.get("value", "")
            if val and val not in cwe:
                cwe.append(val)
    ut["cwe"] = cwe
    ut["published"] = (cve.get("published") or "")[:10]
    return ut


def cvss_niva(score):
    if score is None:
        return "Väntar", "sev-unk"
    if score >= 9.0:
        return "Kritisk", "sev-crit"
    if score >= 7.0:
        return "Hög", "sev-high"
    if score >= 4.0:
        return "Medel", "sev-med"
    return "Låg", "sev-low"


# ---------------------------------------------------------------- Detaljkort (CVSS-vektor, radar, EPSS)
# Varje mått ges ett värde 0–1 där 1 = mest gynnsamt för angriparen (längst ut i radarn).
# CVSS 3.x och 2.0 använder specifikationens egna vikter (FIRST), delade med det största värdet för måttet.
def _norm(vikter):
    mx = max(v for _, v in vikter.values())
    return {k: (namn, round(v / mx, 3)) for k, (namn, v) in vikter.items()}


# CVSS 3.x – vikter ur specifikationen. PR räknas som om Scope vore Unchanged (vikten beror annars på Scope).
_V3_AV = _norm({"N": ("Network", 0.85), "A": ("Adjacent", 0.62), "L": ("Local", 0.55), "P": ("Physical", 0.20)})
_V3_AC = _norm({"L": ("Low", 0.77), "H": ("High", 0.44)})
_V3_PR = _norm({"N": ("None", 0.85), "L": ("Low", 0.62), "H": ("High", 0.27)})
_V3_UI = _norm({"N": ("None", 0.85), "R": ("Required", 0.62)})
_V3_CIA = _norm({"H": ("High", 0.56), "L": ("Low", 0.22), "N": ("None", 0.0)})
# Scope har ingen vikt i specifikationen; visas som 0 (Unchanged) eller 100 % (Changed).
_V3_S = {"U": ("Unchanged", 0.0), "C": ("Changed", 1.0)}

# CVSS 4.0 beräknas med uppslagstabeller i stället för vikter, så här är värdena ungefärliga.
_HLN = {"H": ("High", 1.0), "L": ("Low", 0.5), "N": ("None", 0.0)}
_V4_AV = {"N": ("Network", 1.0), "A": ("Adjacent", 0.75), "L": ("Local", 0.5), "P": ("Physical", 0.25)}
_V4_AC = {"L": ("Low", 1.0), "H": ("High", 0.3)}
_V4_PR = {"N": ("None", 1.0), "L": ("Low", 0.6), "H": ("High", 0.25)}

# CVSS 2.0 – vikter ur specifikationen.
_V2_AV = _norm({"N": ("Network", 1.0), "A": ("Adjacent", 0.646), "L": ("Local", 0.395)})
_V2_AC = _norm({"L": ("Low", 0.71), "M": ("Medium", 0.61), "H": ("High", 0.35)})
_V2_AU = _norm({"N": ("None", 0.704), "S": ("Single", 0.56), "M": ("Multiple", 0.45)})
_V2_CIA = _norm({"C": ("Complete", 0.66), "P": ("Partial", 0.275), "N": ("None", 0.0)})

CVSS_DEF = {
    "3": [("AV", "Attack Vector", _V3_AV), ("AC", "Attack Complexity", _V3_AC),
          ("PR", "Privileges Required", _V3_PR), ("UI", "User Interaction", _V3_UI),
          ("S", "Scope", _V3_S),
          ("C", "Confidentiality", _V3_CIA), ("I", "Integrity", _V3_CIA), ("A", "Availability", _V3_CIA)],
    "4": [("AV", "Attack Vector", _V4_AV), ("AC", "Attack Complexity", _V4_AC),
          ("AT", "Attack Requirements", {"N": ("None", 1.0), "P": ("Present", 0.4)}),
          ("PR", "Privileges Required", _V4_PR),
          ("UI", "User Interaction", {"N": ("None", 1.0), "P": ("Passive", 0.6), "A": ("Active", 0.3)}),
          ("VC", "Vuln. Confidentiality", _HLN), ("VI", "Vuln. Integrity", _HLN),
          ("VA", "Vuln. Availability", _HLN), ("SC", "Sub. Confidentiality", _HLN),
          ("SI", "Sub. Integrity", _HLN), ("SA", "Sub. Availability", _HLN)],
    "2": [("AV", "Access Vector", _V2_AV), ("AC", "Access Complexity", _V2_AC),
          ("Au", "Authentication", _V2_AU),
          ("C", "Confidentiality", _V2_CIA), ("I", "Integrity", _V2_CIA), ("A", "Availability", _V2_CIA)],
}

CWE_NAMN = {
    20: "Improper Input Validation", 22: "Path Traversal", 59: "Link Following",
    74: "Injection", 77: "Command Injection", 78: "OS Command Injection",
    79: "Cross-site Scripting", 89: "SQL Injection", 94: "Code Injection",
    119: "Improper Restriction of Operations within Memory Buffer Bounds",
    120: "Classic Buffer Overflow", 121: "Stack-based Buffer Overflow",
    122: "Heap-based Buffer Overflow", 125: "Out-of-bounds Read", 190: "Integer Overflow or Wraparound",
    200: "Exposure of Sensitive Information", 269: "Improper Privilege Management",
    284: "Improper Access Control", 287: "Improper Authentication",
    288: "Authentication Bypass Using an Alternate Path", 306: "Missing Authentication for Critical Function",
    352: "Cross-Site Request Forgery", 400: "Uncontrolled Resource Consumption", 416: "Use After Free",
    427: "Uncontrolled Search Path Element", 434: "Unrestricted Upload of File with Dangerous Type",
    476: "NULL Pointer Dereference", 502: "Deserialization of Untrusted Data",
    611: "XML External Entity Reference", 787: "Out-of-bounds Write", 798: "Use of Hard-coded Credentials",
    843: "Type Confusion", 862: "Missing Authorization", 863: "Incorrect Authorization",
    918: "Server-Side Request Forgery",
}


def axes_fran_vektor(vektor):
    if vektor.startswith("CVSS:4"):
        defn = CVSS_DEF["4"]
    elif vektor.startswith("CVSS:3"):
        defn = CVSS_DEF["3"]
    else:
        defn = CVSS_DEF["2"]
    delar = dict(p.split(":", 1) for p in vektor.split("/") if ":" in p and not p.startswith("CVSS"))
    ut = []
    for kod, namn, varden in defn:
        v = delar.get(kod)
        if v in varden:
            text, frac = varden[v]
            ut.append((namn, text, frac))
    return ut if len(ut) >= 3 else []


KORTNAMN = {"Attack Vector": "Vector", "Attack Complexity": "Complexity", "Privileges Required": "Privileges",
            "User Interaction": "User int.", "Confidentiality": "Confid.", "Availability": "Avail.",
            "Attack Requirements": "Requires", "Access Vector": "Vector", "Access Complexity": "Complexity",
            "Authentication": "Auth.", "Vuln. Confidentiality": "Vuln C", "Vuln. Integrity": "Vuln I",
            "Vuln. Availability": "Vuln A", "Sub. Confidentiality": "Sub C", "Sub. Integrity": "Sub I",
            "Sub. Availability": "Sub A"}


def radar_svg(axes):
    """Radardiagram (inline SVG) över CVSS-måtten. 100 % = mest gynnsamt för angriparen."""
    n = len(axes)
    W, H, R, OFF, F1, F2, DOT, SW = 560, 420, 112, 26, 13, 15, 5, 2.5
    cx, cy = W / 2, H / 2 + 4

    def pt(k, f):
        a = -math.pi / 2 + 2 * math.pi * k / n
        return cx + R * f * math.cos(a), cy + R * f * math.sin(a), math.cos(a), math.sin(a)

    s = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
         f'aria-label="CVSS-vektor som radardiagram" style="width:100%;max-width:{W}px;height:auto">']
    for f in (0.25, 0.5, 0.75, 1.0):
        pts = " ".join(f"{pt(k, f)[0]:.1f},{pt(k, f)[1]:.1f}" for k in range(n))
        s.append(f'<polygon class="rd-grid" points="{pts}" fill="none" stroke="#e3e8ee" stroke-width="1"/>')
    for k in range(n):
        x, y, _, _ = pt(k, 1.0)
        s.append(f'<line class="rd-grid" x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="#e3e8ee" stroke-width="1"/>')
    for f, txt in ((0.5, "50%"), (1.0, "100%")):
        s.append(f'<text x="{cx + 8}" y="{cy - R * f + 14:.1f}" font-size="11" class="rd-faint" fill="#8a97a6">{txt}</text>')
    poly = " ".join(f"{pt(k, a[2])[0]:.1f},{pt(k, a[2])[1]:.1f}" for k, a in enumerate(axes))
    s.append(f'<polygon class="rd-poly" points="{poly}" fill="rgba(31,95,138,.14)" stroke="#1f5f8a" stroke-width="{SW}" '
             f'stroke-linejoin="round"/>')
    for k, (namn, text, f) in enumerate(axes):
        x, y, _, _ = pt(k, f)
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{DOT}" class="rd-dot" fill="#1f5f8a"/>')
    for k, (namn, text, f) in enumerate(axes):
        x, y, cs, sn = pt(k, 1.0)
        lx, ly = x + cs * OFF, y + sn * OFF
        anchor = "start" if cs > 0.3 else "end" if cs < -0.3 else "middle"
        dn, dv = (-17, -2) if sn < -0.5 else (8, 23) if sn > 0.5 else (-4, 12)
        s.append(f'<text x="{lx:.1f}" y="{ly + dn:.1f}" text-anchor="{anchor}" font-size="{F1}" class="rd-muted" fill="#6b7a89">{namn}</text>')
        s.append(f'<text x="{lx:.1f}" y="{ly + dv:.1f}" text-anchor="{anchor}" font-size="{F2}" '
                 f'font-weight="700" class="rd-text" fill="#1b2733">{text}</text>')
    s.append("</svg>")
    return "".join(s)


def sev_en_farg(score):
    if score is None:
        return "Väntar på NVD", "#6b7a89"
    if score >= 9.0:
        return "Critical", "#b42318"
    if score >= 7.0:
        return "High", "#c4561b"
    if score >= 4.0:
        return "Medium", "#a8700f"
    if score > 0:
        return "Low", "#4b6b8a"
    return "None", "#6b7a89"


def vektorkalla(src, typ):
    if not src:
        return "okänd"
    if src.lower() == "nvd@nist.gov":
        return "NVD"
    return f"CNA ({src.split('@')[-1].split('.')[0]})"


def cwe_info(kod):
    m = re.match(r"CWE-(\d+)$", kod)
    return {"kod": kod,
            "namn": CWE_NAMN.get(int(m.group(1))) if m else None,
            "url": f"https://cwe.mitre.org/data/definitions/{m.group(1)}.html" if m else ""}


# Svenska ord för det som visas på korten. Radardiagrammet och rådatan behåller CVSS-specifikationens engelska namn.
SV_SEV = {"Critical": "Kritisk", "High": "Hög", "Medium": "Medel", "Low": "Låg", "None": "Ingen"}
SV_KORT = {"Vector": "Åtkomst", "Complexity": "Svårighet", "Privileges": "Behörighet", "User int.": "Användare",
           "Confid.": "Sekretess", "Integrity": "Integritet", "Avail.": "Tillgänglighet", "Requires": "Krav",
           "Auth.": "Inloggning", "Scope": "Räckvidd", "Vuln C": "Sekretess", "Vuln I": "Integritet", "Vuln A": "Tillgänglighet",
           "Sub C": "Följd: sekretess", "Sub I": "Följd: integritet", "Sub A": "Följd: tillgänglighet"}
SV_VARDE = {"Network": "Nätverk", "Adjacent": "Närnät", "Local": "Lokal", "Physical": "Fysisk", "Low": "Låg", "High": "Hög",
            "Medium": "Medel", "None": "Ingen", "Required": "Krävs", "Changed": "Ändrad", "Unchanged": "Oförändrad",
            "Complete": "Fullständig", "Partial": "Delvis", "Single": "En", "Multiple": "Flera", "Present": "Finns",
            "Passive": "Passiv", "Active": "Aktiv"}
