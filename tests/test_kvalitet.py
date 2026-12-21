"""Enkla tester utan extra beroenden. Kör: python -m unittest discover -s tests -v"""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import catalog
import generate as g


class Riskmodell(unittest.TestCase):
    def test_kev_nivagranser(self):
        # 1 poäng för utnyttjande + ransomware 2 + EPSS>=50 % 2 (>=10 % 1) + CVSS>=9 2 (>=7 1)
        self.assertEqual(g.riskniva(True, 0.9, 9.8)["niva"], 1)          # 7 poäng: Kritisk
        self.assertEqual(g.riskniva(False, 0.58, 9.8)["niva"], 1)        # 5 poäng: Kritisk
        self.assertEqual(g.riskniva(False, 0.58, 8.0)["niva"], 2)        # 4 poäng: Hög
        self.assertEqual(g.riskniva(False, 0.03, 9.8)["niva"], 2)        # 3 poäng: Hög
        self.assertEqual(g.riskniva(False, 0.03, 7.5)["niva"], 3)        # 2 poäng: Medel
        self.assertEqual(g.riskniva(False, 0.002, 5.3)["niva"], 4)       # 1 poäng: Lägre
        self.assertEqual(g.riskniva(False, None, None)["niva"], 4)       # inga uppgifter

    def test_ej_bekraftad_blir_aldrig_kritisk(self):
        for score in (None, 5.0, 8.0, 9.0, 9.8, 10.0):
            for epss in (None, 0.0, 0.2, 0.9):
                self.assertGreaterEqual(g.riskniva(False, epss, score, kev=False)["niva"], 2, (score, epss))

    def test_ej_bekraftad_nivaer(self):
        self.assertEqual(g.riskniva(False, 0.01, 9.5, kev=False)["niva"], 2)   # Hög (CVSS >= 9)
        self.assertEqual(g.riskniva(False, None, 10.0, kev=False)["niva"], 2)  # Hög
        self.assertEqual(g.riskniva(False, 0.6, 5.0, kev=False)["niva"], 2)    # Hög (EPSS >= 50 %)
        self.assertEqual(g.riskniva(False, 0.01, 8.0, kev=False)["niva"], 3)   # Medel
        self.assertEqual(g.riskniva(False, 0.01, 5.0, kev=False)["niva"], 4)   # Lägre

    def test_forklaring_finns_nar_nivan_inte_ar_kritisk(self):
        self.assertEqual(g.riskniva(True, 0.9, 9.8)["niva_hint"], "")
        self.assertIn("5", g.riskniva(False, 0.002, 5.3)["niva_hint"])
        self.assertIn("inte Kritisk", g.riskniva(False, 0.01, 9.5, kev=False)["niva_hint"])


class Formatering(unittest.TestCase):
    def test_percentil_aldrig_100_for_uppruntat(self):
        self.assertEqual(g._perc_txt(0.9996), "99,9")
        self.assertEqual(g._perc_txt(1.0), "100")
        self.assertEqual(g._perc_txt(0.5), "50")

    def test_produktnamn(self):
        self.assertEqual(g.rensa_produkt("Grafana", "Grafana"), "")
        self.assertEqual(g.rensa_produkt("WordPress", "WordPress Core"), "Core")
        self.assertEqual(g.rensa_produkt("zitadel", "–"), "")
        self.assertEqual(g.rensa_produkt("Tenda", "HG9"), "HG9")

    def test_certse_floden(self):
        xml = ('<rss><channel>'
               '<item><title>BM26-005 Sårbarhet i Cisco</title><link>https://cert.se/a</link><pubDate>Wed, 17 Dec 2026 10:50:00 +0100</pubDate></item>'
               '<item><title>BM26-004 Fel adress</title><link>https://example.com/a</link><pubDate>Wed, 17 Dec 2026 10:50:00 +0100</pubDate></item>'
               '<item><title>Veckobrev v.51</title><link>https://cert.se/b</link><pubDate>Wed, 17 Dec 2026 10:50:00 +0100</pubDate></item>'
               '<item><title>BM25-001 Gammalt</title><link>https://cert.se/c</link><pubDate>Mon, 06 Jan 2025 09:20:00 +0100</pubDate></item>'
               '</channel></rss>').encode()
        lista = g.tolka_certse(xml, date(2026, 12, 18))
        self.assertEqual([x["bm"] for x in lista], ["BM26-005"])


class Beskrivning(unittest.TestCase):
    def test_ensamt_citationstecken_och_upprepat_namn(self):
        self.assertEqual(g.rensa_beskrivning('"Vercel Next.js contains a flaw.'), "Vercel Next.js contains a flaw.")
        self.assertEqual(g.rensa_beskrivning('Han sa "hej" och gick.'), 'Han sa "hej" och gick.')
        self.assertEqual(g.rensa_beskrivning('"Citat" i början.'), '"Citat" i början.')
        self.assertEqual(g.rensa_beskrivning("UnrealIRCd UnrealIRCd contains a flaw."), "UnrealIRCd contains a flaw.")
        self.assertEqual(g.rensa_beskrivning("Apache HTTP Server contains a flaw."), "Apache HTTP Server contains a flaw.")

    def test_lankrubrik_visar_inte_domanen_tva_ganger(self):
        v = {"vendorProject": "Apple"}
        lank = [("Källa", "https://apple.com/en-us/a1"), ("Källa 2", "https://apple.com/en-us/b2")]
        namn = [n for n, _ in g.hjalplankar(v, [], lank)]
        self.assertFalse(any("(apple.com)" in n and n.startswith("apple.com") for n in namn), namn)
        self.assertEqual(len(set(namn)), len(namn), namn)


class Klippning(unittest.TestCase):
    def test_klipper_aldrig_mitt_i_ord(self):
        s = ("A flaw lets attackers run code. " * 3) + "It can reach the customer's internal network and more."
        r = g.klipp(s, 100)
        self.assertTrue(r.endswith("."), r)
        r2 = g.klipp("word " * 40, 22)
        self.assertTrue(r2.endswith("…") and not r2.endswith("wo…"), r2)
        self.assertEqual(g.klipp("kort", 50), "kort")


class Kunskapsbank(unittest.TestCase):
    def test_lankar_pekar_pa_sidor_som_finns(self):
        import re
        import kunskap
        for s in kunskap.SIDOR:
            for k in s["rel"]:
                self.assertIn(k, kunskap.PER_SLUG, (s["slug"], k))
            text = " ".join(p for _, st in s["sektioner"] for p in st)
            for m in re.findall(r'href=\"\.\./([a-z-]+)/\"', text):
                self.assertIn(m, kunskap.PER_SLUG, (s["slug"], m))


class Kunskapsstruktur(unittest.TestCase):
    def test_varje_guide_ligger_i_exakt_en_grupp(self):
        import kunskap
        alla = [s for g in kunskap.GRUPPER for s in g["guider"]]
        self.assertEqual(sorted(alla), sorted(kunskap.PER_SLUG), "guide saknas i en grupp eller finns i flera")

    def test_borja_har_pekar_pa_riktiga_guider(self):
        import kunskap
        for b in kunskap.BORJA_HAR:
            self.assertTrue(b["guider"])
            for slug in b["guider"]:
                self.assertIn(slug, kunskap.PER_SLUG)

    def test_kontrollerad_kallor_och_djupare_har_ratt_form(self):
        import re
        import kunskap
        for s in kunskap.SIDOR:
            self.assertRegex(s["kontrollerad"], r"^\d{4}-\d{2}-\d{2}$", s["slug"])
            self.assertTrue(s["kontrollerad_text"], s["slug"])
            for text, adress in s["kallor"]:
                self.assertTrue(text and adress.startswith("https://"), (s["slug"], adress))
            for rubrik, stycken in s["djupare"]:
                self.assertTrue(rubrik and stycken, s["slug"])

    def test_nya_guider_har_kallor(self):
        import kunskap
        for slug in ("ants", "tvafaktor", "natfiske"):
            self.assertTrue(kunskap.PER_SLUG[slug]["kallor"], slug)

    def test_datum_pa_svenska(self):
        import kunskap
        self.assertEqual(kunskap.datum_sv("2026-12-21"), "21 december 2026")


class Katalogmatchning(unittest.TestCase):
    """Felmatchningar som hittades när katalogen granskades mot hela CISA-listan."""

    def test_key_exchange_ar_inte_exchange_server(self):
        self.assertNotIn("exchange", catalog.matcha("Microsoft", "Internet Key Exchange (IKE) Service Extensions", ""))
        self.assertIn("exchange", catalog.matcha("Microsoft", "Exchange Server", ""))

    def test_wps_office_ar_inte_microsoft_office(self):
        self.assertNotIn("m365", catalog.matcha("Kingsoft", "WPS Office", ""))
        self.assertIn("m365", catalog.matcha("Microsoft", "Office", ""))

    def test_network_node_manager_ar_inte_nodejs(self):
        self.assertNotIn("nodejs", catalog.matcha("Hewlett Packard (HP)", "OpenView Network Node Manager", ""))
        self.assertIn("nodejs", catalog.matcha("OpenJS", "Node.js", ""))
        self.assertIn("nodejs", catalog.matcha("Npm package", "System Information Library for Node.JS", ""))


if __name__ == "__main__":
    unittest.main()
