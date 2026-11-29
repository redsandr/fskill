"""Run log, integrity and the evidence chain."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "checks"))
import fcheck  # noqa: E402


def quiet(*argv):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fcheck.main(list(argv))


class Chain(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "data"
        self.data.mkdir()
        self.out = self.data / "fskill-output"
        self.gl = self.data / "gl.csv"
        self.gl.write_text("No,Akun,Debit,Kredit\nJ1,1102,5760000,0\nJ1,4100,0,5760000\n"
                           "J2,1102,1234567,0\nJ2,4100,0,1234567\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def log(self):
        return fcheck.read_log(self.out)

    def sheet(self, findings):
        body = {h: "tidak ada" for h in fcheck.EVIDENCE_HEADINGS["id"]}
        body["Temuan"] = findings
        path = self.out / "evidence-x.md"
        self.out.mkdir(exist_ok=True)
        path.write_text("# Lembar bukti\n\n" + "".join(f"## {h}\n\n{v}\n\n" for h, v in body.items()),
                        encoding="utf-8")
        return path

    def test_every_command_is_logged_with_input_hash_and_output(self):
        quiet("balance", str(self.gl), "--id", "No", "--debit", "Debit", "--credit", "Kredit")
        (entry,) = self.log()
        self.assertEqual(entry["cmd"], "balance")
        self.assertEqual(entry["inputs"][0]["sha256"], fcheck._sha256(self.gl))
        self.assertIn("argv", entry)
        self.assertEqual(entry["exit"], 0)

    def test_mask_is_never_logged(self):
        quiet("mask", "name", "Rina Kusuma")
        self.assertFalse((self.out / fcheck.LOG_NAME).exists())
        self.assertFalse((Path.cwd() / "fskill-output" / fcheck.LOG_NAME).exists() and any(
            "Kusuma" in json.dumps(e) for e in fcheck.read_log(Path.cwd() / "fskill-output")))

    def test_integrity_catches_a_changed_source_file(self):
        self.assertEqual(quiet("integrity", str(self.data)), 0)
        self.assertTrue((self.out / fcheck.BASELINE_NAME).exists())
        self.assertEqual(quiet("integrity", str(self.data)), 0)
        self.gl.write_text(self.gl.read_text(encoding="utf-8") + "J3,1102,1,0\n", encoding="utf-8")
        self.assertEqual(quiet("integrity", str(self.data)), 1)

    def test_integrity_ignores_its_own_output_folder(self):
        quiet("integrity", str(self.data))
        (self.out / "proposal-a.csv").write_text("x", encoding="utf-8")
        self.assertEqual(quiet("integrity", str(self.data)), 0)

    def test_calc_is_safe_and_logged(self):
        self.assertEqual(quiet("calc", "5760000 - 1234567", "--data", str(self.data)), 0)
        (entry,) = self.log()
        self.assertEqual(Decimal(entry["result"]["value"]), Decimal("4525433"))
        self.assertEqual(quiet("calc", "__import__('os')", "--data", str(self.data)), 2)

    def test_figures_parse_rp_separators_and_scale_words(self):
        found = {w: (v, t) for _, w, v, t, _ in fcheck.figures_in(
            "Selisih Rp5.760.000, atau 5,76 juta; akun 1102, baris 605, 25%, tanggal 2026-05-14, JU-0302.")}
        self.assertEqual(set(found), {"Rp5.760.000", "5,76 juta"})
        self.assertEqual(found["5,76 juta"][0], Decimal("5760000"))

    def test_untraced_figure_fails_and_check_output_traces_it(self):
        sheet = self.sheet("1. Selisih Rp4.525.433 (terukur).")
        self.assertEqual(quiet("verify-report", str(sheet)), 1)
        self.assertTrue(any("Rp4.525.433" in p for p in fcheck.check_evidence(sheet)))
        quiet("calc", "5760000 - 1234567", "--data", str(self.data))
        self.assertEqual(quiet("verify-report", str(sheet)), 0)
        self.assertEqual(fcheck.check_evidence(sheet), [])

    def test_source_cells_and_rounded_scale_words_trace(self):
        sheet = self.sheet("1. Penjualan Rp5.760.000 atau 5,76 juta, dan Rp1,23 juta (terukur).")
        rep = fcheck.trace_report(sheet)
        self.assertEqual([r["source"] for r in rep["figures"]], ["source", "source", "source"])

    def test_calc_on_invented_operands_does_not_launder_them(self):
        quiet("calc", "9999000 + 1", "--data", str(self.data))
        sheet = self.sheet("1. Total Rp9.999.001 (terukur).")
        rep = fcheck.trace_report(sheet)
        self.assertEqual(rep["untraced"][0]["figure"], "Rp9.999.001")
        self.assertTrue(rep["calc_with_untraced_operands"])

    def test_user_stated_figures_are_labelled_not_traced(self):
        sheet = self.sheet("1. Anggaran gaji Rp50.000.000 (dari pengguna).")
        self.assertEqual(fcheck.trace_report(sheet)["figures"][0]["source"], "user")

    def test_tie_prints_matching_keys(self):
        other = self.data / "rekap.csv"
        other.write_text("Akun,Total\n4100,6994567\n", encoding="utf-8")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fcheck.main(["tie", "--left", str(self.gl), "--left-key", "Akun", "--left-value", "Kredit",
                         "--left-where", "Akun=4100", "--right", str(other), "--right-key", "Akun",
                         "--right-value", "Total"])
        self.assertIn("same 4100: 6,994,567", buf.getvalue())


if __name__ == "__main__":
    unittest.main()


class Preflight(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "data"
        self.data.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def run_json(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            code = fcheck.main(["--json", "preflight", str(self.data)])
        return code, json.loads(buf.getvalue())

    def test_empty_folder_is_a_problem(self):
        code, out = self.run_json()
        self.assertEqual(code, 1)
        self.assertTrue(out["problems"])

    def test_ready_folder_records_baseline_and_flags_open_excel(self):
        (self.data / "gl.csv").write_text("No,Debit,Kredit\nJ1,1,1\n", encoding="utf-8")
        (self.data / "~$buku.xlsx").write_text("lock", encoding="utf-8")
        code, out = self.run_json()
        self.assertEqual(code, 0, out)
        self.assertTrue(any("open in Excel" in n for n in out["notes"]))
        self.assertTrue((self.data / "fskill-output" / fcheck.BASELINE_NAME).exists())
        self.assertEqual(quiet("integrity", str(self.data)), 0)

    def test_data_inside_a_git_repository_is_noted(self):
        (Path(self.tmp.name) / ".git").mkdir()
        (self.data / "gl.csv").write_text("No,Debit,Kredit\nJ1,1,1\n", encoding="utf-8")
        _, out = self.run_json()
        self.assertTrue(any("git repository" in n for n in out["notes"]))


class PermissionsTemplate(unittest.TestCase):
    def test_template_blocks_excel_edits_and_web(self):
        cfg = json.loads((ROOT / "templates" / "claude-settings.json").read_text(encoding="utf-8"))["permissions"]
        for rule in ("Edit(**/*.xlsx)", "Write(**/*.xlsx)", "WebFetch", "WebSearch", "Bash(git push:*)"):
            self.assertIn(rule, cfg["deny"])
        self.assertIn("Write(**/fskill-output/**)", cfg["allow"])
        self.assertFalse(set(cfg["allow"]) & set(cfg["deny"]))


class TraceFiles(unittest.TestCase):
    def test_csv_cells_written_by_the_agent_trace_one_by_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "data" / "fskill-output"
            out.mkdir(parents=True)
            (out / "saldo.csv").write_text("Akun,Terendah,Akhir\n1102,145500000,1340249000\n", encoding="utf-8")
            body = {h: "tidak ada" for h in fcheck.EVIDENCE_HEADINGS["id"]}
            body["Temuan"] = "1. Terendah Rp145.500.000, akhir Rp1.340.249.000 (terukur)."
            sheet = out / "evidence-x.md"
            sheet.write_text("# Lembar bukti\n\n" + "".join(f"## {h}\n\n{v}\n\n" for h, v in body.items()),
                             encoding="utf-8")
            self.assertEqual(fcheck.trace_report(sheet)["untraced"], [])
