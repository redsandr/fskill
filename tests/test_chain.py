"""Run log, integrity and the evidence chain."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "fskill"
sys.path.insert(0, str(SKILL / "checks"))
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

    def integrity_json(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = fcheck.main(["--json", "integrity", str(self.data)])
        return code, json.loads(out.getvalue())

    def test_integrity_notes_checks_without_an_evidence_sheet(self):
        quiet("balance", str(self.gl), "--id", "No", "--debit", "Debit", "--credit", "Kredit")
        code, result = self.integrity_json()
        self.assertEqual(code, 0)
        self.assertEqual(result["problems"], [])
        self.assertTrue(any("no evidence sheet" in n for n in result["notes"]))
        self.sheet("tidak ada")
        code, result = self.integrity_json()
        self.assertFalse(any("no evidence sheet" in n for n in result["notes"]))

    def test_integrity_before_any_check_says_nothing_about_the_sheet(self):
        code, result = self.integrity_json()
        self.assertFalse(any("no evidence sheet" in n for n in result["notes"]))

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

    def test_an_unused_trial_calc_does_not_block_the_sheet(self):
        quiet("calc", "9999000 + 1", "--data", str(self.data))
        sheet = self.sheet("1. Penjualan Rp5.760.000 (terukur).")
        self.assertEqual(fcheck.check_evidence(sheet), [])
        self.assertEqual(fcheck.trace_report(sheet)["calc_unused"], 1)

    def test_a_used_trial_calc_still_blocks_as_amount_percent_or_decimal(self):
        quiet("calc", "9999000 + 1", "--data", str(self.data))
        quiet("calc", "31170000 / 50000000", "--data", str(self.data))
        for written, blocked in (("Rp9.999.001", True), ("10,0 juta", True), ("62,34%", True), ("62,3 persen", True),
                                 ("0,6234", True), ("61%", False), ("62 baris", False)):
            sheet = self.sheet(f"1. Nilai {written} (terukur).")
            self.assertEqual(any(p.startswith("calc ") for p in fcheck.check_evidence(sheet)), blocked, written)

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
        self.assertIn("1 key(s) agree", buf.getvalue())
        self.assertNotIn("same 4100", buf.getvalue(), "matching keys stay out of the conversation")
        self.assertIn("same 4100: 6,994,567", fcheck.read_log(self.out)[-1]["output"], "but are kept in the run log")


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
        for rule in ("Edit(**/*.xlsx)", "Write(**/*.xlsx)", "WebFetch", "WebSearch", "Bash(git push:*)",
                     "Bash(*fcheck.py apply*)"):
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


class PreviewAndApply(unittest.TestCase):
    def setUp(self):
        import openpyxl
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "data"
        self.out = self.data / "fskill-output"
        self.out.mkdir(parents=True)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "GL"
        for row in (["No", "Tanggal", "Akun", "Nama Akun", "Debit", "Kredit", "Keterangan"],
                    ["J1", "2026-04-01", "1104", "Kas Kecil", 2000000, 0, "Dana awal"],
                    ["J1", "2026-04-01", "1102", "Bank", 0, 2000000, "Dana awal"],
                    ["J2", "2026-04-02", "6400", "Beban Kecil", 120000, 0, "Beli gula"],
                    ["J2", "2026-04-02", "1104", "Kas Kecil", 0, 120000, "Beli gula"]):
            ws.append(row)
        self.gl = self.data / "gl.xlsx"
        wb.save(self.gl)
        self.prop = self.out / "proposal-kk.csv"
        self.prop.write_text("Jurnal,Tanggal,Akun,Debit,Kredit,Keterangan\n"
                             "K1,2026-04-03,6400,250000,0,Beli galon\nK1,2026-04-03,1104,0,250000,Beli galon\n",
                             encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def simulate(self, ledger=None):
        args = ["simulate", str(ledger or self.gl), "--proposal", str(self.prop), "--account", "Akun",
                "--debit", "Debit", "--credit", "Kredit"]
        if not ledger:
            args += ["--sheet", "GL", "--date", "Tanggal"]
        return quiet(*args)

    def code(self):
        return json.loads(Path(str(self.prop) + ".preview.json").read_text(encoding="utf-8"))["approval_code"]

    def preview(self):
        return Path(json.loads(Path(str(self.prop) + ".preview.json").read_text(encoding="utf-8"))["preview"])

    def apply(self, *args, ledger=None):
        with patch.object(fcheck, "_confirm_operator"):
            return quiet("apply", "--ledger", str(ledger or self.gl), *args)

    def test_find_prints_only_matching_rows(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(fcheck.main(["find", str(self.gl), "--text", "gula", "--cols", "No,Akun"]), 0)
        self.assertIn("2 matching row(s)", buf.getvalue())
        self.assertNotIn("Dana awal", buf.getvalue())
        self.assertEqual(quiet("find", str(self.gl), "--amount", "120.000"), 0)
        self.assertEqual(quiet("find", str(self.gl), "--rows", "2-3"), 0)
        self.assertEqual(quiet("find", str(self.gl), "--text", "tidak ada"), 1)
        self.assertEqual(quiet("find", str(self.gl)), 2)

    def test_preview_is_a_highlighted_copy_and_the_original_is_untouched(self):
        import openpyxl
        self.assertEqual(quiet("preview", "--proposal", str(self.prop)), 2, "needs a proven proposal")
        self.assertEqual(self.simulate(), 0)
        before = fcheck._sha256(self.gl)
        self.assertEqual(quiet("preview", "--proposal", str(self.prop)), 0)
        self.assertEqual(fcheck._sha256(self.gl), before)
        wb = openpyxl.load_workbook(self.preview())
        ws = wb["GL"]
        self.assertEqual(ws.max_row, 7)
        self.assertEqual(ws.cell(row=6, column=1).value, "K1")
        self.assertEqual(ws.cell(row=6, column=4).value, "Beban Kecil")
        self.assertEqual(ws.cell(row=6, column=1).fill.fgColor.rgb[-6:], fcheck.HIGHLIGHT)
        self.assertIn(self.code(), str(wb["fskill changes"]["A2"].value))
        wb.close()

    def test_two_proposals_for_one_ledger_keep_distinct_previews(self):
        self.assertEqual(self.simulate(), 0)
        self.assertEqual(quiet("preview", "--proposal", str(self.prop)), 0)
        first_record = json.loads(Path(str(self.prop) + ".preview.json").read_text(encoding="utf-8"))
        first_path = Path(first_record["preview"])
        first_bytes = first_path.read_bytes()

        alternate = self.out / "proposal-transfer.csv"
        alternate.write_text(
            "Jurnal,Tanggal,Akun,Debit,Kredit,Keterangan\n"
            "K2,2026-04-03,1102,250000,0,Transfer kas\n"
            "K2,2026-04-03,1104,0,250000,Transfer kas\n", encoding="utf-8")
        self.assertEqual(quiet("simulate", str(self.gl), "--sheet", "GL",
                               "--proposal", str(alternate), "--account", "Akun",
                               "--debit", "Debit", "--credit", "Kredit",
                               "--date", "Tanggal"), 0)
        self.assertEqual(quiet("preview", "--proposal", str(alternate)), 0)
        second_record = json.loads(Path(str(alternate) + ".preview.json").read_text(encoding="utf-8"))
        second_path = Path(second_record["preview"])
        self.assertNotEqual(first_path, second_path, "different proposals must not share a preview path")
        self.assertEqual(first_path.read_bytes(), first_bytes, "the first option must remain reviewable")
        self.assertNotEqual(first_path.read_bytes(), second_path.read_bytes())

    def test_apply_refuses_preview_of_another_proposal_even_if_record_hash_matches(self):
        self.assertEqual(self.simulate(), 0)
        self.assertEqual(quiet("preview", "--proposal", str(self.prop)), 0)
        first_record_path = Path(str(self.prop) + ".preview.json")
        first_record = json.loads(first_record_path.read_text(encoding="utf-8"))
        first_path = Path(first_record["preview"])
        original_hash = fcheck._sha256(self.gl)

        alternate = self.out / "proposal-transfer.csv"
        alternate.write_text(
            "Jurnal,Tanggal,Akun,Debit,Kredit,Keterangan\n"
            "K2,2026-04-03,1102,250000,0,Transfer kas\n"
            "K2,2026-04-03,1104,0,250000,Transfer kas\n", encoding="utf-8")
        self.assertEqual(quiet("simulate", str(self.gl), "--sheet", "GL",
                               "--proposal", str(alternate), "--account", "Akun",
                               "--debit", "Debit", "--credit", "Kredit",
                               "--date", "Tanggal"), 0)
        self.assertEqual(quiet("preview", "--proposal", str(alternate)), 0)
        alternate_record = json.loads(Path(str(alternate) + ".preview.json").read_text(encoding="utf-8"))
        first_path.write_bytes(Path(alternate_record["preview"]).read_bytes())
        first_record["preview_sha256"] = fcheck._sha256(first_path)
        first_record_path.write_text(json.dumps(first_record), encoding="utf-8")

        self.assertEqual(self.apply("--proposal", str(self.prop),
                               "--approve", first_record["approval_code"]), 2)
        self.assertEqual(fcheck._sha256(self.gl), original_hash)
        self.assertFalse((self.out / "backup").exists())

        # A matching displayed code still cannot authorise different account rows.
        import openpyxl
        wb = openpyxl.load_workbook(first_path)
        wb["fskill changes"]["A2"] = f"Approval code: {first_record['approval_code']}"
        wb.save(first_path)
        wb.close()
        first_record["preview_sha256"] = fcheck._sha256(first_path)
        first_record_path.write_text(json.dumps(first_record), encoding="utf-8")
        self.assertEqual(self.apply("--proposal", str(self.prop),
                               "--approve", first_record["approval_code"]), 2)
        self.assertEqual(fcheck._sha256(self.gl), original_hash)
        self.assertFalse((self.out / "backup").exists())

    def test_apply_backs_up_then_replaces_the_original(self):
        self.assertEqual(self.simulate(), 0)
        before = fcheck._sha256(self.gl)
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", "UNSHOWN"), 2, "no preview yet")
        self.assertEqual(quiet("preview", "--proposal", str(self.prop)), 0)
        with self.assertRaises(SystemExit) as missing:
            self.apply("--proposal", str(self.prop))
        self.assertEqual(missing.exception.code, 2)
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", "WRONG"), 2)
        self.assertEqual(fcheck._sha256(self.gl), before)
        self.assertFalse((self.out / "backup").exists())
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", self.code().lower()), 0)
        self.assertNotEqual(fcheck._sha256(self.gl), before)
        (backup,) = (self.out / "backup").iterdir()
        self.assertEqual(fcheck._sha256(backup), before)
        t = fcheck.Table(str(self.gl), "GL", None, ())
        self.assertEqual(len(t.rows), 6)
        self.assertFalse((self.preview()).exists())
        self.assertEqual(quiet("balance", str(self.gl), "--sheet", "GL", "--id", "No", "--debit", "Debit",
                               "--credit", "Kredit"), 0)
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", self.code()), 2, "ledger changed")

    def test_apply_needs_selected_ledger_and_operator_terminal(self):
        self.assertEqual(self.simulate(), 0)
        self.assertEqual(quiet("preview", "--proposal", str(self.prop)), 0)
        before = fcheck._sha256(self.gl)
        code = self.code()
        args = ["--proposal", str(self.prop), "--approve", code]
        self.assertEqual(self.apply(*args, ledger=self.data / "other.xlsx"), 2)
        cli = ["apply", "--ledger", str(self.gl), *args]
        self.assertEqual(quiet(*cli), 2)

        class Terminal(io.StringIO):
            def isatty(self):
                return True

        for reply, expected in ((f"{code}\n", 2), (f"APPLY {code}\n", 0)):
            stderr = Terminal()
            with patch.object(sys, "stdin", Terminal(reply)), contextlib.redirect_stderr(stderr), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(fcheck.main(cli), expected)
            self.assertIn(self.gl.name, stderr.getvalue())
            self.assertIn(str(self.preview().name), stderr.getvalue())
            if expected == 2:
                self.assertEqual(fcheck._sha256(self.gl), before)
                self.assertFalse((self.out / "backup").exists())
        self.assertNotEqual(fcheck._sha256(self.gl), before)

    def test_apply_keeps_recovery_record_if_receipt_cannot_be_finalized(self):
        self.assertEqual(self.simulate(), 0)
        self.assertEqual(quiet("preview", "--proposal", str(self.prop)), 0)
        before = fcheck._sha256(self.gl)
        replace = fcheck.os.replace
        receipt = Path(str(self.prop) + ".applied.json")

        def replace_ledger_only(src, dst):
            if dst == receipt:
                raise PermissionError("receipt could not be finalized")
            return replace(src, dst)

        with patch.object(fcheck.os, "replace", side_effect=replace_ledger_only):
            self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", self.code()), 2)
        self.assertFalse(receipt.exists())
        pending = json.loads(receipt.with_suffix(".pending").read_text(encoding="utf-8"))
        self.assertEqual(pending["ledger_sha256_before"], before)
        self.assertEqual(pending["ledger_sha256_after"], fcheck._sha256(self.gl))
        self.assertEqual(fcheck._sha256(pending["backup"]), before)
        self.assertNotEqual(pending["ledger_sha256_after"], before)

    def test_integrity_accepts_only_approved_changes(self):
        quiet("preflight", str(self.data))
        self.assertEqual(self.simulate(), 0)
        quiet("preview", "--proposal", str(self.prop))
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", self.code()), 0)
        self.assertEqual(quiet("integrity", str(self.data)), 0)
        import openpyxl
        wb = openpyxl.load_workbook(self.gl)
        wb["GL"]["E2"] = 1
        wb.save(self.gl)
        self.assertEqual(quiet("integrity", str(self.data)), 1)

    def test_apply_refuses_an_edited_preview_or_changed_proposal(self):
        self.assertEqual(self.simulate(), 0)
        quiet("preview", "--proposal", str(self.prop))
        code = self.code()
        import openpyxl
        wb = openpyxl.load_workbook(self.preview())
        wb["GL"]["E6"] = 999
        wb.save(self.preview())
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", code), 2)
        self.prop.write_text(self.prop.read_text(encoding="utf-8") + "K2,2026-04-03,6400,1,0,x\n", encoding="utf-8")
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", code), 2)
        self.assertFalse((self.out / "backup").exists())

    def test_apply_refuses_code_from_a_replaced_preview(self):
        self.assertEqual(self.simulate(), 0)
        self.assertEqual(quiet("preview", "--proposal", str(self.prop)), 0)
        stale_code = self.code()

        import openpyxl
        wb = openpyxl.load_workbook(self.gl)
        wb["GL"]["G2"] = "Keterangan dana awal diperbarui"
        wb.save(self.gl)
        wb.close()
        current = self.gl.read_bytes()
        self.assertEqual(self.simulate(), 0)
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", stale_code), 2)

        self.assertEqual(quiet("preview", "--proposal", str(self.prop)), 0)
        self.assertNotEqual(self.code(), stale_code)
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", stale_code), 2)
        self.assertEqual(self.gl.read_bytes(), current)
        self.assertFalse((self.out / "backup").exists())
        self.assertFalse(Path(str(self.prop) + ".applied.json").exists())
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", self.code()), 0)

    def test_apply_preserves_preview_settings(self):
        original = self.gl.read_bytes()
        self.assertEqual(self.simulate(), 0)
        self.assertEqual(quiet("preview", "--proposal", str(self.prop), "--decimal", "comma"), 0)
        args = ("--proposal", str(self.prop), "--approve", self.code())
        self.assertEqual(self.apply(*args, "--decimal", "dot"), 2)
        self.assertEqual(self.gl.read_bytes(), original)
        self.assertFalse((self.out / "backup").exists())
        self.assertEqual(self.apply(*args), 0)

    def test_apply_refuses_open_workbook_even_with_current_code(self):
        original = self.gl.read_bytes()
        self.assertEqual(self.simulate(), 0)
        self.assertEqual(quiet("preview", "--proposal", str(self.prop)), 0)
        (self.gl.parent / f"~${self.gl.name}").touch()
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", self.code()), 2)
        self.assertEqual(self.gl.read_bytes(), original)
        self.assertFalse((self.out / "backup").exists())
        self.assertFalse(Path(str(self.prop) + ".applied.json").exists())

    def test_apply_on_a_csv_ledger(self):
        gl = self.data / "gl.csv"
        gl.write_text("No,Akun,Debit,Kredit\nJ1,1104,100,0\nJ1,1102,0,100\n", encoding="utf-8")
        self.assertEqual(self.simulate(gl), 0)
        self.assertEqual(quiet("preview", "--proposal", str(self.prop)), 0)
        self.assertEqual(self.apply("--proposal", str(self.prop), "--approve", self.code(), ledger=gl), 0)
        text = gl.read_text(encoding="utf-8")
        self.assertIn("K1,6400,250000,0", text)
        self.assertNotIn("\n\n", text.replace("\r\n", "\n"))


class Plan(unittest.TestCase):
    GOOD = """# Rencana: VBA sama dengan referensi

## Target

Rekap dari VBA sama persis dengan rekap lama, supaya staf bisa pindah.

## Selesai jika

Selisih 0 di setiap bulan dan cabang untuk 3 bulan data, dicek dengan tie.

## Garis besar

1. Petakan sheet
2. Bandingkan
3. Telusuri selisih

## Peran

- Pengguna: menyetujui. Agent: membandingkan dan menelusuri.

## Langkah

| No | Langkah | Oleh | Cek | Selesai jika | Status | Bukti |
|---|---|---|---|---|---|---|
| 1 | Bandingkan rekap Q1 | agent | tie | selisih 0 | selesai | evidence-2026-11-29-q1.md |
| 2 | Uji paralel oleh staf | staf | tie | selisih 0 | belum | |

## Keputusan dan pertanyaan terbuka

Tidak ada.
"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "data"
        self.data.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, text):
        p = self.data / "plan-x.md"
        p.write_text(text, encoding="utf-8")
        return p

    def test_skeleton_is_incomplete_until_filled(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(fcheck.main(["plan", str(self.data), "--target", "VBA sama dengan referensi"]), 0)
        path = Path(buf.getvalue().strip())
        self.assertEqual(path.parent.name, "fskill-output")
        self.assertTrue(fcheck.check_plan(path)[0])

    def test_a_filled_plan_passes_and_counts_steps(self):
        problems, counts = fcheck.check_plan(self.write(self.GOOD))
        self.assertEqual(problems, [])
        self.assertEqual(counts, {"done": 1, "todo": 1})

    def test_done_when_needs_a_measure(self):
        bad = self.GOOD.replace("Selisih 0 di setiap bulan dan cabang untuk 3 bulan data, dicek dengan tie.",
                                "Kalau semuanya sudah beres dan rapi.")
        self.assertTrue(any("no measure" in p for p in fcheck.check_plan(self.write(bad))[0]))

    def test_a_done_step_needs_evidence(self):
        bad = self.GOOD.replace("| selesai | evidence-2026-11-29-q1.md |", "| selesai | |")
        self.assertTrue(any("names no evidence" in p for p in fcheck.check_plan(self.write(bad))[0]))

    def test_outline_is_at_most_seven(self):
        bad = self.GOOD.replace("3. Telusuri selisih", "\n".join(f"{i}. Bagian {i}" for i in range(3, 10)))
        self.assertTrue(any("7 or fewer" in p for p in fcheck.check_plan(self.write(bad))[0]))


class Economy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_vba_decompression(self):
        chunk = bytes([0x08]) + b"abc" + (0x2003).to_bytes(2, "little")
        header = (0xB000 | (len(chunk) + 2 - 3)).to_bytes(2, "little")
        self.assertEqual(fcheck._ovba_decompress(b"\x01" + header + chunk), b"abcabcabc")

    def test_vba_refuses_a_file_without_a_project(self):
        import openpyxl
        path = self.dir / "plain.xlsx"
        openpyxl.Workbook().save(path)
        self.assertEqual(quiet("macros", str(path)), 2)
        self.assertEqual(quiet("vba", str(path)), 2, "the old name still works")

    def test_formulas_flags_a_cell_naming_another_columns_book(self):
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Arus"
        for r in range(1, 11):
            ws.cell(row=r, column=2, value=f'=SUMIFS(D!$E:$E,D!$B:$B,"UTARA",D!$C:$C,$A{r})')
            book = "UTARA" if r == 5 else "SELATAN"
            ws.cell(row=r, column=3, value=f'=SUMIFS(D!$E:$E,D!$B:$B,"{book}",D!$C:$C,$A{r})')
        path = self.dir / "arus.xlsx"
        wb.save(path)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(fcheck.main(["formulas", str(path), "--sheet", "Arus"]), 1)
        self.assertIn("ODD C5", buf.getvalue())
        self.assertNotIn("ODD B", buf.getvalue())

    def test_inventory_brief_is_one_line_per_sheet(self):
        gl = self.dir / "gl.csv"
        gl.write_text("Tanggal,Akun,Debit\n2026-01-01,1101,5\n2026-01-02,1101,6\n", encoding="utf-8")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fcheck.main(["inventory", "--brief", str(gl)])
        lines = [l for l in buf.getvalue().splitlines() if l.strip()]
        self.assertEqual(len(lines), 1)
        self.assertIn("2 rows", lines[0])

    def test_plan_status_is_a_short_card(self):
        plan = self.dir / "plan-x.md"
        plan.write_text(Plan.GOOD, encoding="utf-8")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(fcheck.main(["plan", "--status", str(plan)]), 0)
        out = buf.getvalue()
        self.assertLessEqual(len(out.splitlines()), 15)
        self.assertIn("Next: 2.", out)
        self.assertIn("Steps: done 1", out)
