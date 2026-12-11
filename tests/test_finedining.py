import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from parsers.factory import InvoiceParserFactory
from parsers.finedining import FineDiningInvoiceParser


SAMPLE = """
Invoice: VFA2623013
Date 18/11/26 VAT Registration No. PL2530148639
Payment Terms 30 DAYS DATE INVOICE
604124 F2D: Saucer 14cm universal blue 6,95 102 PCS 3,73 7 3,47 353,83
Nova
604099 6911100090 CN 23,97 23,97 456,28 102
610747 BONBISTRO: Table fork Amberes - 25,95 9 SET 13,94 7 12,96 116,68
set/6
5.178,77 5.178,77 G3 - 23 0,00 5.178,77
5.178,77 5.178,77 0,00 5.178,77
""".strip().splitlines()


class FineDiningParserTests(unittest.TestCase):
    def test_item_number_becomes_an_f2_code_and_wrapped_text_stays_on_it(self):
        parser = FineDiningInvoiceParser()
        rows, total = parser.parse(SAMPLE)
        self.assertEqual(parser.invoice_number, "VFA2623013")
        self.assertEqual(parser.invoice_date, "2026-11-18")
        self.assertEqual(parser.payment_days, 30)
        self.assertEqual([row[1] for row in rows], ["F2-604124", "F2-610747"])
        self.assertEqual(rows[0][2], 102)
        self.assertEqual(rows[0][3], "F2D: Saucer 14cm universal blue Nova")
        self.assertAlmostEqual(rows[0][4], 3.47)
        self.assertAlmostEqual(rows[0][5], 7)
        self.assertAlmostEqual(rows[0][6], 353.83)
        self.assertEqual(rows[1][3], "BONBISTRO: Table fork Amberes - set/6")
        self.assertEqual(rows[1][2], 9)
        self.assertAlmostEqual(total, 5178.77)

    def test_factory_detects_fine_dining(self):
        parser = InvoiceParserFactory().get_parser_for_text(
            "Fine Dining & Living https://finediningandliving.eu"
        )
        self.assertEqual(parser.vendor_name, "Fine Dining & Living")
