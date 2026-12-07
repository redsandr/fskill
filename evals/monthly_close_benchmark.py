"""Repeatable local mechanics trial on two invented month-close layouts.

This measures the check engine only. Agent tokens, accountant judgement and
reviewer time require separate paired trials and are intentionally absent.
"""

import argparse
import contextlib
import io
import json
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path

from openpyxl import Workbook


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "fskill" / "checks"))
import fcheck  # noqa: E402


CASES = (
    {"name": "bank_and_journal", "entity": "Fictional-A", "total": 300,
     "left": {"name": "Bank A.csv", "kind": "csv", "sheet": "Bank A",
              "header": ["Ref", "Debit"], "rows": [["A-1", 100], ["B-1", 200]],
              "slot": "bank", "type": "bank", "reference": "Ref", "amount": "Debit"},
     "right": {"name": "Journal A.xlsx", "kind": "xlsx", "sheet": "GL",
               "header": ["Doc", "Amount"], "rows": [["A-1", 100], ["B-1", 200]],
               "slot": "journal", "type": "journal", "reference": "Doc", "amount": "Amount"},
     "host": {"name": "Agreement A.pdf", "slot": "agreement", "locator": "page 1"}},
    {"name": "payroll_and_transfer", "entity": "Fictional-B", "total": 125,
     "left": {"name": "Payroll B.xlsx", "kind": "xlsx", "sheet": "Payroll",
              "header": ["Voucher", "Total"], "rows": [["P-1", 50], ["P-2", 75]],
              "slot": "payroll", "type": "payroll", "reference": "Voucher", "amount": "Total"},
     "right": {"name": "Transfer B.csv", "kind": "csv", "sheet": "Transfer B",
               "header": ["Batch", "Paid"], "rows": [["P-1", 50], ["P-2", 75]],
               "slot": "transfer", "type": "transfer", "reference": "Batch", "amount": "Paid"},
     "host": {"name": "Policy B.docx", "slot": "policy", "locator": "paragraph 4"}},
)


def _file(folder, specification):
    path = folder / specification["name"]
    if specification["kind"] == "csv":
        lines = [",".join(specification["header"])]
        lines.extend(",".join(map(str, row)) for row in specification["rows"])
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    else:
        book = Workbook()
        sheet = book.active
        sheet.title = specification["sheet"]
        sheet.append(specification["header"])
        for row in specification["rows"]:
            sheet.append(row)
        book.save(path)
        book.close()
    return path


def _call(*args):
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = fcheck.main(list(args))
    if code not in (0, 1):
        raise AssertionError(f"{args[0]} failed: {stderr.getvalue()}")
    return code, stdout.getvalue(), stderr.getvalue()


def run_case(specification):
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        incoming, external = root / "incoming", root / "other-division"
        incoming.mkdir()
        external.mkdir()
        originals = {
            specification["left"]["slot"]: _file(incoming, specification["left"]),
            specification["right"]["slot"]: _file(external, specification["right"]),
        }
        host = external / specification["host"]["name"]
        host.write_bytes(b"invented host document for mechanics trial")
        originals[specification["host"]["slot"]] = host
        expected = root / "requirements.json"
        expected.write_text(json.dumps({"sources": [
            {"id": slot, "owner": "Fictional division", "entities": [specification["entity"]]}
            for slot in originals
        ], "workstreams": [
            {"id": "reconcile", "sources": [specification["left"]["slot"], specification["right"]["slot"]],
             "entities": [specification["entity"]]},
            {"id": "host_review", "sources": [specification["host"]["slot"]],
             "entities": [specification["entity"]], "depends_on": ["reconcile"]}
        ]}), encoding="utf-8")

        calls = []
        def call(*args):
            result = _call(*args)
            calls.append({"command": args[0], "characters": len(result[1] + result[2])})
            return result

        tracemalloc.start()
        started = time.perf_counter()
        call("month-start", str(incoming), "--period", "2026-11", "--goal",
             "fictional monthly review", "--requirements", str(expected))
        run = next((incoming / "fskill-output" / ".fskill-work").glob("*/run.json"))
        sources = {}
        for slot, original in originals.items():
            call("month-add", "--run", str(run), "--slot", slot,
                 "--entity", specification["entity"], "--file", str(original))
            state = json.loads(run.read_text(encoding="utf-8"))
            sources[slot] = state["sources"][-1]

        for side in ("left", "right"):
            item = specification[side]
            source = sources[item["slot"]]
            mapping = run.parent / f"mapping-{side}.json"
            mapping.write_text(json.dumps({"record_type": item["type"], "sheet": item["sheet"],
                                           "columns": {"reference": item["reference"],
                                                       "amount": item["amount"]},
                                           "numeric": ["amount"]}), encoding="utf-8")
            code, _, _ = call("month-import", "--run", str(run), "--source-id", source["id"],
                              "--mapping", str(mapping))
            assert code == 0

        host_records = run.parent / "host.jsonl"
        host_records.write_text(json.dumps({"locator": specification["host"]["locator"],
                                            "type": specification["host"]["slot"],
                                            "fields": {"term": "invented"}}) + "\n", encoding="utf-8")
        host_slot = specification["host"]["slot"]
        code, _, _ = call("month-import-host", "--run", str(run), "--source-id",
                          sources[host_slot]["id"], "--records", str(host_records))
        assert code == 1  # host reading is still open for source review
        code, links_output, _ = call("month-link-exact", "--run", str(run),
                                    "--left-type", specification["left"]["type"],
                                    "--right-type", specification["right"]["type"],
                                    "--keys", "entity,period,reference,amount")
        assert code == 0 and "Exact links: 2; open groups: 0" in links_output
        code, status, _ = call("month-status", "--run", str(run))
        assert code == 1 and "open_sources: 1" in status

        book = Workbook()
        result = book.active
        result.title = "Result"
        result.append(["Reference", "Amount"])
        for row in specification["left"]["rows"]:
            result.append(row)
        audit = book.create_sheet("fskill audit")
        audit.append(["Source", "Action", "Reason", "Status", "Reference"])
        for side in ("left", "right"):
            source = sources[specification[side]["slot"]]
            audit.append([source["name"], "mapped", "source rows traced", "measured", source["id"]])
        host_source = sources[host_slot]
        audit.append([host_source["name"], "extracted", "source text needs independent review",
                      "open", f"{host_source['id']} {specification['host']['locator']}"])
        audit.append([sources[specification["left"]["slot"]]["name"], "close", "source-backed reconciliation",
                      "measured", f"reconcile:{specification['entity']}"])
        audit.append([host_source["name"], "close", "host evidence needs source review",
                      "open", f"host_review:{specification['entity']}"])
        control = book.create_sheet("fskill control")
        control.append(["Metric", "Expected", "Actual", "Difference", "Source"])
        checks = []
        for side in ("left", "right"):
            item = specification[side]
            source = sources[item["slot"]]
            metric = f"{item['slot']} total"
            control.append([metric, specification["total"], specification["total"], 0, source["name"]])
            checks.append({"metric": metric, "source": source["path"], "sheet": item["sheet"],
                           "value": item["amount"], "where": [], "result_sheet": "Result",
                           "result_value": "Amount", "result_where": []})
        close = book.create_sheet("fskill close")
        close.append(["Workstream", "Entity", "Status", "Source Versions", "Control Metrics",
                      "Result Sheet", "Result Cell", "Open Decision"])
        left_id = sources[specification["left"]["slot"]]["id"]
        right_id = sources[specification["right"]["slot"]]["id"]
        close.append(["reconcile", specification["entity"], "ready", f"{left_id}; {right_id}",
                      f"{specification['left']['slot']} total; {specification['right']['slot']} total",
                      "Result", "B2", ""])
        close.append(["host_review", specification["entity"], "open", host_source["id"], "", "", "",
                      "Check the original document text"])
        staged = run.parent / "draft.xlsx"
        book.save(staged)
        book.close()
        verification = run.parent / "verification.json"
        verification.write_text(json.dumps({"checks": checks}), encoding="utf-8")
        code, _, _ = call("workflow-finish", "--run", str(run), "--result", str(staged),
                          "--verify", str(verification))
        assert code == 0
        elapsed = time.perf_counter() - started
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        output = incoming / "fskill-output"
        assert sorted(path.name for path in output.iterdir()) == ["HASIL-FSKILL.xlsx", "backup"]
        backups = list((output / "backup" / "raw").rglob("*"))
        assert sum(path.is_file() for path in backups) == 3
        return {"case": specification["name"], "wall_seconds": round(elapsed, 3),
                "peak_python_mib": round(peak / (1024 * 1024), 2), "cli_calls": len(calls),
                "cli_output_characters": sum(item["characters"] for item in calls),
                "largest_call_characters": max(item["characters"] for item in calls),
                "exact_links": 2, "open_host_facts": 1, "numeric_controls": len(checks),
                "close_workstreams": 2,
                "published_workbooks": 1, "source_backups": 3}


def run_stress(row_count):
    """Measure the disk-backed matcher after importing equal invented CSVs."""
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        incoming = root / "incoming"
        incoming.mkdir()
        inputs = {}
        for slot in ("left", "right"):
            path = incoming / f"{slot}.csv"
            with path.open("w", encoding="utf-8") as stream:
                stream.write("Ref,Amount\n")
                for number in range(row_count):
                    stream.write(f"R{number:08d},1\n")
            inputs[slot] = path
        requirements = root / "requirements.json"
        requirements.write_text(json.dumps({"sources": [
            {"id": slot, "owner": "Fictional division", "entities": ["Fictional-S"]}
            for slot in inputs
        ]}), encoding="utf-8")
        _call("month-start", str(incoming), "--period", "2026-11", "--goal",
              "fictional large match", "--requirements", str(requirements))
        run = next((incoming / "fskill-output" / ".fskill-work").glob("*/run.json"))
        for slot, path in inputs.items():
            _call("month-add", "--run", str(run), "--slot", slot,
                  "--entity", "Fictional-S", "--file", str(path))
            source_id = json.loads(run.read_text(encoding="utf-8"))["sources"][-1]["id"]
            mapping = run.parent / f"mapping-{slot}.json"
            mapping.write_text(json.dumps({"record_type": slot, "sheet": slot,
                                           "columns": {"reference": "Ref", "amount": "Amount"},
                                           "numeric": ["amount"]}), encoding="utf-8")
            code, _, _ = _call("month-import", "--run", str(run), "--source-id", source_id,
                                "--mapping", str(mapping))
            assert code == 0
        tracemalloc.start()
        started = time.perf_counter()
        code, output, _ = _call("month-link-exact", "--run", str(run),
                                "--left-type", "left", "--right-type", "right",
                                "--keys", "entity,period,reference,amount")
        elapsed = time.perf_counter() - started
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        assert code == 0 and f"Exact links: {row_count}; open groups: 0" in output
        state = json.loads(run.read_text(encoding="utf-8"))
        detail = run.parent / state["monthly"]["links"][0]["file"]
        return {"rows_per_source": row_count, "facts": row_count * 2,
                "exact_links": row_count, "wall_seconds_link_only": round(elapsed, 3),
                "peak_python_mib_link_only": round(peak / (1024 * 1024), 2),
                "cli_output_characters": len(output), "link_trace_bytes": detail.stat().st_size}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stress-rows", type=int, default=0)
    options = parser.parse_args()
    if options.stress_rows < 0:
        parser.error("stress rows must be nonnegative")
    result = {"scope": "local check engine, fictional data, one warm process",
              "cases": [run_case(case) for case in CASES],
              "agent_tokens": None, "agent_cost": None, "reviewer_minutes": None}
    if options.stress_rows:
        result["stress"] = run_stress(options.stress_rows)
    print(json.dumps(result, indent=2))
