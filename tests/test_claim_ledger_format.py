from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ClaimLedgerFormatTests(unittest.TestCase):
    def test_claim_ledger_has_no_escaped_row_breaks(self):
        text = (ROOT / "paper" / "claims.md").read_text(encoding="utf-8")
        self.assertNotIn(r"\n|", text)

    def test_claim_ledger_rows_have_six_columns(self):
        text = (ROOT / "paper" / "claims.md").read_text(encoding="utf-8")
        rows = [line for line in text.splitlines() if line.startswith("|")]
        self.assertGreater(len(rows), 5)
        for number, row in enumerate(rows, start=1):
            with self.subTest(row=number):
                self.assertEqual(row.count("|"), 6, row)


if __name__ == "__main__":
    unittest.main()
