"""Re-parse the Karlowsky invoices already seen in production.

Add the next PDF under tests/fixtures/karlowsky and a row in EXPECTED
when a new layout shows up. A parser change has to keep every row green.
"""

import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipeline import parse_invoices

FIXTURES = ROOT / "tests" / "fixtures" / "karlowsky"

EXPECTED = [
    {
        "file": "RE_10_00249125.PDF",
        "number": "249125",
        "date": "2026-10-16",
        "total": 814.96,
        "freight": 0.0,
        "goods": 814.96,
        "rows": 25,
        "codes": {
            "KAR-RCJF15/1/36": 1,
            "KAR-RCJF15/1/54": 1,
            "KAR-RCJM20/1/60": 1,
            "KAR-RCHF4/1/40": 1,
        },
    },
    {
        "file": "RE_10_00251655.PDF",
        "number": "251655",
        "date": "2026-11-16",
        "total": 260.62,
        "freight": 12.65,
        "goods": 247.97,
        "rows": 4,
        "codes": {
            "KAR-HM12/3/46/s": 3,
            "KAR-JM24/16/54": 2,
            "KAR-JM25/3/56": 2,
            "KAR-JM25/10/56": 1,
        },
    },
    {
        "file": "RE_10_00252728.PDF",
        "number": "252728",
        "date": "2026-11-30",
        "total": 509.87,
        "freight": 0.0,
        "goods": 509.87,
        "rows": 9,
        "codes": {
            "KAR-LS34/1": 11,
            "KAR-HM12/3/54/s": 3,
            "KAR-BBSS1/1": 2,
            "KAR-BJM1/1/M": 1,
            "KAR-BJM1/3/M": 1,
            "KAR-JF3/1/44": 1,
            "KAR-JF3/3/44": 1,
            "KAR-BVS3/5": 15,
            "KAR-BBSS3/5": 15,
        },
    },
]


class KarlowskyInvoiceFixtureTests(unittest.TestCase):
    def test_saved_invoices_still_parse(self):
        for spec in EXPECTED:
            with self.subTest(invoice=spec["number"]):
                path = FIXTURES / spec["file"]
                self.assertTrue(path.is_file(), f"brak faktury testowej {path.name}")
                doc = parse_invoices(path)[0]
                qty_by_code = {
                    str(row.Product_code): int(row.Qty_shipped) for _, row in doc.rows.iterrows()
                }
                self.assertEqual(doc.vendor, "Karlowsky")
                self.assertEqual(doc.invoice_number, spec["number"])
                self.assertEqual(doc.invoice_date, spec["date"])
                self.assertAlmostEqual(doc.pdf_total_amount, spec["total"])
                self.assertAlmostEqual(doc.transport_cost, spec["freight"])
                self.assertEqual(len(doc.rows), spec["rows"])
                self.assertAlmostEqual(float(doc.rows["Value"].sum()), spec["goods"], places=2)
                for code, qty in spec["codes"].items():
                    self.assertEqual(qty_by_code.get(code), qty, code)
