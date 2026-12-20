"""Var tillverkarna i CISA:s lista har sitt huvudkontor, till kartan på statistiksidan.

Landet är tillverkarens huvudkontor enligt vad som är allmänt känt. Är det oklart, flera länder eller
nyligen ändrat står tillverkaren inte med här (den räknas då som "oklart" och visas inte på kartan),
hellre en lucka än ett felaktigt land. Öppen källkod och stiftelser har inget land och ligger i OPPEN.
Nycklarna är CISA:s fält vendorProject med små bokstäver. Lägg till fler vid behov: kontrollera landet först.
"""

LAND = {}
_RAD = {
    "US": ["microsoft", "cisco", "apple", "adobe", "google", "oracle", "ivanti", "fortinet", "citrix", "vmware",
           "vmware tanzu", "sonicwall", "palo alto networks", "android", "synacor", "qualcomm", "f5", "solarwinds",
           "ibm", "red hat", "progress", "broadcom", "juniper", "netgear", "n-able", "gitlab", "plex",
           "barracuda networks", "liferay", "meta platforms", "berriai", "arista", "beyondtrust", "connectwise",
           "ubiquiti", "craft cms", "watchguard", "fortra", "nagios", "accellion", "smartertools", "qlik", "veritas",
           "kaseya", "dotnetnuke (dnn)", "saltstack", "hewlett packard enterprise (hpe)", "hewlett packard (hp)",
           "metabase", "litespeed", "quest", "versa", "mongodb", "array networks", "grafana labs", "grafana",
           "commvault", "aviatrix", "cleo", "servicenow", "intel", "tibco", "sonatype", "dell", "mozilla",
           "vbulletin", "ping identity", "claris", "vercel", "perforce", "optimizely"],
    "GB": ["sophos", "arm", "collabora"],
    "DE": ["sap", "siemens", "zammad gmbh", "owncloud", "paessler"],
    "CH": ["acronis"],
    "FR": ["dassault systèmes", "vates", "strapi"],
    "DK": ["danfoss"],
    "CZ": ["jetbrains"],
    "LV": ["mikrotik", "zabbix", "onlyoffice"],
    "IL": ["check point", "sysaid"],
    "IN": ["zoho"],
    "CN": ["hikvision", "dahua", "reolink", "tenda"],
    "JP": ["trend micro"],
    "KR": ["samsung"],
    "TW": ["zyxel", "d-link", "qnap", "asus", "gigabyte", "realtek", "draytek", "nuuo", "synology"],
    "AU": ["papercut"],
    "CA": ["sangoma", "mitel"],
    "RU": ["trueconf"],
}
for _kod, _lista in _RAD.items():
    for _n in _lista:
        LAND[_n] = _kod

OPPEN = {"apache", "linux", "drupal", "wordpress", "jenkins", "gnu", "exim", "php", "php group", "laravel", "rails",
         "openbsd", "roundcube", "sudo", "imagemagick", "vite", "osgeo", "pear", "thinkphp", "adodb", "typo3",
         "langflow", "gitea", "unrealircd", "proftpd", "argo project", "ray-project", "gpustack"}

LANDNAMN = {
    "US": "USA", "CA": "Kanada", "GB": "Storbritannien", "DE": "Tyskland", "FR": "Frankrike", "CH": "Schweiz",
    "NL": "Nederländerna", "SE": "Sverige", "DK": "Danmark", "FI": "Finland", "CZ": "Tjeckien", "LV": "Lettland",
    "IL": "Israel", "IN": "Indien", "CN": "Kina", "JP": "Japan", "KR": "Sydkorea", "TW": "Taiwan",
    "AU": "Australien", "RU": "Ryssland",
}

def land_for(vendor):
    """ISO-landskod, 'oppen' för öppen källkod, annars None (oklart)."""
    n = (vendor or "").strip().lower()
    if n in LAND:
        return LAND[n]
    if n in OPPEN:
        return "oppen"
    return None
