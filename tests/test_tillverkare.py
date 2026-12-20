import unittest

import tillverkare
import kunskap


def it(cve, vendor, kev=True, ransom=False, niva=1):
    return {"cve": cve, "vendor": vendor, "product": "P", "kev": kev, "ransom": ransom, "niva": niva, "date": "2026-12-01"}


class Tillverkare(unittest.TestCase):
    def test_slug(self):
        self.assertEqual(tillverkare.slug("Microsoft"), "microsoft")
        self.assertEqual(tillverkare.slug("Palo Alto Networks"), "palo-alto-networks")
        self.assertEqual(tillverkare.slug("Åäö & Co."), "aao-co")

    def test_tillverkare_tre_eller_fler(self):
        items = [it(f"CVE-2026-{n}", "Microsoft", ransom=(n == 0)) for n in range(4)] + \
                [it("CVE-2026-90", "Liten")] + [it(f"CVE-2026-8{n}", "Okänd leverantör") for n in range(5)]
        t = tillverkare.bygg(items)
        self.assertEqual([x["namn"] for x in t], ["Microsoft"])
        self.assertEqual(t[0]["antal"], 4)
        self.assertEqual(t[0]["ransom"], 1)
        self.assertEqual(t[0]["land"], "USA")

    def test_krock_i_slug_ger_unika_adresser(self):
        items = [it(f"CVE-2026-{n}", "A-B") for n in range(3)] + [it(f"CVE-2026-1{n}", "A B") for n in range(3)]
        slugs = [x["slug"] for x in tillverkare.bygg(items)]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_kunskapsguider_har_giltiga_lankar(self):
        for ny in ("zero-day", "rce", "xss", "sql-injektion"):
            self.assertIn(ny, kunskap.PER_SLUG)
        for s in kunskap.SIDOR:
            for r in s["rel"]:
                self.assertIn(r, kunskap.PER_SLUG)


if __name__ == "__main__":
    unittest.main()
