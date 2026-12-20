"""Tester för statistiksidans diagram och karta. Kör: python -m unittest discover -s tests -v"""
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import leverantorer as L
import statdata as S

IDAG = date(2026, 12, 20)          # en söndag, veckan 14-20 dec är alltså klar


def post(dag, lev="Microsoft", ransom=False):
    return {"dateAdded": dag.isoformat(), "vendorProject": lev,
            "knownRansomwareCampaignUse": "Known" if ransom else "Unknown"}


class Leverantorer(unittest.TestCase):
    def test_varje_land_har_namn_och_form_pa_kartan(self):
        former = S._former()["land"]
        for kod in set(L.LAND.values()):
            self.assertIn(kod, L.LANDNAMN, kod)
            self.assertIn(kod, former, f"{kod} saknar form i data/varldskarta.json")

    def test_nycklar_ar_smabokstaver_och_utan_dubbletter(self):
        self.assertTrue(all(n == n.lower() for n in L.LAND))
        self.assertFalse(set(L.LAND) & L.OPPEN, "en tillverkare kan inte vara både land och öppen källkod")

    def test_land_for(self):
        self.assertEqual(L.land_for("Mitel"), "CA")
        self.assertEqual(L.land_for(" MICROSOFT "), "US")
        self.assertEqual(L.land_for("Apache"), "oppen")
        self.assertIsNone(L.land_for("Okänd tillverkare AB"))


class Veckor(unittest.TestCase):
    def test_raknar_per_vecka_och_ransomware(self):
        kev = [post(IDAG), post(IDAG - timedelta(days=6), ransom=True), post(IDAG - timedelta(days=7))]
        v = S.veckoserie(kev, IDAG)
        self.assertEqual(len(v), 26)
        self.assertEqual((v[-1]["n"], v[-1]["ransom"]), (2, 1))      # 14-20 dec
        self.assertEqual(v[-2]["n"], 1)                               # 7-13 dec
        self.assertEqual(v[-1]["start"], date(2026, 12, 14))
        self.assertFalse(v[-1]["pagar"])

    def test_pagaende_vecka_markeras(self):
        v = S.veckoserie([], date(2026, 12, 17))                      # torsdag
        self.assertTrue(v[-1]["pagar"])
        self.assertFalse(v[-2]["pagar"])

    def test_glidande_medelvarde_over_fyra_veckor(self):
        kev = [post(IDAG - timedelta(weeks=k)) for k in range(4) for _ in range(k + 1)]   # 1,2,3,4 per vecka bakåt
        v = S.veckoserie(kev, IDAG)
        self.assertAlmostEqual(v[-1]["snitt"], (1 + 2 + 3 + 4) / 4)

    def test_poster_fran_framtiden_och_utanfor_fonstret_ignoreras(self):
        kev = [post(IDAG + timedelta(days=3)), post(IDAG - timedelta(weeks=40))]
        self.assertEqual(sum(w["n"] for w in S.veckoserie(kev, IDAG)), 0)

    def test_trend_riktning(self):
        def serie(nya, gamla):
            kev = [post(IDAG - timedelta(days=i * 7)) for i in range(4) for _ in range(nya)]
            kev += [post(IDAG - timedelta(days=i * 7)) for i in range(4, 8) for _ in range(gamla)]
            return S.trend(S.veckoserie(kev, IDAG))
        self.assertEqual(serie(10, 5)["riktning"], "fler")
        self.assertEqual(serie(10, 5)["pct"], 100)
        self.assertEqual(serie(5, 10)["riktning"], "färre")
        self.assertEqual(serie(10, 10)["riktning"], "lika")
        self.assertIsNone(S.trend(S.veckoserie([], IDAG)))            # inget att jämföra med

    def test_diagrammet_ryms_i_ytan(self):
        kev = [post(IDAG - timedelta(days=i % 40)) for i in range(300)]
        d = S.diagram(S.veckoserie(kev, IDAG))
        self.assertEqual(d["ymax"] % 10, 0)
        self.assertEqual(len(d["staplar"]), 26)
        self.assertEqual(len(d["linje"].split()), 26)
        self.assertIn("Vecka", d["staplar"][-1]["info"])


class Karta(unittest.TestCase):
    def test_raknar_land_oppen_kalla_och_oklart(self):
        kev = [post(IDAG, "Microsoft"), post(IDAG, "Microsoft", ransom=True), post(IDAG, "Mitel"),
               post(IDAG, "Apache"), post(IDAG, "Okänd AB"), post(IDAG - timedelta(days=400), "Cisco")]
        k = S.landkarta(kev, IDAG)
        self.assertEqual((k["totalt"], k["oppen"], k["oklart"], k["karta_n"]), (5, 1, 1, 3))
        us = next(r for r in k["lander"] if r["kod"] == "US")
        self.assertEqual(us["n"], 2)
        self.assertIn("1 med ransomware", us["info"])
        self.assertEqual(k["tabell"][0]["namn"], "USA")
        self.assertEqual(next(r for r in k["lander"] if r["kod"] == "SE")["n"], 0)
        self.assertEqual([c["kod"] for c in k["chips"]], ["US", "CA"])           # bara länder med data får chip

    def test_tom_lista_kraschar_inte(self):
        k = S.landkarta([], IDAG)
        self.assertEqual(k["totalt"], 0)
        self.assertEqual(k["start_info"], "")
        S.bygg([], IDAG)


if __name__ == "__main__":
    unittest.main()
