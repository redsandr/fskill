"""Month-long fictional intake, changing formats and guarded handoff."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "fskill" / "checks"))
import fcheck  # noqa: E402
from workflow import digest  # noqa: E402


class Month(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.data = root / "incoming"
        self.data.mkdir()
        self.external = root / "other-team"
        self.external.mkdir()
        self.out = self.data / "fskill-output"
        self.bank = self.data / "Fictional bank.csv"
        self.bank.write_text("Reference,Debit\nA-1,100\nB-1,200\n", encoding="utf-8")
        self.journal = self.external / "Fictional journal.xlsx"
        book = Workbook()
        book.active.title = "GL"
        book.active.append(["Document", "Amount"])
        book.active.append(["A-1", 100])
        book.active.append(["B-1", 200])
        book.save(self.journal)
        self.pdf = self.external / "Fictional agreement.pdf"
        self.pdf.write_bytes(b"fictional document contents")
        self.requirements = root / "expected.json"
        self.requirements.write_text(json.dumps({"sources": [
            {"id": "bank", "owner": "Treasury", "entities": ["Fictional-A"]},
            {"id": "journal", "owner": "Accounting", "entities": ["Fictional-A"]},
            {"id": "agreement", "owner": "Legal", "entities": ["Fictional-A"]}
        ]}), encoding="utf-8")

    def call(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = fcheck.main(list(args))
        return code, stdout.getvalue(), stderr.getvalue()

    def start(self):
        code, output, error = self.call("month-start", str(self.data), "--period", "2026-11", "--goal",
                                        "close fictional November", "--requirements", str(self.requirements))
        self.assertEqual(code, 0, error)
        expected = len(json.loads(self.requirements.read_text(encoding="utf-8"))["sources"])
        self.assertIn(f"{expected} expected source type(s)", output)
        return next((self.out / ".fskill-work").glob("*/run.json"))

    def add(self, run, slot, file):
        code, output, error = self.call("month-add", "--run", str(run), "--slot", slot,
                                        "--entity", "Fictional-A", "--file", str(file))
        self.assertEqual(code, 0, error)
        self.assertIn("Registered", output)
        state = json.loads(run.read_text(encoding="utf-8"))
        return state["sources"][-1]

    def import_table(self, run, source, columns, sheet=None, expected=2):
        mapping = run.parent / f"mapping-{source['id']}.json"
        mapping.write_text(json.dumps({"record_type": source["slot"], "sheet": sheet,
                                       "columns": columns, "numeric": ["amount"]}), encoding="utf-8")
        code, output, error = self.call("month-import", "--run", str(run), "--source-id", source["id"],
                                        "--mapping", str(mapping))
        self.assertEqual(code, 0, error)
        self.assertIn(f"{expected} fact(s)", output)

    def result(self, run, bank_source, pdf_source=None, link_file=None, other_sources=()):
        book = Workbook()
        book.active.title = "Result"
        book.active.append(["Reference", "Amount"])
        book.active.append(["A-1", 100])
        book.active.append(["B-1", 200])
        audit = book.create_sheet("fskill audit")
        audit.append(["Source", "Action", "Reason", "Status", "Reference"])
        audit.append([bank_source["name"], "mapped", "reference and amount", "measured", bank_source["id"]])
        for source in other_sources:
            audit.append([source["name"], "mapped", "source registered and imported", "measured", source["id"]])
        if pdf_source:
            audit.append([pdf_source["name"], "extracted", "host reading needs source review", "open",
                          f"{pdf_source['id']} page 1"])
        if link_file:
            audit.append([bank_source["name"], "unresolved", "multiple candidate groups", "open", link_file])
        control = book.create_sheet("fskill control")
        control.append(["Metric", "Expected", "Actual", "Difference", "Source"])
        control.append(["Bank November", 300, 300, 0, bank_source["name"]])
        for source in other_sources:
            control.append([f"{source['slot']} November", 300, 300, 0, source["name"]])
        staged = run.parent / "draft.xlsx"
        book.save(staged)
        verify = run.parent / "verification.json"
        checks = [{"metric": "Bank November", "source": bank_source["path"],
                            "sheet": "Fictional bank", "value": "Debit", "where": [],
                            "result_sheet": "Result", "result_value": "Amount", "result_where": []}]
        for source in other_sources:
            checks.append({"metric": f"{source['slot']} November", "source": source["path"],
                           "sheet": "GL", "value": "Amount", "where": [],
                           "result_sheet": "Result", "result_value": "Amount", "result_where": []})
        verify.write_text(json.dumps({"checks": checks}), encoding="utf-8")
        return staged, verify

    def test_required_sources_block_handoff(self):
        run = self.start()
        bank = self.add(run, "bank", self.bank)
        self.import_table(run, bank, {"reference": "Reference", "amount": "Debit"})
        staged, verify = self.result(run, bank)
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("month has missing", error)
        self.assertTrue(run.exists())

    def test_new_source_requirement_can_be_added_mid_month(self):
        run = self.start()
        additions = run.parent / "new-requirements.json"
        additions.write_text(json.dumps({"sources": [
            {"id": "assets", "owner": "Fixed assets", "entities": ["Fictional-A"]}
        ]}), encoding="utf-8")
        code, output, error = self.call("month-extend", "--run", str(run),
                                        "--requirements", str(additions))
        self.assertEqual(code, 0, error)
        self.assertIn("total 4", output)
        code, status, _ = self.call("month-status", "--run", str(run))
        self.assertEqual(code, 1)
        self.assertIn("assets:Fictional-A", status)
        state = json.loads(run.read_text(encoding="utf-8"))
        self.assertEqual(len(state["monthly"]["requirement_files"]), 2)
        code, _, error = self.call("month-extend", "--run", str(run),
                                   "--requirements", str(additions))
        self.assertEqual(code, 2)
        self.assertIn("already exists", error)

    def test_month_intake_link_and_review_handoff(self):
        run = self.start()
        bank = self.add(run, "bank", self.bank)
        journal = self.add(run, "journal", self.journal)
        pdf = self.add(run, "agreement", self.pdf)
        original_hashes = {s["id"]: digest(s["path"]) for s in (bank, journal, pdf)}
        self.import_table(run, bank, {"reference": "Reference", "amount": "Debit"})
        self.import_table(run, journal, {"reference": "Document", "amount": "Amount"}, "GL")
        host = run.parent / "host.jsonl"
        host.write_text(json.dumps({"locator": "page 1", "type": "agreement",
                                    "fields": {"term": "fictional"}}) + "\n", encoding="utf-8")
        code, output, _ = self.call("month-import-host", "--run", str(run), "--source-id", pdf["id"],
                                    "--records", str(host))
        self.assertEqual(code, 1)
        self.assertIn("source review remains open", output)
        code, output, _ = self.call("month-link-exact", "--run", str(run), "--left-type", "bank",
                                    "--right-type", "journal", "--keys", "entity,period,reference,amount")
        self.assertEqual(code, 0)
        self.assertIn("Exact links: 2; open groups: 0", output)
        code, status, _ = self.call("month-status", "--run", str(run))
        self.assertEqual(code, 1)
        self.assertIn("open_sources: 1", status)
        staged, verify = self.result(run, bank, pdf, other_sources=(journal,))
        code, output, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                        "--verify", str(verify))
        self.assertEqual(code, 0, error)
        self.assertIn("Ready for review", output)
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), ["HASIL-FSKILL.xlsx", "backup"])
        self.assertFalse(run.exists())
        for source in (bank, journal, pdf):
            backup = self.out / "backup" / source["backup_relative"]
            self.assertEqual(digest(backup), original_hashes[source["id"]])
        self.assertTrue((self.out / "backup" / "trace" / "run.json").is_file())
        self.assertTrue((self.out / "backup" / "trace" / "verification.json").is_file())

    def test_new_version_supersedes_old_and_invalidates_links(self):
        run = self.start()
        first = self.add(run, "bank", self.bank)
        journal = self.add(run, "journal", self.journal)
        self.import_table(run, first, {"reference": "Reference", "amount": "Debit"})
        self.import_table(run, journal, {"reference": "Document", "amount": "Amount"}, "GL")
        code, _, _ = self.call("month-link-exact", "--run", str(run), "--left-type", "bank",
                                "--right-type", "journal", "--keys", "reference,amount")
        self.assertEqual(code, 0)
        self.bank.write_text("Reference,Debit\nA-1,100\nB-1,201\n", encoding="utf-8")
        second = self.add(run, "bank", self.bank)
        self.assertNotEqual(first["sha256"], second["sha256"])
        state = json.loads(run.read_text(encoding="utf-8"))
        self.assertFalse(next(s for s in state["sources"] if s["id"] == first["id"])["active"])
        code, output, _ = self.call("month-status", "--run", str(run))
        self.assertEqual(code, 1)
        self.assertIn("unimported: 1", output)
        self.assertIn("stale_links: 1", output)
        self.assertEqual(digest(first["path"]), first["sha256"])

    def test_host_rows_need_real_locator(self):
        run = self.start()
        pdf = self.add(run, "agreement", self.pdf)
        host = run.parent / "host.jsonl"
        host.write_text(json.dumps({"locator": "somewhere", "type": "agreement",
                                    "fields": {"term": "fictional"}}) + "\n", encoding="utf-8")
        code, _, error = self.call("month-import-host", "--run", str(run), "--source-id", pdf["id"],
                                   "--records", str(host))
        self.assertEqual(code, 2)
        self.assertIn("page or paragraph locator", error)
        self.assertNotIn(pdf["id"], json.loads(run.read_text(encoding="utf-8"))["monthly"]["imports"])

    def test_scan_and_changed_original_are_visible(self):
        run = self.start()
        code, output, _ = self.call("month-scan", "--run", str(run), "--folder", str(self.data))
        self.assertEqual(code, 1)
        self.assertIn("1 new file(s)", output)
        bank = self.add(run, "bank", self.bank)
        code, output, _ = self.call("month-scan", "--run", str(run), "--folder", str(self.data))
        self.assertEqual(code, 0)
        self.assertIn("0 new file(s), 0 changed", output)
        self.bank.write_text("Reference,Debit\nA-1,101\n", encoding="utf-8")
        code, output, _ = self.call("month-status", "--run", str(run))
        self.assertEqual(code, 1)
        self.assertIn("changed_origins: 1", output)
        self.assertEqual(digest(bank["path"]), bank["sha256"])

    def test_proposed_link_stays_open_with_source_locators(self):
        run = self.start()
        bank = self.add(run, "bank", self.bank)
        journal = self.add(run, "journal", self.journal)
        self.import_table(run, bank, {"reference": "Reference", "amount": "Debit"})
        self.import_table(run, journal, {"reference": "Document", "amount": "Amount"}, "GL")
        state = json.loads(run.read_text(encoding="utf-8"))
        facts = {}
        for source in (bank, journal):
            path = run.parent / state["monthly"]["imports"][source["id"]]["file"]
            facts[source["slot"]] = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        proposal = run.parent / "proposal.jsonl"
        proposal.write_text(json.dumps({"left": facts["bank"][0]["id"],
                                        "right": facts["journal"][0]["id"],
                                        "status": "inferred", "reason": "description may refer to same payment"}) + "\n",
                            encoding="utf-8")
        code, output, _ = self.call("month-link-proposed", "--run", str(run), "--links", str(proposal))
        self.assertEqual(code, 1)
        self.assertIn("1 proposed link(s)", output)
        state = json.loads(run.read_text(encoding="utf-8"))
        detail = json.loads((run.parent / state["monthly"]["links"][0]["file"]).read_text(encoding="utf-8"))
        self.assertEqual(detail["proposed"][0]["left_locator"], "Fictional bank row 2")
        self.assertEqual(detail["proposed"][0]["right_locator"], "GL row 2")

    def test_all_active_source_versions_must_be_in_audit(self):
        run = self.start()
        bank = self.add(run, "bank", self.bank)
        journal = self.add(run, "journal", self.journal)
        pdf = self.add(run, "agreement", self.pdf)
        self.import_table(run, bank, {"reference": "Reference", "amount": "Debit"})
        self.import_table(run, journal, {"reference": "Document", "amount": "Amount"}, "GL")
        host = run.parent / "host.jsonl"
        host.write_text(json.dumps({"locator": "page 1", "type": "agreement",
                                    "fields": {"term": "fictional"}}) + "\n", encoding="utf-8")
        self.call("month-import-host", "--run", str(run), "--source-id", pdf["id"], "--records", str(host))
        staged, verify = self.result(run, bank, pdf, other_sources=(journal,))
        from openpyxl import load_workbook
        book = load_workbook(staged)
        book["fskill audit"].delete_rows(3)
        book.save(staged)
        book.close()
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("source version missing from audit", error)

    def test_all_numeric_sources_need_independent_controls(self):
        run = self.start()
        bank = self.add(run, "bank", self.bank)
        journal = self.add(run, "journal", self.journal)
        pdf = self.add(run, "agreement", self.pdf)
        self.import_table(run, bank, {"reference": "Reference", "amount": "Debit"})
        self.import_table(run, journal, {"reference": "Document", "amount": "Amount"}, "GL")
        host = run.parent / "host.jsonl"
        host.write_text(json.dumps({"locator": "page 1", "type": "agreement",
                                    "fields": {"term": "fictional"}}) + "\n", encoding="utf-8")
        self.call("month-import-host", "--run", str(run), "--source-id", pdf["id"], "--records", str(host))
        staged, verify = self.result(run, bank, pdf, other_sources=(journal,))
        record = json.loads(verify.read_text(encoding="utf-8"))
        record["checks"].pop()
        verify.write_text(json.dumps(record), encoding="utf-8")
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("numeric population missing", error)
        self.assertTrue(run.exists())

    def test_changed_registered_original_blocks_handoff(self):
        run = self.start()
        bank = self.add(run, "bank", self.bank)
        journal = self.add(run, "journal", self.journal)
        pdf = self.add(run, "agreement", self.pdf)
        self.import_table(run, bank, {"reference": "Reference", "amount": "Debit"})
        self.import_table(run, journal, {"reference": "Document", "amount": "Amount"}, "GL")
        host = run.parent / "host.jsonl"
        host.write_text(json.dumps({"locator": "page 1", "type": "agreement",
                                    "fields": {"term": "fictional"}}) + "\n", encoding="utf-8")
        self.call("month-import-host", "--run", str(run), "--source-id", pdf["id"], "--records", str(host))
        staged, verify = self.result(run, bank, pdf, other_sources=(journal,))
        self.bank.write_text("Reference,Debit\nA-1,100\nB-1,201\n", encoding="utf-8")
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("changed_origins", error)

    def test_unverified_host_source_must_be_marked_open(self):
        run = self.start()
        bank = self.add(run, "bank", self.bank)
        journal = self.add(run, "journal", self.journal)
        pdf = self.add(run, "agreement", self.pdf)
        self.import_table(run, bank, {"reference": "Reference", "amount": "Debit"})
        self.import_table(run, journal, {"reference": "Document", "amount": "Amount"}, "GL")
        host = run.parent / "host.jsonl"
        host.write_text(json.dumps({"locator": "page 1", "type": "agreement",
                                    "fields": {"term": "fictional"}}) + "\n", encoding="utf-8")
        self.call("month-import-host", "--run", str(run), "--source-id", pdf["id"], "--records", str(host))
        staged, verify = self.result(run, bank, pdf, other_sources=(journal,))
        from openpyxl import load_workbook
        book = load_workbook(staged)
        book["fskill audit"]["D4"] = "measured"
        book.save(staged)
        book.close()
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("unverified source not marked open", error)

    def test_superseded_trace_must_still_match_its_hash(self):
        run = self.start()
        old_bank = self.add(run, "bank", self.bank)
        self.import_table(run, old_bank, {"reference": "Reference", "amount": "Debit"})
        journal = self.add(run, "journal", self.journal)
        pdf = self.add(run, "agreement", self.pdf)
        self.import_table(run, journal, {"reference": "Document", "amount": "Amount"}, "GL")
        self.bank.write_text("Reference,Debit\nA-1,100\nB-1,200\nC-1,0\n", encoding="utf-8")
        bank = self.add(run, "bank", self.bank)
        self.import_table(run, bank, {"reference": "Reference", "amount": "Debit"}, expected=3)
        host = run.parent / "host.jsonl"
        host.write_text(json.dumps({"locator": "page 1", "type": "agreement",
                                    "fields": {"term": "fictional"}}) + "\n", encoding="utf-8")
        self.call("month-import-host", "--run", str(run), "--source-id", pdf["id"], "--records", str(host))
        staged, verify = self.result(run, bank, pdf, other_sources=(journal,))
        state = json.loads(run.read_text(encoding="utf-8"))
        old_facts = run.parent / state["monthly"]["imports"][old_bank["id"]]["file"]
        old_facts.write_text("tampered\n", encoding="utf-8")
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("month fact trace changed", error)

    def test_duplicate_host_locator_is_rejected(self):
        run = self.start()
        pdf = self.add(run, "agreement", self.pdf)
        host = run.parent / "host.jsonl"
        row = {"locator": "page 1", "type": "agreement", "fields": {"term": "fictional"}}
        host.write_text(json.dumps(row) + "\n" + json.dumps(row) + "\n", encoding="utf-8")
        code, _, error = self.call("month-import-host", "--run", str(run), "--source-id", pdf["id"],
                                   "--records", str(host))
        self.assertEqual(code, 2)
        self.assertIn("repeated source locator", error)

    def test_empty_extraction_cannot_count_as_imported(self):
        run = self.start()
        pdf = self.add(run, "agreement", self.pdf)
        host = run.parent / "empty.jsonl"
        host.write_text("", encoding="utf-8")
        code, _, error = self.call("month-import-host", "--run", str(run), "--source-id", pdf["id"],
                                   "--records", str(host))
        self.assertEqual(code, 2)
        self.assertIn("selected no facts", error)
        self.assertNotIn(pdf["id"], json.loads(run.read_text(encoding="utf-8"))["monthly"]["imports"])

    def test_exact_links_hold_duplicate_keys_open(self):
        run = self.start()
        bank = self.add(run, "bank", self.bank)
        journal = self.add(run, "journal", self.journal)
        self.import_table(run, bank, {"reference": "Reference", "amount": "Debit"})
        self.import_table(run, journal, {"reference": "Document", "amount": "Amount"}, "GL")
        self.bank.write_text("Reference,Debit\nA-1,100\nA-1,100\nB-1,200\n", encoding="utf-8")
        replacement = self.add(run, "bank", self.bank)
        self.import_table(run, replacement, {"reference": "Reference", "amount": "Debit"}, expected=3)
        code, output, error = self.call("month-link-exact", "--run", str(run), "--left-type", "bank",
                                        "--right-type", "journal", "--keys", "reference,amount")
        self.assertEqual(code, 1, error)
        self.assertIn("Exact links: 1; open groups: 1", output)

    def test_large_duplicate_group_keeps_cli_output_bounded(self):
        run = self.start()
        self.bank.write_text("Reference,Debit\n" + "A-1,100\n" * 500, encoding="utf-8")
        bank = self.add(run, "bank", self.bank)
        journal = self.add(run, "journal", self.journal)
        self.import_table(run, bank, {"reference": "Reference", "amount": "Debit"}, expected=500)
        self.import_table(run, journal, {"reference": "Document", "amount": "Amount"}, "GL")
        code, output, error = self.call("month-link-exact", "--run", str(run), "--left-type", "bank",
                                        "--right-type", "journal", "--keys", "reference,amount")
        self.assertEqual(code, 1, error)
        self.assertIn("Exact links: 0; open groups: 2", output)
        self.assertLess(len(output), 850)
        state = json.loads(run.read_text(encoding="utf-8"))
        detail = json.loads((run.parent / state["monthly"]["links"][0]["file"]).read_text(encoding="utf-8"))
        group = next(item for item in detail["open"] if item["reason"] == "multiple_candidates")
        self.assertEqual(len(group["left"]), 500)

    def close_requirements(self, workstreams):
        self.requirements.write_text(json.dumps({"sources": [
            {"id": "bank", "owner": "Treasury", "entities": ["Fictional-A"]},
            {"id": "journal", "owner": "Accounting", "entities": ["Fictional-A"]}
        ], "workstreams": workstreams}), encoding="utf-8")

    def close_sources(self, run):
        bank = self.add(run, "bank", self.bank)
        journal = self.add(run, "journal", self.journal)
        self.import_table(run, bank, {"reference": "Reference", "amount": "Debit"})
        self.import_table(run, journal, {"reference": "Document", "amount": "Amount"}, "GL")
        return bank, journal

    def close_result(self, run, bank, journal, rows):
        from openpyxl import load_workbook
        staged, verify = self.result(run, bank, other_sources=(journal,))
        book = load_workbook(staged)
        close = book.create_sheet("fskill close")
        close.append(["Workstream", "Entity", "Status", "Source Versions", "Control Metrics",
                      "Result Sheet", "Result Cell", "Open Decision"])
        for row in rows:
            close.append(row)
            source = bank if bank["id"] in row[3] else journal
            reference = f"{row[0]}:{row[1]}" if row[1] else row[0]
            book["fskill audit"].append([source["name"], "close", "source-backed workstream",
                                          "open" if row[2] == "open" else "measured", reference])
        book.save(staged)
        book.close()
        return staged, verify

    def test_workstream_handoff_ties_sources_controls_and_result(self):
        self.close_requirements([{"id": "reconcile", "sources": ["bank", "journal"],
                                  "entities": ["Fictional-A"]}])
        run = self.start()
        bank, journal = self.close_sources(run)
        staged, verify = self.close_result(run, bank, journal, [
            ["reconcile", "Fictional-A", "ready", f"{bank['id']}; {journal['id']}",
             "Bank November; journal November", "Result", "B2", ""]])
        code, output, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                        "--verify", str(verify))
        self.assertEqual(code, 0, error)
        self.assertIn("Ready for review", output)
        self.assertTrue((self.out / "HASIL-FSKILL.xlsx").is_file())

    def test_workstream_missing_or_stale_source_blocks_handoff(self):
        self.close_requirements([{"id": "reconcile", "sources": ["bank", "journal"],
                                  "entities": ["Fictional-A"]}])
        run = self.start()
        bank, journal = self.close_sources(run)
        staged, verify = self.close_result(run, bank, journal, [])
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("required close workstream missing", error)
        staged, verify = self.close_result(run, bank, journal, [
            ["reconcile", "Fictional-A", "ready", bank["id"],
             "Bank November; journal November", "Result", "B2", ""]])
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("stale or missing source versions", error)
        staged, verify = self.close_result(run, bank, journal, [
            ["reconcile", "Fictional-A", "ready", f"{bank['id']}; {journal['id']}",
             "Bank November", "Result", "B2", ""]])
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("lacks a control", error)
        staged, verify = self.close_result(run, bank, journal, [
            ["reconcile", "Fictional-A", "ready", f"{bank['id']}; {journal['id']}",
             "Bank November; journal November", "Result", "Z99", ""]])
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("lacks a result cell", error)

    def test_open_dependency_cannot_be_marked_ready_downstream(self):
        self.close_requirements([
            {"id": "trace", "sources": ["bank"], "entities": ["Fictional-A"]},
            {"id": "reconcile", "sources": ["bank", "journal"],
             "depends_on": ["trace"], "entities": ["Fictional-A"]}])
        run = self.start()
        bank, journal = self.close_sources(run)
        staged, verify = self.close_result(run, bank, journal, [
            ["trace", "Fictional-A", "open", bank["id"], "Bank November", "", "", "Need transaction evidence"],
            ["reconcile", "Fictional-A", "ready", f"{bank['id']}; {journal['id']}",
             "Bank November; journal November", "Result", "B2", ""]])
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("depends on open trace", error)

    def test_cycle_and_unknown_source_in_close_plan_are_rejected(self):
        self.close_requirements([
            {"id": "one", "sources": ["bank"], "depends_on": ["two"]},
            {"id": "two", "sources": ["journal"], "depends_on": ["one"]}])
        code, _, error = self.call("month-start", str(self.data), "--period", "2026-11", "--goal",
                                   "close fictional November", "--requirements", str(self.requirements))
        self.assertEqual(code, 2)
        self.assertIn("dependency cycle", error)
        self.close_requirements([{"id": "one", "sources": ["unlisted"]}])
        code, _, error = self.call("month-start", str(self.data), "--period", "2026-11", "--goal",
                                   "close fictional November", "--requirements", str(self.requirements))
        self.assertEqual(code, 2)
        self.assertIn("known source types", error)

    def test_workstream_can_be_added_without_new_source_type(self):
        self.close_requirements([{"id": "trace", "sources": ["bank"]}])
        run = self.start()
        addition = run.parent / "new-workstream.json"
        addition.write_text(json.dumps({"workstreams": [
            {"id": "reconcile", "sources": ["bank", "journal"], "depends_on": ["trace"]}
        ]}), encoding="utf-8")
        code, output, error = self.call("month-extend", "--run", str(run),
                                        "--requirements", str(addition))
        self.assertEqual(code, 0, error)
        self.assertIn("1 workstream(s)", output)
        state = json.loads(run.read_text(encoding="utf-8"))
        self.assertEqual([item["id"] for item in state["monthly"]["workstreams"]], ["trace", "reconcile"])
        self.assertEqual(len(state["monthly"]["requirement_files"]), 2)

    def test_required_workstream_keeps_missing_optional_source_visible(self):
        self.requirements.write_text(json.dumps({"sources": [
            {"id": "contract", "owner": "Legal", "required": False,
             "entities": ["Fictional-A"]}
        ], "workstreams": [
            {"id": "rent", "sources": ["contract"], "entities": ["Fictional-A"]}
        ]}), encoding="utf-8")
        run = self.start()
        code, output, error = self.call("month-status", "--run", str(run))
        self.assertEqual(code, 1, error)
        self.assertIn("missing_workstreams: 1", output)
        self.assertIn("rent:Fictional-A <- contract", output)

    def test_unverified_document_cannot_make_workstream_ready(self):
        self.requirements.write_text(json.dumps({"sources": [
            {"id": "bank", "owner": "Treasury", "entities": ["Fictional-A"]},
            {"id": "journal", "owner": "Accounting", "entities": ["Fictional-A"]},
            {"id": "agreement", "owner": "Legal", "entities": ["Fictional-A"]}
        ], "workstreams": [{"id": "rent", "sources": ["agreement"],
                            "entities": ["Fictional-A"]}]}), encoding="utf-8")
        run = self.start()
        bank, journal = self.close_sources(run)
        pdf = self.add(run, "agreement", self.pdf)
        host = run.parent / "host.jsonl"
        host.write_text(json.dumps({"locator": "page 1", "type": "contract",
                                    "fields": {"term": "fictional"}}) + "\n", encoding="utf-8")
        self.call("month-import-host", "--run", str(run), "--source-id", pdf["id"],
                  "--records", str(host))
        from openpyxl import load_workbook
        staged, verify = self.result(run, bank, pdf, other_sources=(journal,))
        book = load_workbook(staged)
        close = book.create_sheet("fskill close")
        close.append(["Workstream", "Entity", "Status", "Source Versions", "Control Metrics",
                      "Result Sheet", "Result Cell", "Open Decision"])
        close.append(["rent", "Fictional-A", "ready", pdf["id"], "", "Result", "B2", ""])
        book["fskill audit"].append([pdf["name"], "close", "contract adjustment",
                                      "measured", "rent:Fictional-A"])
        book.save(staged)
        book.close()
        code, _, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                   "--verify", str(verify))
        self.assertEqual(code, 2)
        self.assertIn("unverified source facts", error)
        book = load_workbook(staged)
        book["fskill close"]["C2"] = "open"
        book["fskill close"]["H2"] = "Confirm the contract amount against page 1"
        book["fskill audit"]["D5"] = "open"
        book.save(staged)
        book.close()
        code, output, error = self.call("workflow-finish", "--run", str(run), "--result", str(staged),
                                        "--verify", str(verify))
        self.assertEqual(code, 0, error)
        self.assertIn("Ready for review", output)


if __name__ == "__main__":
    unittest.main()
