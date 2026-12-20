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



class Cwe(unittest.TestCase):
    def test_raknar_och_hoppar_over_saknade_och_gamla(self):
        kev = [dict(post(IDAG - timedelta(days=3)), cwes=["CWE-79", "CWE-20"]),
               dict(post(IDAG - timedelta(days=9)), cwes=["CWE-79"]),
               dict(post(IDAG - timedelta(days=9)), cwes=["NVD-CWE-noinfo"]),
               dict(post(IDAG - timedelta(days=9)), cwes=[]),
               dict(post(IDAG - timedelta(days=500)), cwes=["CWE-79"]),
               dict(post(IDAG - timedelta(days=1)), cwes=["CWE-79", "CWE-79"])]
        r = S.cwe_topp(kev, IDAG)
        self.assertEqual(r["med"], 3)                                   # tre med giltig typ i perioden
        self.assertEqual(r["rader"][0]["id"], "CWE-79")
        self.assertEqual(r["rader"][0]["n"], 3)                         # dubblett på samma post räknas en gång
        self.assertEqual(r["rader"][0]["pct"], 100)
        self.assertEqual(r["rader"][1]["id"], "CWE-20")
        self.assertTrue(r["rader"][0]["url"].startswith("https://cwe.mitre.org/"))

    def test_okand_typ_och_tomt(self):
        r = S.cwe_topp([dict(post(IDAG), cwes=["CWE-99999"])], IDAG)
        self.assertEqual(r["rader"][0]["namn"], "Övrig typ")
        self.assertIsNone(S.cwe_topp([], IDAG))



class Detaljlistor(unittest.TestCase):
    def test_landpaneler_storst_forst_och_veckor_har_poster(self):
        kev = [dict(post(IDAG - timedelta(days=i), "Microsoft"), cveID=f"CVE-2026-{i}", product="X") for i in range(3)]
        kev.append(dict(post(IDAG - timedelta(days=1), "SAP"), cveID="CVE-2026-9", product="Y"))
        k = S.landkarta(kev, IDAG, lokala={"CVE-2026-0"})
        self.assertEqual(list(k["paneler"])[0], "US")
        us = k["paneler"]["US"]
        self.assertEqual(us["n"], 3)
        self.assertFalse(us["poster"][0]["extern"] if us["poster"][0]["cve"] == "CVE-2026-0" else False)
        self.assertTrue(any(p["extern"] for p in us["poster"]))
        v = S.veckoserie(kev, IDAG, lokala={"CVE-2026-0"})
        self.assertEqual(sum(len(w["poster"]) for w in v), sum(w["n"] for w in v))
        self.assertEqual(v[-1]["key"], v[-1]["start"].isoformat())



class Slutsatser(unittest.TestCase):
    def _kev(self, per_vecka):
        """per_vecka: lista (antal_av_X, antal_av_andra) för varje vecka, senaste sist."""
        kev, mandag = [], IDAG - timedelta(days=IDAG.weekday())
        n = len(per_vecka)
        for k, (x, y) in enumerate(per_vecka):
            dag = mandag - timedelta(weeks=n - 1 - k) + timedelta(days=1)
            for j in range(x):
                kev.append({"cveID": f"CVE-2026-1{k}{j:03d}", "vendorProject": "Mitel", "product": "A", "dateAdded": dag.isoformat()})
            for j in range(y):
                kev.append({"cveID": f"CVE-2026-2{k}{j:03d}", "vendorProject": f"Lev{j % 5}", "product": "B", "dateAdded": dag.isoformat()})
        return kev

    def test_leverans_fran_en_tillverkare_pekas_ut_och_raknas_bort(self):
        kev = self._kev([(0, 5)] * 8 + [(0, 5), (0, 5), (0, 5), (20, 2)])
        v = S.veckoserie(kev, IDAG)
        rader = S.slutsatser(kev, v, IDAG)
        batch = [r for r in rader if "gäller 20 av 22" in r]
        self.assertEqual(len(batch), 1)
        self.assertIn("Mitel", batch[0])
        self.assertIn("Räknar man bort dem", batch[0])

    def test_jamn_takt_ger_ingen_leveransrad(self):
        kev = self._kev([(0, 6)] * 12)
        rader = S.slutsatser(kev, S.veckoserie(kev, IDAG), IDAG)
        self.assertFalse(any("En enskild tillverkare" in r for r in rader))
        self.assertTrue(any("ungefär detsamma" in r for r in rader))

    def test_tom_lista_kraschar_inte(self):
        self.assertEqual(S.slutsatser([], S.veckoserie([], IDAG), IDAG), [])


if __name__ == "__main__":
    unittest.main()
