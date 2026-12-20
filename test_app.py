import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
from app import DEMO, audit_listings, read_listings, safe_spreadsheet_text

ROOT = Path(__file__).parent

class AuditTests(unittest.TestCase):
    def test_demo_totals_and_median(self):
        rows = read_listings(DEMO)
        clean, rejected = audit_listings(rows)
        self.assertEqual((len(rows), len(clean), len(rejected)), (8, 4, 4))
        self.assertEqual(clean["price_inr"].median(), 575000)
        self.assertEqual(rejected["reason"].tolist(), [
            "Duplicate listing", "Price missing", "Year outside demo range", "Price outside demo range"
        ])

    def test_practice_conflicts(self):
        rows = read_listings((ROOT / "practice_listings.csv").read_text(encoding="utf-8"))
        clean, rejected = audit_listings(rows)
        self.assertEqual((len(rows), len(clean), len(rejected)), (7, 2, 5))
        self.assertEqual(clean["price_inr"].median(), 625000)
        self.assertEqual(rejected["reason"].tolist().count("Conflicting details for this listing ID"), 2)

    def test_bad_schema_or_row_width(self):
        with self.assertRaisesRegex(ValueError, "Missing columns"):
            read_listings("model,year\nSwift,2020")
        with self.assertRaisesRegex(ValueError, "wrong number"):
            read_listings("listing_id,model,year,price_inr\nC1,Swift,2018,4,50,000")

    def test_header_only(self):
        clean, rejected = audit_listings(read_listings("listing_id,model,year,price_inr\n"))
        self.assertTrue(clean.empty and rejected.empty)

    def test_export_formula_guard(self):
        self.assertEqual(safe_spreadsheet_text("=1+1"), "'=1+1")
        self.assertEqual(safe_spreadsheet_text("SWIFT"), "SWIFT")

    def test_dashboard_and_filter(self):
        app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual([m.value for m in app.metric], ["8", "4", "4", "₹575,000"])
        app.multiselect[0].select("SWIFT").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[-1].value, "₹500,000")
        self.assertEqual(app.subheader[-1].value, "Clean listings (2 shown)")

if __name__ == "__main__":
    unittest.main()
