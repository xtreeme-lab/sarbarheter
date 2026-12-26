import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
TEMAN = ["morkt", "ljust", "retro", "svartvit", "texttv"]


class Teman(unittest.TestCase):
    def test_alla_teman_finns_i_css_och_meny(self):
        css = (HERE / "static" / "style.css").read_text(encoding="utf-8")
        html = (HERE / "templates" / "base.html").read_text(encoding="utf-8")
        js = (HERE / "static" / "tema.js").read_text(encoding="utf-8")
        for t in TEMAN:
            self.assertIn(f'value="{t}"', html, t)
            self.assertIn(f'"{t}"', js, t)
            if t != "morkt":
                self.assertIn(f'html[data-tema="{t}"]', css, t)
        # tema.js och startskriptet ska kunna läsa samma lista
        self.assertIn("(morkt|ljust|retro|svartvit|texttv)", html)

    def test_varje_tema_satter_samma_variabler_som_mork(self):
        css = (HERE / "static" / "style.css").read_text(encoding="utf-8")
        rot = re.search(r":root\{(.*?)\}", css, re.S).group(1)
        namn = {n for n in re.findall(r"(--[a-z0-9-]+):", rot) if not n.startswith(("--kort-", "--kc-"))} - {"--font", "--logo-kropp", "--logo-karna"}
        for t in TEMAN[1:]:
            blk = re.search(r'html\[data-tema="%s"\]\{(.*?)\}' % t, css, re.S).group(1)
            saknas = namn - set(re.findall(r"(--[a-z0-9-]+):", blk))
            self.assertEqual(saknas, set(), f"{t} saknar {sorted(saknas)}")

    def test_textstilar_finns_i_meny_css_och_skript(self):
        css = (HERE / "static" / "style.css").read_text(encoding="utf-8")
        html = (HERE / "templates" / "base.html").read_text(encoding="utf-8")
        js = (HERE / "static" / "tema.js").read_text(encoding="utf-8")
        for y in ["standard", "serif", "skrivmaskin", "militar", "tydlig"]:
            self.assertIn(f'name="typ" value="{y}"', html, y)
            self.assertIn(f'"{y}"', js, y)
            if y != "standard":
                self.assertIn(f'html[data-typ="{y}"]', css, y)
        # Menyn är Utseende med undermenyerna Färg och Text
        self.assertRegex(html, r"<summary>Utseende</summary>[\s\S]*Färg[\s\S]*Text")
        self.assertIn("(serif|skrivmaskin|militar|tydlig)", html)




class HamburgarMeny(unittest.TestCase):
    def test_hamburgaren_finns_i_mallen_och_hanteras_i_js(self):
        import pathlib
        rot = pathlib.Path(__file__).resolve().parent.parent
        base = (rot / "templates" / "base.html").read_text(encoding="utf-8")
        js = (rot / "static" / "tema.js").read_text(encoding="utf-8")
        self.assertIn('id="ham"', base)
        self.assertIn('aria-controls="huvudmeny"', base)
        self.assertIn('id="huvudmeny"', base)
        self.assertIn('getElementById("ham")', js)


if __name__ == "__main__":
    unittest.main()
