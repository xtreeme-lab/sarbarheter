"""Typ av fel på korten, USA-frist och snabbval."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROT))
import generate  # noqa: E402


class TypAvFel(unittest.TestCase):
    def test_hittar_forsta_kanda_typ(self):
        r = generate.typ_av_fel(["NVD-CWE-Other", "CWE-78"], None)
        self.assertEqual(r["id"], "CWE-78")
        self.assertIn("kommando", r["text"].lower())

    def test_kev_som_reserv_och_ingen_typ(self):
        self.assertEqual(generate.typ_av_fel(None, ["CWE-502"])["id"], "CWE-502")
        self.assertIsNone(generate.typ_av_fel(["CWE-99999"], []))
        self.assertIsNone(generate.typ_av_fel(None, None))


class Sidan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        r = subprocess.run([sys.executable, "generate.py", "--demo", "--ut", cls.tmp.name + "/site", "--cache", cls.tmp.name + "/cache"],
                           cwd=ROT, capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr
        cls.html = (Path(cls.tmp.name) / "site" / "index.html").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_frist_och_typ_och_snabbval(self):
        self.assertIn("USA-frist passerad", self.html)
        self.assertNotIn("PASSERAD", self.html)
        self.assertIn("Typ av fel:", self.html)
        self.assertIn("Svenskt småföretag", self.html)

    def test_kort_svar_overst_i_vardagsspraak(self):
        self.assertIn("Kort svar: vad ska vi göra?", self.html)
        self.assertIn("Låt allt uppdatera sig automatiskt", self.html)
        self.assertLess(self.html.index("Kort svar"), self.html.index("Läget idag"))

    def test_tillverkarrad_pa_startsidan(self):
        self.assertIn("Drabbade tillverkare, senaste 30 dagarna", self.html)
        self.assertIn('class="chip tv-chip"', self.html)


if __name__ == "__main__":
    unittest.main()
