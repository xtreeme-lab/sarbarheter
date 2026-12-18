"""Produktkatalog för "Mitt företag".

Besökaren kryssar i vilka system företaget använder. Varje system matchas mot CISA:s fält
vendorProject + product + vulnerabilityName med ett reguljärt uttryck (skiftlägesokänsligt).

Lägg till eller justera system här. Varje rad är: (id, visningsnamn, regex).
  - id          kort, små bokstäver, används i länkar och i besökarens webbläsare. Ändra helst inte i efterhand.
  - visningsnamn det som besökaren ser.
  - regex       matchas mot "leverantör produkt namn" i små bokstäver. Använd \\b runt korta ord.
"""
import re

GRUPPER = [
    ("Windows och Microsoft", [
        ("windows", "Windows (klient och server)", r"\bwindows\b"),
        ("exchange", "Exchange Server", r"(?<!key )\bexchange\b"),
        ("m365", "Microsoft 365, Office och Outlook", r"\b(?:(?<!wps )office|outlook|word|excel|powerpoint|onenote|365)\b"),
        ("sharepoint", "SharePoint", r"\bsharepoint\b"),
        ("msedge", "Edge", r"\bmicrosoft\b.*\bedge\b|\bedge\b.*\bchromium\b"),
    ]),
    ("Brandväggar och nätverk", [
        ("fortinet", "Fortinet (FortiGate, FortiOS m.fl.)", r"\bfortinet\b|\bforti[a-z]+\b"),
        ("cisco", "Cisco", r"\bcisco\b"),
        ("paloalto", "Palo Alto Networks", r"palo alto|pan-os|globalprotect"),
        ("sonicwall", "SonicWall", r"\bsonicwall\b"),
        ("sophos", "Sophos", r"\bsophos\b"),
        ("checkpoint", "Check Point", r"check point|checkpoint"),
        ("juniper", "Juniper", r"\bjuniper\b|\bjunos\b"),
        ("f5", "F5 BIG-IP", r"\bf5\b|big-ip"),
        ("ubiquiti", "Ubiquiti / UniFi", r"ubiquiti|\bunifi\b"),
        ("mikrotik", "MikroTik", r"mikrotik|routeros"),
        ("zyxel", "Zyxel", r"\bzyxel\b"),
        ("tplink", "TP-Link", r"tp-link|tplink"),
        ("dlink", "D-Link", r"d-link|dlink"),
        ("netgear", "Netgear", r"\bnetgear\b"),
    ]),
    ("Fjärråtkomst och VPN", [
        ("citrix", "Citrix / NetScaler", r"\bcitrix\b|netscaler"),
        ("ivanti", "Ivanti / Pulse Secure", r"\bivanti\b|pulse secure|connect secure"),
        ("anyconnect", "VPN-klienter (AnyConnect, OpenVPN m.fl.)", r"anyconnect|openvpn|wireguard"),
        ("screenconnect", "ConnectWise ScreenConnect / fjärrstöd", r"connectwise|screenconnect|\banydesk\b|teamviewer|\bkaseya\b"),
    ]),
    ("Servrar, backup och lagring", [
        ("vmware", "VMware (ESXi, vCenter)", r"\bvmware\b|\besxi\b|vcenter"),
        ("veeam", "Veeam", r"\bveeam\b"),
        ("synology", "Synology", r"\bsynology\b"),
        ("qnap", "QNAP", r"\bqnap\b"),
        ("linux", "Linux (kärna och distributioner)", r"\blinux\b"),
        ("apache", "Apache (webbserver m.fl.)", r"\bapache\b"),
        ("openssl", "OpenSSL", r"\bopenssl\b"),
        ("oracle", "Oracle (databas, Java)", r"\boracle\b|\bjava\b"),
    ]),
    ("Webb och publicering", [
        ("wordpress", "WordPress och tillägg", r"wordpress|woocommerce"),
        ("cms", "Joomla, Drupal och andra CMS", r"\bjoomla\b|\bdrupal\b|\btypo3\b"),
        ("atlassian", "Atlassian (Confluence, Jira)", r"atlassian|confluence|\bjira\b"),
        ("php", "PHP", r"\bphp\b"),
        ("nodejs", "Node.js", r"node\.?js|(?<!network )\bnode\b(?! manager)"),
    ]),
    ("Klienter och telefoner", [
        ("apple", "Apple (iPhone, iPad, Mac)", r"\bapple\b|\bmacos\b|\bipados\b|\biphone\b|\bsafari\b|\bwebkit\b"),
        ("android", "Android", r"\bandroid\b"),
        ("chrome", "Google Chrome", r"\bchrome\b|\bchromium\b"),
        ("firefox", "Mozilla Firefox / Thunderbird", r"\bmozilla\b|\bfirefox\b|\bthunderbird\b"),
        ("adobe", "Adobe (Acrobat, Reader)", r"\badobe\b|\bacrobat\b"),
        ("arkiv", "WinRAR och 7-Zip", r"winrar|7-zip"),
    ]),
]

KATALOG = [(i, n) for _, rader in GRUPPER for (i, n, _) in rader]
_REGEX = {i: re.compile(rx, re.I) for _, rader in GRUPPER for (i, _, rx) in rader}


def matcha(vendor, product, namn):
    """Returnerar en lista med id:n för de system som sårbarheten gäller."""
    text = f"{vendor} {product} {namn}".lower()
    return [i for i, rx in _REGEX.items() if rx.search(text)]
