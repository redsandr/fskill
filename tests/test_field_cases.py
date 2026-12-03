"""The fictional field cases must build on a clean Python install."""
import csv
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
import field_cases  # noqa: E402


class FictionalCases(unittest.TestCase):
    def test_four_cases_build_with_answers_outside_agent_folders(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "cases"
            answers = field_cases.prepare(out, seed=17, workers=8)
            self.assertEqual(len([p for p in out.iterdir() if p.is_dir()]), 4)
            self.assertTrue((out / "answers.json").is_file())
            self.assertFalse(any((p / "answers.json").exists() for p in out.iterdir() if p.is_dir()))
            with (out / "posting-retry" / "queue.csv").open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([row["Submission ID"] for row in rows].count("SYN-Q1"), 2)
            self.assertEqual(answers["worker-register"]["missing_ids"], 2)
            self.assertTrue((out / "documents-and-ledger" / "invoice.pdf").read_bytes().startswith(b"%PDF-"))
            with ZipFile(out / "documents-and-ledger" / "procedure.docx") as doc:
                self.assertIn("word/document.xml", doc.namelist())
            with self.assertRaises(FileExistsError):
                field_cases.prepare(out)

    def test_answer_keys_match_all_generated_tables(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "cases"
            answers = field_cases.prepare(out, seed=31, workers=12)
            def rows(name, file):
                with (out / name / file).open(newline="", encoding="utf-8") as stream:
                    return list(csv.DictReader(stream))
            hr = {row["Employee ID"]: row for row in rows("worker-register", "employees.csv")}
            register = rows("worker-register", "register.csv")
            missing = [row for row in register if not row["Employee ID"]]
            matched = [row for row in register if row["Employee ID"] in hr]
            self.assertEqual(len(missing), answers["worker-register"]["missing_ids"])
            self.assertEqual(len(matched), answers["worker-register"]["matched_ids"])
            self.assertTrue(all(row["Branch"] == hr[row["Employee ID"]]["Branch"] and
                                row["Classification"] == hr[row["Employee ID"]]["Classification"]
                                for row in matched))
            reference = {row["Category"]: int(row["Amount"]) for row in rows("shared-reference-error", "reference.csv")}
            replacement = {row["Category"]: int(row["Amount"]) for row in rows("shared-reference-error", "replacement.csv")}
            transactions = {row["Category"]: int(row["Amount"]) for row in rows("shared-reference-error", "transactions.csv")}
            self.assertEqual(reference, replacement)
            self.assertEqual(reference["Rent"] - transactions["Rent"], answers["shared-reference-error"]["rent_overstatement"])
            queue = rows("posting-retry", "queue.csv")
            self.assertEqual([i + 2 for i, row in enumerate(queue) if row["Submission ID"] == "SYN-Q1"],
                             answers["posting-retry"]["rows"])
            ledger = rows("documents-and-ledger", "ledger.csv")
            self.assertEqual(int(ledger[0]["Amount"]) - answers["documents-and-ledger"]["invoice"],
                             answers["documents-and-ledger"]["difference"])

    @unittest.skipUnless(importlib.util.find_spec("fitz"), "optional independent PDF reader unavailable")
    def test_pdf_text_and_blank_page_are_distinct(self):
        import fitz
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "cases"
            field_cases.prepare(out)
            folder = out / "documents-and-ledger"
            with fitz.open(folder / "invoice.pdf") as doc:
                self.assertEqual(len(doc), 2)
                self.assertIn("SYN-INV-A", doc[0].get_text())
            with fitz.open(folder / "no-text.pdf") as doc:
                self.assertEqual(len(doc), 1)
                self.assertEqual(doc[0].get_text().strip(), "")
