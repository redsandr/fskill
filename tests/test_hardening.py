"""Fictional regressions for reconciliation, task approval and installation."""
import contextlib
import io
import json
import stat
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "fskill" / "checks"))
sys.path.insert(0, str(ROOT / "tools"))
import fcheck
import install


def command(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = fcheck.main(["--json", *map(str, args)])
    text = out.getvalue().strip()
    return code, json.loads(text) if text.startswith(("{", "[")) else text


class Reconciliation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)

    def tie(self, left, right, key="ID", *extra):
        paths = []
        for name, text in (("left.csv", left), ("right.csv", right)):
            p = self.folder / name
            p.write_text(text, encoding="utf-8")
            paths.append(p)
        return command("tie", "--left", paths[0], "--left-key", key, "--left-value", "Amount",
                       "--right", paths[1], "--right-key", key, "--right-value", "Amount", *extra)

    def test_composite_keys_cannot_collide_on_display_separator(self):
        code, result = self.tie("Unit,ID,Amount\nA | B,C,4200\n", "Unit,ID,Amount\nA,B | C,4200\n", "Unit,ID")
        self.assertEqual(code, 1)
        self.assertEqual(len(result["differences"]), 2)
        self.assertEqual(result["matched"], [])

    def test_blank_identity_is_unresolved_even_when_totals_agree(self):
        code, result = self.tie("ID,Amount\n,4200\n", "ID,Amount\n,4200\n")
        self.assertEqual(code, 1)
        self.assertTrue(result["unresolved"])
        self.assertEqual(result["matched"], [])

    def test_negative_or_nonfinite_tolerance_is_rejected(self):
        for tolerance in ("-1", "nan", "inf"):
            with self.subTest(tolerance=tolerance):
                code, _ = self.tie("ID,Amount\nSYN-A,4200\n", "ID,Amount\nSYN-A,4500\n", "ID", "--tolerance", tolerance)
                self.assertEqual(code, 2)

    def test_nonfinite_numeric_amount_is_unreadable(self):
        for value in (float("nan"), float("inf"), Decimal("NaN"), Decimal("-Infinity")):
            with self.subTest(value=value):
                self.assertIsNone(fcheck.parse_amount(value))


class EmptySelections(unittest.TestCase):
    """A check that looked at no row must not read as a pass, and must say why it looked at none."""

    HEADER = "Tanggal,Akun,ID,Debit,Kredit\n"
    ROWS = "2026-04-01,1101,J1,100,0\n2026-04-01,4101,J1,0,100\n"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.empty = Path(self.tmp.name) / "empty.csv"
        self.full = Path(self.tmp.name) / "full.csv"
        self.empty.write_text(self.HEADER, encoding="utf-8")
        self.full.write_text(self.HEADER + self.ROWS, encoding="utf-8")

    def text(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = fcheck.main([*map(str, args)])
        return code, out.getvalue()

    def commands(self):
        bal = ("--id", "ID", "--debit", "Debit", "--credit", "Kredit")
        neg = ("--account", "Akun", "--date", "Tanggal", "--debit", "Debit", "--credit", "Kredit")
        return {
            "balance": lambda f, w=(): ("balance", f, *bal, *w),
            "negative": lambda f, w=(): ("negative", f, *neg, *w),
            "dupes": lambda f, w=(): ("dupes", f, "--cols", "ID", *w),
        }

    def test_header_only_source_is_not_a_pass_in_any_row_check(self):
        for name, build in self.commands().items():
            with self.subTest(command=name):
                code, text = self.text(*build(self.empty))
                self.assertEqual(code, 1)
                self.assertIn("NOTHING TESTED", text)
                self.assertIn("has no data rows (header only)", text)
                code, result = command(*build(self.empty))
                self.assertEqual(result["coverage"], {"rows_in_source": 0, "rows_selected": 0, "state": "empty_source"})
                self.assertFalse(result["tested"])

    def test_filter_that_keeps_nothing_is_told_apart_from_an_empty_source(self):
        for name, build in self.commands().items():
            with self.subTest(command=name):
                code, text = self.text(*build(self.full, ("--where", "Akun=9999")))
                self.assertEqual(code, 1)
                self.assertIn("has 2 data row(s), but none passed the filter", text)
                self.assertNotIn("header only", text)
                _, result = command(*build(self.full, ("--where", "Akun=9999")))
                self.assertEqual(result["coverage"], {"rows_in_source": 2, "rows_selected": 0, "state": "no_match"})

    def test_a_check_that_looked_at_rows_keeps_its_normal_result(self):
        code, text = self.text("balance", self.full, "--id", "ID", "--debit", "Debit", "--credit", "Kredit")
        self.assertEqual(code, 0)
        self.assertIn("All entries balance.", text)
        self.assertNotIn("NOTHING TESTED", text)
        _, result = command("balance", self.full, "--id", "ID", "--debit", "Debit", "--credit", "Kredit")
        self.assertEqual(result["coverage"], {"rows_in_source": 2, "rows_selected": 2, "state": "ok"})
        self.assertTrue(result["tested"])

    def tie(self, left, right, *extra):
        return ("tie", "--left", left, "--left-key", "ID", "--left-value", "Debit",
                "--right", right, "--right-key", "ID", "--right-value", "Kredit", *extra)

    def test_tie_with_two_empty_sides_is_not_agreement(self):
        code, text = self.text(*self.tie(self.empty, self.empty))
        self.assertEqual(code, 1)
        self.assertIn("NOTHING TESTED", text)
        self.assertNotIn("Both sides agree", text)
        _, result = command(*self.tie(self.empty, self.empty))
        self.assertFalse(result["tested"])
        self.assertEqual(result["keys"], 0)

    def test_tie_with_two_filters_that_keep_nothing_is_not_agreement(self):
        code, text = self.text(*self.tie(self.full, self.full, "--left-where", "Akun=9999", "--right-where", "Akun=9999"))
        self.assertEqual(code, 1)
        self.assertIn("none passed the filter", text)

    def test_tie_with_one_empty_side_says_the_differences_are_not_amount_disagreements(self):
        code, text = self.text(*self.tie(self.empty, self.full, "--right-where", "Akun=1101"))
        self.assertEqual(code, 1)
        self.assertIn("DIFF J1", text)
        self.assertIn("ONE SIDE EMPTY: left", text)
        _, result = command(*self.tie(self.empty, self.full, "--right-where", "Akun=1101"))
        self.assertEqual(result["coverage"]["left"]["state"], "empty_source")
        self.assertEqual(result["coverage"]["right"]["state"], "ok")

    def test_tie_with_both_sides_read_keeps_its_normal_result(self):
        code, text = self.text(*self.tie(self.full, self.full, "--left-where", "Akun=1101", "--right-where", "Akun=4101"))
        self.assertEqual(code, 0)
        self.assertIn("Both sides agree.", text)


class LargeResults(unittest.TestCase):
    """A long result stays short on screen and complete on disk, tied to the sources it came from."""

    def run_tie(self, folder, count, *extra):
        for name, delta in (("left.csv", 0), ("right.csv", 1)):
            rows = "".join(f"SYN-{n:06d},{100 + delta}\n" for n in range(count))
            (folder / name).write_text("ID,Amount\n" + rows, encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = fcheck.main(["tie", "--left", str(folder / "left.csv"), "--left-key", "ID", "--left-value", "Amount",
                                "--right", str(folder / "right.csv"), "--right-key", "ID", "--right-value", "Amount", *extra])
        return code, out.getvalue(), err.getvalue()

    def test_ten_thousand_differences_are_all_readable_from_the_saved_output(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            code, screen, notice = self.run_tie(folder, 10000)
            self.assertEqual(code, 1)
            self.assertLess(len(screen), 5000, "the screen stays short")
            self.assertIn("9980 more difference(s)", screen)
            out_dir = folder / "fskill-output"
            (entry,) = fcheck.read_log(out_dir)
            self.assertTrue(entry["output_truncated"])
            full = fcheck.log_output(entry, out_dir)
            self.assertEqual(full.count("DIFF "), 10000)
            self.assertEqual(entry["output_chars"], len(full))
            # Compare the file name only: on Windows runners the temp folder appears under both its short
            # (RUNNER~1) and long (runneradmin) spelling, so the full path string can differ.
            self.assertIn(Path(entry["output_file"]).name, notice)
            self.assertTrue((out_dir / entry["output_file"]).is_file())
            for item in entry["inputs"]:
                self.assertEqual(item["sha256"], fcheck._sha256(item["path"]), "same source snapshot as the saved output")

    def test_small_results_stay_on_the_log_line(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            _, _, notice = self.run_tie(folder, 30)
            (entry,) = fcheck.read_log(folder / "fskill-output")
            self.assertFalse(entry["output_truncated"])
            self.assertNotIn("output_file", entry)
            self.assertEqual(notice, "")
            self.assertEqual(fcheck.log_output(entry, folder / "fskill-output").count("DIFF "), 30)

    def test_missing_or_changed_saved_output_is_reported_not_trusted(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            self.run_tie(folder, 10000)
            out_dir = folder / "fskill-output"
            (entry,) = fcheck.read_log(out_dir)
            saved = out_dir / entry["output_file"]
            saved.write_text(saved.read_text(encoding="utf-8").replace("DIFF", "SAME", 1), encoding="utf-8")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                text = fcheck.log_output(entry, out_dir)
            self.assertIn("has changed since it was written", err.getvalue())
            self.assertEqual(text, entry["output"])
            saved.unlink()
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                fcheck.log_output(entry, out_dir)
            self.assertIn("is missing", err.getvalue())

    def test_a_log_line_cannot_point_outside_the_output_folder(self):
        with tempfile.TemporaryDirectory() as d:
            entry = {"cmd": "tie", "output": "head", "output_file": "../outside.txt", "output_sha256": "x"}
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(fcheck.log_output(entry, Path(d)), "head")
            self.assertIn("outside the output folder", err.getvalue())


class Approval(unittest.TestCase):
    def make_plan(self, d, rows):
        command("plan", d, "--target", "Synthetic close", "--lang", "en")
        plan = next((Path(d) / "fskill-output").glob("plan-*.md"))
        text = plan.read_text(encoding="utf-8")
        start = text.index(fcheck.PLAN_TABLE["en"])
        end = text.index("\n## ", start)
        body = "".join(f"\n| {n} | {t} | agent | {c} | zero | {s} | {e} |" for n, t, c, s, e in rows)
        plan.write_text(text[:start] + fcheck.PLAN_TABLE["en"] + body + "\n" + text[end:], encoding="utf-8")
        return plan

    def test_drop_then_approve_all_does_not_reactivate_dropped_task(self):
        with tempfile.TemporaryDirectory() as d:
            plan = self.make_plan(d, [(1, "Match", "tie", "proposed", ""), (2, "Check", "balance", "proposed", "")])
            fcheck.plan_edit(plan, drop="2", approve="all", quote="remove 2, approve the rest")
            _, _, steps = fcheck.plan_steps(plan)
            self.assertEqual([s[5] for s in steps], ["todo", "dropped"])
            self.assertRegex(plan.read_text(encoding="utf-8"), r"steps 1@[0-9a-f]{16}\n")

    def test_removing_the_last_proposed_task_is_saved_when_the_rest_is_already_done(self):
        with tempfile.TemporaryDirectory() as d:
            plan = self.make_plan(d, [(1, "Match", "tie", "done", "ev1.md"), (2, "Check", "balance", "done", "ev2.md"),
                                     (3, "Cutoff", "source", "proposed", "")])
            fcheck.plan_edit(plan, drop="3", approve="all", quote="hapus 3, sisanya setuju")
            _, _, steps = fcheck.plan_steps(plan)
            self.assertEqual([s[5] for s in steps], ["done", "done", "dropped"])
            self.assertNotIn("hapus 3, sisanya setuju", plan.read_text(encoding="utf-8"),
                             "no approval is recorded when no task was left to approve")

    def test_dropping_a_task_that_names_evidence_is_refused_without_writing(self):
        with tempfile.TemporaryDirectory() as d:
            plan = self.make_plan(d, [(1, "Match", "tie", "done", "ev1.md"), (2, "Cutoff", "source", "proposed", "")])
            before = plan.read_bytes()
            with self.assertRaisesRegex(fcheck.DataError, "ev1.md"):
                fcheck.plan_edit(plan, drop="1-2", approve="all", quote="hapus semua")
            self.assertEqual(plan.read_bytes(), before)

    def test_approval_with_nothing_proposed_and_no_edit_still_fails_without_writing(self):
        with tempfile.TemporaryDirectory() as d:
            plan = self.make_plan(d, [(1, "Match", "tie", "done", "ev1.md")])
            before = plan.read_bytes()
            with self.assertRaises(fcheck.DataError):
                fcheck.plan_edit(plan, approve="all", quote="setuju")
            self.assertEqual(plan.read_bytes(), before)

    def test_added_task_stays_proposed_and_is_not_approved_with_the_old_list(self):
        with tempfile.TemporaryDirectory() as d:
            plan = self.make_plan(d, [(1, "Match", "tie", "proposed", "")])
            fcheck.plan_edit(plan, approve="all", quote="setuju")
            before = plan.read_bytes()
            with self.assertRaises(fcheck.DataError):
                fcheck.plan_edit(plan, add=("Petty cash", "agent", "tie", "zero"), approve="all", quote="setuju")
            self.assertEqual(plan.read_bytes(), before)
            fcheck.plan_edit(plan, add=("Petty cash", "agent", "tie", "zero"))
            _, _, steps = fcheck.plan_steps(plan)
            self.assertEqual([s[5] for s in steps], ["todo", "proposed"])
            self.assertEqual([s[0] for s in steps], ["1", "2"])

    def test_dropped_task_number_is_kept_and_not_reused_after_resume(self):
        with tempfile.TemporaryDirectory() as d:
            plan = self.make_plan(d, [(1, "Match", "tie", "proposed", ""), (2, "Check", "balance", "proposed", "")])
            fcheck.plan_edit(plan, drop="2", approve="all", quote="hapus 2, setuju")
            fcheck.plan_edit(plan, add=("Petty cash", "agent", "tie", "zero"))
            _, _, steps = fcheck.plan_steps(plan)
            self.assertEqual([(s[0], s[5]) for s in steps], [("1", "todo"), ("2", "dropped"), ("3", "proposed")])


class Preview(unittest.TestCase):
    def test_preview_keeps_the_decimal_setting_proven_by_simulation(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            ledger = folder / "ledger.csv"
            ledger.write_text("Jurnal,Akun,Debit,Kredit\nSYN-1,1104,10.125,0\nSYN-1,6400,0,10.125\n", encoding="utf-8")
            proposal = folder / "proposal.csv"
            proposal.write_text("Jurnal,Akun,Debit,Kredit\nSYN-C,6400,1.234,0\nSYN-C,1104,0,1.234\n", encoding="utf-8")
            code, _ = command("--decimal", "dot", "simulate", ledger, "--proposal", proposal,
                              "--account", "Akun", "--debit", "Debit", "--credit", "Kredit")
            self.assertEqual(code, 0)
            before = ledger.read_bytes()
            code, result = command("preview", "--proposal", proposal)
            self.assertEqual(code, 0)
            self.assertEqual(ledger.read_bytes(), before)
            self.assertTrue(Path(result["preview"]).exists())
            record = json.loads(Path(str(proposal) + ".preview.json").read_text(encoding="utf-8"))
            self.assertEqual(record["decimal"], "dot")


class Installation(unittest.TestCase):
    def test_source_and_its_ancestors_are_rejected_before_any_delete(self):
        for target in (install.ROOT, install.SKILL, install.SKILL / "checks", install.ROOT.parent):
            with self.subTest(target=target), patch.object(install.shutil, "rmtree") as remove:
                with self.assertRaises(SystemExit):
                    install.install(target, force=True, dry_run=True)
                remove.assert_not_called()

    def test_update_clears_readonly_attributes_on_owned_files(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "fskill"
            install.install(target)
            (target / "SKILL.md").chmod(stat.S_IREAD)
            install.install(target)
            self.assertTrue((target / "checks" / "fcheck.py").is_file())
            self.assertTrue((target / install.MARKER).is_file())


if __name__ == "__main__":
    unittest.main()


class HeldProposal(unittest.TestCase):
    """A journal named as a finding but held back in the proposed actions must fail the evidence check.

    Reproduced on 4 Dec 2026: a control run named JU-0303 as a suspected duplicate in Temuan, wrote
    "Belum ada usulan jurnal koreksi ... menunggu bukti" under Usulan tindakan, and `evidence --check`
    passed the sheet as complete.
    """

    def sheet(self, findings, actions):
        heads = fcheck.EVIDENCE_HEADINGS["id"]
        bodies = ["Apakah ada entri ganda?", "Buku besar.", "Cek.", findings, actions, "Tidak ada.", "Bukti luar."]
        return "\n\n".join(f"## {h}\n\n{b}" for h, b in zip(heads, bodies)) + "\n"

    def check(self, text):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "evidence-test.md"
            path.write_text(text, encoding="utf-8")
            return fcheck.check_evidence(path)

    def test_held_journal_in_actions_is_reported(self):
        text = self.sheet(
            findings="1. Terukur: JU-0302 dan JU-0303 identik, keterangan sama.",
            actions="| No | Jurnal atau tindakan | Debit | Kredit | Status |\n|---|---|---|---|---|\n"
                    "| 1 | Belum ada usulan jurnal koreksi. Menunggu rekening koran. | - | - | menunggu |")
        problems = self.check(text)
        self.assertTrue(any("proposal" in p and "JU-0303" in p for p in problems), problems)

    def test_proposal_stated_as_a_plain_action_without_file_is_reported(self):
        text = self.sheet(
            findings="1. Terukur: JU-0303 identik dengan JU-0302.",
            actions="| No | Jurnal atau tindakan | Debit | Kredit | Status |\n|---|---|---|---|---|\n"
                    "| 1 | Jurnal pembalik JU-0303 | 4100 | 1102 | menunggu persetujuan |")
        problems = self.check(text)
        self.assertTrue(any("proposal-*.csv" in p for p in problems), problems)

    def test_a_sheet_that_names_no_journal_is_not_affected(self):
        text = self.sheet(
            findings="1. Terukur: rekap kasir tidak mencakup 14 Mei.",
            actions="Tidak ada usulan jurnal. Menunggu rekening koran.")
        self.assertEqual([p for p in self.check(text) if "journal" in p or "proposal" in p], [])
