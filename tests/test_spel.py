"""Spelsidan ska finnas, vara noindex, länkas från sidfoten och inte ligga i sitemapen."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent


class Spel(unittest.TestCase):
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

    def test_sidan_finns_och_ar_noindex(self):
        html = (self.site / "spel" / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="spel"', html)
        self.assertIn('content="noindex, nofollow"', html)

    def test_lankas_fran_sidfoten_med_rubrik(self):
        html = (self.site / "index.html").read_text(encoding="utf-8")
        self.assertIn("Rast för SOC:en", html)
        self.assertIn('href="spel/"', html)

    def test_inte_i_sitemap(self):
        sm = self.site / "sitemap.xml"
        if sm.exists():
            self.assertNotIn("/spel/", sm.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
