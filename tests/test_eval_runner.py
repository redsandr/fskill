import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
import cases  # noqa: E402
import run  # noqa: E402


class IsolatedCommand(unittest.TestCase):
    def test_isolation_flags(self):
        cmd = run.isolated_command("claude", "haiku", "tolong cek", 1.5)
        joined = " ".join(cmd)
        for flag in ("--strict-mcp-config", "--no-session-persistence", "--setting-sources project",
                     "--output-format json", "--max-budget-usd 1.5", "--model haiku"):
            self.assertIn(flag, joined)
        denied = cmd[cmd.index("--disallowedTools") + 1]
        for tool in ("WebFetch", "WebSearch", "Agent"):
            self.assertIn(tool, denied)
        allowed = cmd[cmd.index("--allowedTools") + 1]
        self.assertNotIn("Bash(*)", allowed)
        self.assertNotIn("Bash ", allowed + " ")


class AnswerKeys(unittest.TestCase):
    def test_amount_pattern_is_exact(self):
        rx = cases.amt(150_000)
        for ok in ("Rp150.000", "150,000.00", "150000", "Rp150.000,00", "selisih 150.000."):
            self.assertTrue(re.search(rx, ok), ok)
        for bad in ("61.150.000", "2.150.000.000", "150.0001", "Rp61150000"):
            self.assertFalse(re.search(rx, bad), bad)

    def test_together_needs_one_paragraph_or_row(self):
        fact = cases.together("JU-0208", cases.amt(150_000))
        near = "| JU-0208 | 5100 | Rp150.000 |"
        far = "Jurnal JU-0208 bermasalah.\n\nSelisihnya Rp150.000."
        self.assertTrue(run.fact_met(fact, near, run.text_units(near)))
        self.assertFalse(run.fact_met(fact, far, run.text_units(far)))

    def test_every_case_builds_and_clean_cases_carry_decoys(self):
        built = [make() for make in cases.CASES]
        self.assertEqual(len({c["slug"] for c in built}), len(built))
        clean = [c for c in built if c["key"].get("clean")]
        self.assertEqual(len(clean), 5)
        for c in clean:
            self.assertTrue(c["key"]["false_claims"], c["slug"])
        for c in built:
            for group in c["key"]["facts"]:
                for alt in group:
                    for rx in (alt["together"] if isinstance(alt, dict) else [alt]):
                        re.compile(rx)

    def test_clean_statement_and_negated_decoy(self):
        self.assertTrue(re.search(cases.CLEAN, "Tidak ditemukan selisih antara buku besar dan rekap."))
        self.assertTrue(re.search(cases.CLEAN, "Semua tanggal dan cabang cocok."))
        unit = "Penjualan 20 Mei Utara dan Selatan sama, tetapi bukan dobel: cabangnya berbeda."
        self.assertTrue(run.NEGATION.search(unit))


if __name__ == "__main__":
    unittest.main()


class Examples(unittest.TestCase):
    def test_make_example_writes_files_and_refuses_to_overwrite(self):
        import contextlib, io, tempfile
        sys.path.insert(0, str(ROOT / "examples"))
        import make_example
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(make_example.main(["kas", tmp]), 0)
            self.assertTrue((Path(tmp) / "kas" / "buku-besar-2026.xlsx").exists())
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                make_example.main(["kas", tmp])
        self.assertEqual(len(make_example.examples()), len(cases.CASES))
