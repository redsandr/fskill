"""--out sends every output to one folder, and nothing is written into the data folder."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "fskill" / "checks"))
import fcheck  # noqa: E402


class OutFlag(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.data = self.tmp / "data"
        self.data.mkdir()
        (self.data / "ledger.csv").write_text("Tanggal,Akun,Debit,Kredit\n2026-01-01,1101,100,0\n", encoding="utf-8")
        self.out = self.tmp / "workspace-output"

    def tearDown(self):
        fcheck.OUT_ROOT = None

    def test_preflight_writes_to_the_out_folder_and_not_into_data(self):
        with contextlib.redirect_stdout(io.StringIO()):
            fcheck.main(["--out", str(self.out), "preflight", str(self.data)])
        self.assertTrue(self.out.is_dir())
        self.assertTrue(any(self.out.iterdir()), "preflight should write its baseline into --out")
        self.assertFalse((self.data / "fskill-output").exists(), "nothing may be created inside the data folder")

    def test_without_out_the_default_folder_is_still_used(self):
        with contextlib.redirect_stdout(io.StringIO()):
            fcheck.main(["preflight", str(self.data)])
        self.assertTrue((self.data / "fskill-output").is_dir())

    def test_integrity_does_not_count_custom_nested_output_as_source(self):
        out = self.data / "analysis-output"
        out.mkdir()
        report = out / "previous.csv"
        report.write_text("100\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(fcheck.main(["--out", str(out), "integrity", str(self.data)]), 0)
        report.write_text("200\n", encoding="utf-8")
        response = io.StringIO()
        with contextlib.redirect_stdout(response):
            self.assertEqual(fcheck.main(["--json", "--out", str(out), "integrity", str(self.data)]), 0)
        result = json.loads(response.getvalue())
        self.assertEqual(result["files"], 1)
        self.assertEqual(result["problems"], [])

    def test_custom_output_does_not_use_neighboring_data_as_source(self):
        neighbor = self.tmp / "neighbor"
        neighbor.mkdir()
        (neighbor / "other.csv").write_text("Nominal\n987654\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(fcheck.main(["--out", str(self.out), "preflight", str(self.data)]), 0)
        sheet = self.out / "evidence-case.md"
        sheet.write_text("Ledger Rp100 and unrelated Rp987654\n", encoding="utf-8")
        report = fcheck.trace_report(sheet)
        self.assertEqual([item["figure"] for item in report["untraced"]], ["Rp987654"])


if __name__ == "__main__":
    unittest.main()
