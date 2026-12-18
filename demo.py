"""Påhittad exempeldata så att sidan kan byggas och förhandsgranskas helt utan internet.

Körs med:  python generate.py --demo
Alla CVE-nummer här (CVE-2026-9xxxx) är påhittade och får aldrig publiceras.
"""
from datetime import timedelta

_V31_9_8 = "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"
_V31_8_1 = "CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:H/E:U/RL:O/RC:C"
_V31_7_8 = "CVSS:3.1/AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H"
_V31_6_1 = "CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N"
_V40 = "CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N"
_V2 = "AV:N/AC:L/Au:N/C:C/I:C/A:C"

# (id, leverantör, produkt, namn, dagar sedan i KEV, dagar sedan publicerad, ransomware,
#  vektor, poäng, version, epss, epss för 7 d sedan, cwe)
_RADER = [
    (90001, "Fortinet", "FortiOS och FortiProxy", "Fortinet FortiOS SSL-VPN, kodkörning på distans", 0, 12, "Known", _V31_9_8, 9.8, "3.1", 0.9120, 0.8710, "CWE-787"),
    (90002, "Microsoft", "Windows Server 2016", "Microsoft Windows heap-baserat buffertöverskrivning", 0, 9, "Known", _V31_8_1, 8.1, "3.1", 0.0072, 0.0010, "CWE-122"),
    (90003, "Zyxel", "Multiple Firewalls", "Zyxel brandväggar, felaktig autentisering", 0, 1700, "Unknown", _V31_9_8, 9.8, "3.1", 0.9490, 0.9700, "CWE-287"),
    (90004, "Liferay", "Portal and DXP", "Liferay Portal reflekterad cross-site scripting", 1, 210, "Unknown", _V31_6_1, 6.1, "3.1", 0.0390, 0.0390, "CWE-79"),
    (90005, "Citrix", "NetScaler ADC och Gateway", "Citrix NetScaler minnesläcka", 2, 40, "Known", _V40, 9.3, "4.0", 0.6100, 0.2000, "CWE-119"),
    (90006, "Microsoft", "Exchange Server", "Microsoft Exchange Server rättighetshöjning", 3, 25, "Unknown", _V31_7_8, 7.8, "3.1", 0.1800, 0.1700, "CWE-269"),
    (90007, "Synology", "DiskStation Manager", "Synology DSM kommandoinjektion", 4, 55, "Unknown", _V31_9_8, 9.8, "3.1", 0.0450, 0.0400, "CWE-78"),
    (90008, "Apple", "iOS och iPadOS", "Apple WebKit, minneskorruption", 5, 6, "Unknown", _V31_8_1, 8.8, "3.1", 0.0120, None, "CWE-416"),
    (90009, "WordPress", "Exempeltillägg", "WordPress-tillägg, godtycklig filuppladdning", 6, 90, "Unknown", _V31_9_8, 9.8, "3.1", 0.2200, 0.2100, "CWE-434"),
    (90010, "Cisco", "IOS XE", "Cisco IOS XE webbgränssnitt, rättighetshöjning", 8, 70, "Unknown", _V31_9_8, 9.8, "3.1", 0.9700, 0.9700, "CWE-420"),
    (90011, "Okänd leverantör", "Äldre produkt", "Gammal sårbarhet i äldre produkt", 12, 5400, "Unknown", _V2, 10.0, "2.0", 0.4100, 0.4000, "CWE-119"),
    (90012, "Adobe", "Acrobat Reader", "Adobe Acrobat, använd efter frigöring", 15, 20, "Unknown", _V31_7_8, 7.8, "3.1", 0.0300, 0.0300, "CWE-416"),
    (90013, "VMware", "ESXi", "VMware ESXi, kodkörning efter autentisering", 20, 30, "Known", _V31_8_1, 8.4, "3.1", 0.0900, 0.0900, "CWE-787"),
    (90014, "Ny leverantör", "Helt ny produkt", "Mycket ny sårbarhet som NVD inte hunnit betygsätta", 0, 0, "Unknown", None, None, "", 0.0030, None, None),
    (90015, "Ivanti", "Connect Secure", "Ivanti Connect Secure, kommandoinjektion", 40, 60, "Known", _V31_9_8, 9.1, "3.1", 0.7300, 0.7000, "CWE-77"),
]


def data(idag):
    """Returnerar (kev, nvd_cache, epss, epss_bas) i samma form som riktiga hämtningar ger."""
    kev, nvd, epss, bas = [], {}, {}, {}
    for (n, lev, prod, namn, d_kev, d_pub, ransom, vek, poang, ver, e_nu, e_bas, cwe) in _RADER:
        cve = f"CVE-2026-{n}"
        kev.append({
            "cveID": cve, "vendorProject": lev, "product": prod, "vulnerabilityName": namn,
            "shortDescription": f"{lev} {prod} innehåller en sårbarhet. (Påhittad exempeldata.)",
            "dateAdded": (idag - timedelta(days=d_kev)).isoformat(),
            "dueDate": (idag - timedelta(days=d_kev) + timedelta(days=21)).isoformat(),
            "requiredAction": "Apply mitigations per vendor instructions or discontinue use of the product if mitigations are unavailable.",
            "knownRansomwareCampaignUse": ransom,
            "notes": "https://example.com/advisory ; https://nvd.nist.gov/vuln/detail/" + cve,
        })
        post = {"ts": 0, "published": (idag - timedelta(days=d_pub)).isoformat(), "cwe": [cwe] if cwe else []}
        if vek:
            post.update({"score": poang, "ver": ver, "vector": vek, "expl": 2.2, "impact": 5.9,
                         "src": "nvd@nist.gov", "typ": "Primary"})
        nvd[cve] = post
        epss[cve] = {"epss": e_nu, "perc": min(0.999, e_nu * 3 + 0.4), "datum": idag.isoformat()}
        if e_bas is not None:
            bas[cve] = e_bas
    return kev, nvd, epss, bas


def nya(idag):
    """Påhittade nya kritiska sårbarheter som inte är bekräftat utnyttjade. Returnerar (poster, nvd, epss)."""
    rader = [
        (91001, "Php", "Php", "PHP session handler, kodkörning på distans", 1, 0.0100),
        (91002, "Exempelbolaget", "Webbshop", "Exempelbolaget Webbshop, SQL-injektion utan inloggning", 3, 0.5400),
    ]
    poster, nvd, epss = [], {}, {}
    for n, lev, prod, namn, d_pub, e in rader:
        cve = f"CVE-2026-{n}"
        pub = (idag - timedelta(days=d_pub)).isoformat()
        poster.append({"cveID": cve, "vendorProject": lev, "product": prod, "vulnerabilityName": namn,
                       "shortDescription": f"{namn}. (Påhittad exempeldata.)", "dateAdded": pub, "dueDate": "",
                       "requiredAction": "", "knownRansomwareCampaignUse": "", "notes": "", "_kev": False})
        nvd[cve] = {"ts": 0, "published": pub, "cwe": ["CWE-502"], "score": 9.2, "ver": "4.0", "vector": _V40,
                    "expl": None, "impact": None, "src": "nvd@nist.gov", "typ": "Primary"}
        epss[cve] = {"epss": e, "perc": min(0.999, e * 2 + 0.5), "datum": idag.isoformat()}
    return poster, nvd, epss


def arkiv(idag):
    """Påhittad förteckning över alla nya kritiska (bara för --demo)."""
    ut = []
    lev = [("Exempelbolaget", "Webbshop"), ("Acme", "Kamera X1"), ("Fiktiv AB", "Router R5"), ("Php", "Php"), ("", "")]
    for n in range(1, 61):
        l, p = lev[n % len(lev)]
        ut.append({"c": f"CVE-2026-92{n:03d}", "l": l, "p": p, "n": f"Påhittad kritisk sårbarhet nummer {n} i {l or 'okänd'} {p}",
                   "s": 9.0 + (n % 10) / 10, "d": (idag - timedelta(days=n // 5)).isoformat(), "t": ["php"] if l == "Php" else []})
    return ut
