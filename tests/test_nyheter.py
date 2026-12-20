"""Händelser i Sverige: filter, tolkning av flöden, felhantering och sidan."""
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROT))
import nyheter  # noqa: E402

NU = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
RSS = """<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>Dustin drabbat av dataintrång – nätbutiken stängd</title><link>https://www.computersweden.se/a/1</link><pubDate>Sun, 20 Dec 2026 08:00:00 +0100</pubDate><description>Brödtext som inte sparas</description></item>
<item><title>Nu ska Chrome uppdateras varannan vecka</title><link>https://www.computersweden.se/a/2</link><pubDate>Sun, 20 Dec 2026 07:00:00 +0100</pubDate></item>
<item><title>Kommun slagen av ransomware</title><link>https://evil.example/a/3</link><pubDate>Sun, 20 Dec 2026 07:00:00 +0100</pubDate></item>
<item><title>Gammal hackerattack</title><link>https://www.computersweden.se/a/4</link><pubDate>Mon, 01 Jun 2026 07:00:00 +0100</pubDate></item>
<item><title>Ransomware mot regionen</title><link>http://www.computersweden.se/a/5</link><pubDate>Sun, 20 Dec 2026 07:00:00 +0100</pubDate></item>
<item><title>Ingen datum men dataintrång</title><link>https://www.computersweden.se/a/6</link></item>
</channel></rss>"""


class Filter(unittest.TestCase):
    def test_traffar(self):
        for t, k in [("Företag drabbat av dataintrång", "Dataintrång"), ("Sjukhus utsatt för ransomware", "Ransomware"),
                     ("Bank nere efter DDoS-attack", "DDoS"), ("Kunduppgifter har läckt ut: dataläcka hos bolag", "Dataläcka"),
                     ("Stor it-störning drabbar kommunen", "It-incident")]:
            self.assertEqual(nyheter.kategori(t), k, t)

    def test_traffar_inte(self):
        for t in ["Nu ska Chrome uppdateras varannan vecka", "Tågen står still efter driftstörning",
                  "Ny grafikkortsrecension", "Regeringen presenterar budget"]:
            self.assertIsNone(nyheter.kategori(t), t)


class Tolkning(unittest.TestCase):
    def test_bara_giltiga_poster(self):
        r = nyheter.tolka(RSS.encode(), "Computer Sweden", "computersweden.se", NU)
        self.assertEqual([x["titel"] for x in r], ["Dustin drabbat av dataintrång – nätbutiken stängd"])
        self.assertNotIn("Brödtext", str(r))

    def test_samla_tal_fel_och_dubbletter(self):
        def hamta(url):
            if "computersweden.se/feed/" in url and "www" in url:
                raise OSError("nere")
            if "computersweden.se/rss/" in url:
                return RSS.encode()
            raise OSError("nere")
        lista, ok = nyheter.samla(hamta, NU, ZoneInfo("Europe/Stockholm"))
        self.assertEqual(ok, 1)
        self.assertEqual(len(lista), 1)
        self.assertEqual(lista[0]["datum"], "2026-12-20")

    def test_allt_nere_ger_tom_lista(self):
        def hamta(url):
            raise OSError("nere")
        self.assertEqual(nyheter.samla(hamta, NU, ZoneInfo("Europe/Stockholm")), ([], 0))


class Sidan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        r = subprocess.run([sys.executable, "generate.py", "--demo", "--ut", cls.tmp.name + "/site", "--cache", cls.tmp.name + "/cache"],
                           cwd=ROT, capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr
        cls.site = Path(cls.tmp.name) / "site"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_sidan_och_lank(self):
        html = (self.site / "nyheter" / "index.html").read_text(encoding="utf-8")
        self.assertIn('>Sverige</h2>', html)
        self.assertIn('>Världen</h2>', html)
        self.assertIn("Example: Hospital hit by ransomware", html)
        self.assertIn("Nytt på Sårbarheter.se", html)
        self.assertIn("Computer Sweden", html)
        self.assertIn("inte bekräftade av oss", html)
        self.assertIn('href="nyheter/"', (self.site / "index.html").read_text(encoding="utf-8"))
        gammal = (self.site / "handelser" / "index.html").read_text(encoding="utf-8")
        self.assertIn('url=../nyheter/', gammal)

    def test_visa_alla_efter_fem(self):
        html = (self.site / "nyheter" / "index.html").read_text(encoding="utf-8")
        # Sverige och Världen har högst fem rubriker i demon. "Nytt på Sårbarheter.se" kan ha fler (egna inlägg) och får då Visa alla.
        extern = html.split("Nytt på Sårbarheter.se</h2>")[0]
        self.assertNotIn("Visa alla", extern)



class EngelskaKallor(unittest.TestCase):
    RSS = """<?xml version="1.0"?><rss><channel>
    <item><title>Swedish municipality hit by ransomware attack</title><link>https://www.bleepingcomputer.com/news/a/</link><pubDate>{d}</pubDate></item>
    <item><title>Ransomware gang hits US hospital</title><link>https://www.bleepingcomputer.com/news/b/</link><pubDate>{d}</pubDate></item>
    <item><title>New iPhone released</title><link>https://www.bleepingcomputer.com/news/c/</link><pubDate>{d}</pubDate><description>Sweden gets it first</description></item>
    <item><title>Hackers breach Stockholm company</title><link>https://evil.example/x</link><pubDate>{d}</pubDate></item>
    </channel></rss>"""

    def test_engelsk_kalla_delas_i_sverige_och_varlden(self):
        nu = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
        d = "Sun, 20 Dec 2026 08:00:00 GMT"
        r = nyheter.tolka(self.RSS.format(d=d).encode(), "BleepingComputer (engelska)", "bleepingcomputer.com", nu, "en")
        per = {x["titel"]: x["region"] for x in r}
        self.assertEqual(per, {"Swedish municipality hit by ransomware attack": "sverige",
                               "Ransomware gang hits US hospital": "varlden"})   # fel domän och ingen kategori filtreras bort
        self.assertEqual(r[0]["kat"], "Ransomware")

    def test_kallor_har_giltig_form(self):
        for k in nyheter.KALLOR:
            self.assertGreaterEqual(len(k), 3)
            self.assertTrue(k[2])
            self.assertIn(k[3] if len(k) > 3 else "sv", ("sv", "en"))
        self.assertGreaterEqual(len(nyheter.KALLOR), 10)


class EgnaNyheter(unittest.TestCase):
    def test_ogiltiga_poster_hoppas_over_och_nyast_forst(self):
        import json, tempfile
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "n.json"
            f.write_text(json.dumps({"poster": [
                {"datum": "2026-01-01", "rubrik": "Gammal", "text": "a"},
                {"datum": "2026-12-01", "rubrik": "Ny", "text": "b", "lank": "x/"},
                {"datum": "fel", "rubrik": "Trasig", "text": "c"},
                {"datum": "2026-06-01", "rubrik": "", "text": "d"}]}), encoding="utf-8")
            r = nyheter.egna(f)
        self.assertEqual([x["rubrik"] for x in r], ["Ny", "Gammal"])
        self.assertEqual(nyheter.egna(Path("/finns/inte.json")), [])


if __name__ == "__main__":
    unittest.main()
