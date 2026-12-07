"""Bounded intake, exact matching, and a single reviewable workbook handoff.

The agent interprets the goal and works on a copy. This module handles the
repeatable parts and never changes a source file or approves a journal.
"""

import csv
import datetime as dt
import hashlib
import itertools
import json
import os
import posixpath
import re
import shutil
import uuid
import xml.etree.ElementTree as ET
from collections import defaultdict
from contextlib import closing, contextmanager
from decimal import Decimal
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from readers import DataError, _open_workbook, _select_sheet, _source


EXCEL = {".xlsx", ".xlsm"}
TABLE = EXCEL | {".csv", ".tsv"}
INTERNAL = ".fskill-work"
AUDIT_SHEET = "fskill audit"
CONTROL_SHEET = "fskill control"
MAX_DISPLAY = 12
ROLE_WORDS = {
    "bank": {"bank", "mutasi", "rekening", "koran", "statement"},
    "journal": {"jurnal", "journal", "ledger", "pengeluaran", "penerimaan"},
    "coa": {"coa", "master", "akun", "accounts"},
    "benefit": {"bpjs", "kesehatan", "ketenagakerjaan", "benefit"},
    "merchant": {"mdr", "merchant", "settlement"},
    "tax": {"pajak", "pph", "ppn", "tax"},
    "asset": {"aset", "asset", "penyusutan", "depreciation"},
}


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _inside(path, parent):
    try:
        Path(path).resolve().relative_to(Path(parent).resolve())
        return True
    except ValueError:
        return False


def _sheet_glimpse(sheet):
    """Inspect at most 30 rows and 64 columns; never materialize a whole sheet."""
    sample = list(sheet.iter_rows(min_row=1, max_row=min(sheet.max_row or 1, 30),
                                  max_col=min(sheet.max_column or 1, 64), values_only=True))
    best = (0, 0, [])
    for number, row in enumerate(sample[:20], 1):
        cells = [re.sub(r"\s+", " ", str(x)).strip()[:64] for x in row if isinstance(x, str) and x.strip()]
        if len(cells) > best[0]:
            best = (len(cells), number, cells[:12])
    return {"sheet": sheet.title, "rows": sheet.max_row or 0,
            "columns": sheet.max_column or 0, "header_row": best[1], "headers": best[2]}


def _csv_glimpse(path):
    with Path(path).open("r", encoding="utf-8-sig", errors="replace", newline="") as stream:
        sample = stream.read(4096)
        stream.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        reader = csv.reader(stream, dialect)
        first = next(reader, [])
    return {"sheet": Path(path).stem, "rows": None, "columns": len(first),
            "header_row": 1, "headers": [re.sub(r"\s+", " ", str(x)).strip()[:64] for x in first[:12]]}


def _profile(path):
    p = Path(path)
    if p.suffix.lower() in EXCEL:
        with closing(_open_workbook(p)) as workbook:
            sheets = [_sheet_glimpse(s) for s in workbook.worksheets]
    elif p.suffix.lower() in TABLE:
        sheets = [_csv_glimpse(p)]
    else:
        sheets = []
    for sheet in sheets:
        title_words = set(re.findall(r"[\w]+", (p.name + " " + sheet["sheet"]).casefold()))
        header_words = set(re.findall(r"[\w]+", " ".join(sheet["headers"]).casefold()))
        roles = {role for role, cues in ROLE_WORDS.items() if title_words & cues}
        if {"rekening", "debit"} <= header_words or {"account", "withdrawal"} <= header_words:
            roles.add("bank")
        if {"jurnal", "tanggal"} <= header_words or {"journal", "date"} <= header_words:
            roles.add("journal")
        sheet["roles"] = sorted(roles)
        sheet["suspicious_header"] = any(re.search(r"(?i)ignore previous|system prompt|approved|disetujui",
                                                   header) for header in sheet["headers"])
    return {"path": str(p.resolve()), "name": p.name, "sha256": digest(p),
            "bytes": p.stat().st_size, "sheets": sheets, "reader": "table" if sheets else "host"}


def _rank(goal, profile, sheet):
    goal_words = set(re.findall(r"[\w]+", goal.casefold()))
    file_words = set(re.findall(r"[\w]+", profile["name"].casefold()))
    sheet_words = set(re.findall(r"[\w]+", sheet["sheet"].casefold()))
    header_words = set(re.findall(r"[\w]+", " ".join(sheet["headers"]).casefold()))
    score = 3 * len(goal_words & file_words) + 5 * len(goal_words & sheet_words) + len(goal_words & header_words)
    if goal_words & {"reconcile", "rekonsiliasi", "rekon", "bank", "mutasi"}:
        score += sum({"bank": 5, "journal": 3, "coa": 1}.get(role, 0) for role in sheet["roles"])
    elif goal_words & {"closing", "close", "tutup", "ajp"}:
        score += 2 * len(sheet["roles"])
    return score


def _goal_roles(goal):
    words = set(re.findall(r"[\w]+", goal.casefold()))
    if words & (ROLE_WORDS["tax"] | {"taxation"}):
        return ("tax", "journal", "coa")
    if words & ROLE_WORDS["benefit"]:
        return ("benefit", "journal", "coa")
    if words & ROLE_WORDS["asset"]:
        return ("asset", "journal", "coa")
    if words & ROLE_WORDS["merchant"]:
        return ("merchant", "bank", "journal")
    return ("bank", "journal", "coa")


@contextmanager
def _source_rows(path, requested_sheet):
    """Keep one source open while rows are consumed, without collecting its body."""
    source, excel = _source(path)
    if excel:
        with closing(_open_workbook(source)) as book:
            sheets = book.worksheets
            index = _select_sheet(source, [ws.title for ws in sheets], requested_sheet)
            chosen = sheets[index]
            yield chosen.title, chosen.iter_rows(values_only=True)
    else:
        with source.open("rb") as probe:
            prefix = probe.read(65536)
        encoding = "utf-8-sig"
        try:
            prefix.decode(encoding)
        except UnicodeDecodeError:
            encoding = "cp1252"
        with source.open("r", encoding=encoding, errors="replace", newline="") as stream:
            sample = stream.read(4096)
            stream.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
            except csv.Error:
                dialect = csv.excel
            _select_sheet(source, [source.stem], requested_sheet)
            yield source.stem, csv.reader(stream, dialect)


def _selected_rows(path, sheet, columns, where, header_row=None):
    """Yield selected physical rows and requested cells with bounded row memory."""
    from fcheck import Table, _col_letter_index, _norm, cell

    if not isinstance(where, list):
        raise DataError("where must be a list")
    filters = []
    for item in where:
        if not isinstance(item, str) or "=" not in item:
            raise DataError("where needs COLUMN=VALUE entries")
        name, value = item.split("=", 1)
        filters.append((name.strip(), value.strip().lower()))
    required = list(columns) + [name for name, _ in filters]
    with _source_rows(path, sheet) as (sheet_name, raw):
        numbered = enumerate(raw, 1)
        if header_row is not None:
            if header_row < 1:
                raise DataError("header row must be positive")
            header = None
            for number, row in numbered:
                if number == header_row:
                    header = row
                    break
            if header is None:
                raise DataError("header row is beyond the source")
            body = numbered
        else:
            sample = list(itertools.islice(numbered, 40))
            index = Table._find_header([row for _, row in sample], None, required)
            header = sample[index][1]
            body = itertools.chain(sample[index + 1:], numbered)
        headers = [_norm(value) for value in header]

        def col(name):
            target = _norm(name)
            if target in headers:
                return headers.index(target)
            if re.fullmatch(r"[A-Z]{1,3}", name):
                index = _col_letter_index(name)
                if index < len(headers):
                    return index
            raise DataError(f"column '{name}' is missing from {sheet_name}")

        indices = [col(name) for name in columns]
        selected_filters = [(col(name), value) for name, value in filters]
        for rownum, row in body:
            if not any(value not in (None, "") for value in row):
                continue
            if any(not (_norm(cell(row, idx)).startswith(value[:-1]) if value.endswith("*")
                        else _norm(cell(row, idx)) == value) for idx, value in selected_filters):
                continue
            yield sheet_name, rownum, [cell(row, idx) for idx in indices]


def _sum_selection(path, sheet, column, where, header_row, decimal, metric):
    total = Decimal(0)
    count = 0
    for _, _, values in _selected_rows(path, sheet, [column], where, header_row):
        amount = _number(values[0], decimal)
        if amount is None:
            raise DataError(f"unreadable amount in {metric}")
        total += amount
        count += 1
    if not count:
        raise DataError(f"selection is empty for {metric}")
    return total, count


def _load_run(path):
    p = Path(path).resolve()
    if p.name != "run.json" or p.parent.parent.name != INTERNAL:
        raise DataError("give the run.json created by workflow-start")
    try:
        run = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise DataError("run.json is missing or unreadable") from exc
    if run.get("id") != p.parent.name or run.get("schema") != 1:
        raise DataError("run.json identity does not match its folder")
    if not _inside(p, run["output"]):
        raise DataError("run.json points outside its output folder")
    return p, run


def _sources_unchanged(run):
    changed = []
    for source in run["sources"]:
        p = Path(source["path"])
        if not p.is_file() or digest(p) != source["sha256"]:
            changed.append(source["name"])
    if changed:
        raise DataError("source changed or missing: " + ", ".join(changed))


def cmd_start(a):
    data = Path(a.data_folder).resolve()
    if not data.is_dir():
        raise DataError(f"data folder not found: {data}")
    if not a.goal.strip():
        raise DataError("describe the desired result with --goal")
    out = (Path(a.out).resolve() if a.out else data / "fskill-output")
    if out == data or not _inside(out, data) and not a.out:
        raise DataError("output must be separate from the input folder")
    files = sorted(p for p in data.rglob("*") if p.is_file() and not p.name.startswith("~$")
                   and "fskill-output" not in p.relative_to(data).parts and not _inside(p, out))
    if not files:
        raise DataError("input folder has no files")
    if len(files) > a.max_files:
        raise DataError(f"{len(files)} files exceed --max-files {a.max_files}; choose a smaller folder")
    if out.exists() and any(p.name != INTERNAL for p in out.iterdir()):
        raise DataError(f"{out} already contains deliverables; choose a fresh --out folder")
    profiles = [_profile(p) for p in files]
    workroot = out / INTERNAL
    if workroot.exists() and any(workroot.iterdir()):
        raise DataError(f"unfinished workflow in {workroot}; resume its run.json")
    run_id = dt.datetime.now().strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:6]
    run_dir = workroot / run_id
    run_dir.mkdir(parents=True)
    run = {"schema": 1, "id": run_id, "goal": a.goal.strip(), "input": str(data),
           "output": str(out), "created": dt.datetime.now().isoformat(timespec="seconds"),
           "sources": profiles, "matches": [], "group_checks": []}
    manifest = run_dir / "run.json"
    manifest.write_text(json.dumps(run, ensure_ascii=False, indent=2), encoding="utf-8")
    choices = sorted((( _rank(a.goal, p, s), p["name"], s) for p in profiles for s in p["sheets"]),
                     key=lambda item: (-item[0], item[1], item[2]["sheet"]))
    host_count = sum(not p["sheets"] for p in profiles)
    print(f"{len(profiles)} source file(s), {len(choices)} table(s), {host_count} host-reader file(s). Work record: {manifest}")
    selected = []
    for role in _goal_roles(a.goal):
        alternatives = [item for item in choices if role in item[2]["roles"] and item not in selected]
        if role == "journal" and selected:
            other_file = [item for item in alternatives if item[1] != selected[0][1]]
            if other_file:
                alternatives = other_file
        if alternatives:
            selected.append(alternatives[0])
    selected.extend(item for item in choices if item not in selected)
    selected = selected[:MAX_DISPLAY]
    for score, name, sheet in selected:
        shown = "[text needs inspection]" if sheet["suspicious_header"] else ", ".join(sheet["headers"][:6])
        print(f"  {name} :: {sheet['sheet']} | {sheet['rows'] or '?'} rows | header {sheet['header_row']} | "
              f"hint {','.join(sheet['roles']) or '?'} | {shown}")
    if len(choices) > MAX_DISPLAY:
        print(f"  {len(choices) - MAX_DISPLAY} more sheet(s) in run.json")
    host_files = [p["name"] for p in profiles if p["reader"] == "host"]
    if host_files:
        print("  Host reader needed: " + ", ".join(host_files[:5]))
        if len(host_files) > 5:
            print(f"  {len(host_files) - 5} more host-reader file(s) in run.json")
    return 0


def _number(value, decimal_mark):
    if value is None or value == "":
        return None
    from fcheck import parse_amount
    result = parse_amount(value, decimal_mark)
    return result if result is not None and result.is_finite() else None


def _records(spec, key, amount, header_row, decimal_mark):
    from fcheck import split_source, _norm
    path, sheet = split_source(spec)
    keys = [part.strip() for part in key.split(",") if part.strip()]
    if not keys:
        raise DataError("choose at least one key column")
    rows = []
    selected_sheet = None
    for selected_sheet, rownum, values in _selected_rows(path, sheet, keys + [amount], [], header_row):
        n = _number(values[-1], decimal_mark)
        key_parts = tuple(_norm(value) for value in values[:-1])
        rows.append({"row": rownum, "key": key_parts if all(key_parts) else (),
                     "amount": str(n) if n is not None else None})
    return selected_sheet or sheet or Path(path).stem, rows


def cmd_match(a):
    run_path, run = _load_run(a.run)
    _sources_unchanged(run)
    from fcheck import split_source
    for spec in (a.left, a.right):
        path, _ = split_source(spec)
        if str(Path(path).resolve()) not in {s["path"] for s in run["sources"]}:
            raise DataError(f"source is not in this run: {Path(path).name}")
    left_sheet, left = _records(a.left, a.left_key, a.left_value, a.left_header_row, a.decimal)
    right_sheet, right = _records(a.right, a.right_key, a.right_value, a.right_header_row, a.decimal)
    groups = [defaultdict(list), defaultdict(list)]
    bad = [[], []]
    for i, rows in enumerate((left, right)):
        for row in rows:
            if not row["key"] or row["amount"] is None:
                bad[i].append(row)
            else:
                groups[i][(row["key"], Decimal(row["amount"]))].append(row["row"])
    paired, unresolved = [], []
    for key in sorted(groups[0].keys() | groups[1].keys()):
        l, r = groups[0].get(key, []), groups[1].get(key, [])
        item = {"key": list(key[0]), "amount": str(key[1]), "left_rows": l, "right_rows": r}
        if len(l) == len(r) == 1:
            paired.append(item)
        else:
            item["reason"] = "multiple_candidates" if l and r else ("left_only" if l else "right_only")
            unresolved.append(item)
    result = {"left": {"file": str(Path(split_source(a.left)[0]).resolve()), "sheet": left_sheet},
              "right": {"file": str(Path(split_source(a.right)[0]).resolve()), "sheet": right_sheet},
              "keys": {"left": a.left_key, "right": a.right_key},
              "values": {"left": a.left_value, "right": a.right_value},
              "paired": paired, "unresolved": unresolved,
              "basis": "exact key and amount; transaction identity depends on the chosen key",
              "unreadable": {"left": bad[0], "right": bad[1]}}
    target = run_path.parent / f"match-{len(run['matches']) + 1}.json"
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    run["matches"].append(target.name)
    run_path.write_text(json.dumps(run, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Exact unique pairs: {len(paired)}; unresolved groups: {len(unresolved)}; "
          f"unreadable rows: {len(bad[0]) + len(bad[1])}. Detail: {target}")
    for item in unresolved[:5]:
        print(f"  {item['reason']}: left rows {item['left_rows']}, right rows {item['right_rows']}")
    return 1 if unresolved or bad[0] or bad[1] else 0


def cmd_status(a):
    path, run = _load_run(a.run)
    _sources_unchanged(run)
    print(f"Goal: {run['goal']}")
    print(f"Sources: {len(run['sources'])}; exact-match passes: {len(run['matches'])}; "
          f"group passes: {len(run.get('group_checks', []))}; work record: {path}")
    for name in run["matches"][-3:]:
        result = json.loads((path.parent / name).read_text(encoding="utf-8"))
        unreadable = sum(len(v) for v in result["unreadable"].values())
        print(f"  {name}: {len(result['paired'])} exact pairs, {len(result['unresolved'])} groups to reason about, "
              f"{unreadable} unreadable rows")
    return 0


def _verify_workbook(path, sources, monthly=None):
    with closing(_open_workbook(path)) as wb:
        if AUDIT_SHEET not in wb or CONTROL_SHEET not in wb:
            raise DataError(f"result needs '{AUDIT_SHEET}' and '{CONTROL_SHEET}' sheets")
        audit = wb[AUDIT_SHEET]
        control = wb[CONTROL_SHEET]
        audit_rows = audit.iter_rows(values_only=True)
        if tuple(next(audit_rows, ())[:5]) != ("Source", "Action", "Reason", "Status", "Reference"):
            raise DataError("audit sheet needs Source, Action, Reason, Status, Reference columns")
        source_names = {s["name"] for s in sources}
        audit_count = 0
        for row in audit_rows:
            if not any(x is not None for x in row):
                continue
            if not row[0] or not row[1] or not row[2] or not row[3] or not row[4]:
                raise DataError("every audit row needs source, action, reason, status and reference")
            if not any(name in str(row[0]) for name in source_names):
                raise DataError(f"audit source not in input files: {row[0]}")
            audit_count += 1
        if not audit_count:
            raise DataError("audit sheet has no source-backed decisions")
        rows = control.iter_rows(values_only=True)
        if tuple(next(rows, ())[:5]) != ("Metric", "Expected", "Actual", "Difference", "Source"):
            raise DataError("control sheet needs Metric, Expected, Actual, Difference, Source columns")
        metrics = {}
        for rownum, row in enumerate(rows, 2):
            if not any(x is not None for x in row):
                continue
            if not row[0] or not row[4]:
                raise DataError("each control needs a metric and source")
            expected, actual, difference = (_number(row[i], "auto") for i in (1, 2, 3))
            if None in (expected, actual, difference) or actual - expected != difference or difference != 0:
                raise DataError(f"control not proven equal: {row[0]}")
            if not any(name in str(row[4]) for name in source_names):
                raise DataError(f"control source not in input files: {row[4]}")
            metric = str(row[0])
            if metric in metrics:
                raise DataError(f"repeated control metric: {metric}")
            metrics[metric] = {"expected": expected, "actual": actual,
                               "source": str(row[4]), "row": rownum}
        if not metrics:
            raise DataError("control sheet has no measured totals")
        if monthly:
            from monthly import check_workstreams
            run_path, run, verification = monthly
            check_workstreams(run_path, run, verification, metrics, wb)
    return audit_count, metrics


def _verify_against_sources(path, staged, run, metrics):
    """Recompute source and result populations, then bind both to the control."""
    if not _inside(path, Path(run["output"]) / INTERNAL / run["id"]):
        raise DataError("verification file must be in this run's private folder")
    try:
        entries = json.loads(Path(path).read_text(encoding="utf-8"))["checks"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise DataError("verification file needs a checks list") from exc
    if not isinstance(entries, list) or len(entries) != len(metrics):
        raise DataError("one independent source check is required for each control row")
    source_paths = {s["path"] for s in run["sources"]}
    seen = set()
    for check in entries:
        if not isinstance(check, dict) or not all(k in check for k in
                ("metric", "source", "sheet", "value", "where", "result_sheet", "result_value", "result_where")):
            raise DataError("incomplete source/result verification entry")
        metric = str(check["metric"])
        if metric in seen or metric not in metrics:
            raise DataError(f"unknown or repeated verification metric: {metric}")
        seen.add(metric)
        src = str(Path(check["source"]).resolve())
        if src not in source_paths:
            raise DataError(f"verification source is not in this run: {src}")
        if "source_id" in check and not any(
                source.get("id") == check["source_id"] and source["path"] == src
                for source in run["sources"]):
            raise DataError(f"verification source_id differs from source file for {metric}")
        if Path(src).name not in metrics[metric]["source"]:
            raise DataError(f"control source differs from verification source for {metric}")
        if check["result_sheet"] in (AUDIT_SHEET, CONTROL_SHEET):
            raise DataError(f"result selection must use a work sheet for {metric}")
        source_sum, _ = _sum_selection(src, check["sheet"], check["value"],
                                        check["where"], check.get("header_row"),
                                        check.get("decimal", "auto"), metric)
        result_sum, _ = _sum_selection(staged, check["result_sheet"], check["result_value"],
                                        check["result_where"], check.get("result_header_row"),
                                        check.get("result_decimal", "auto"), metric)
        if source_sum != metrics[metric]["expected"] or result_sum != metrics[metric]["actual"]:
            raise DataError(f"source-to-result total differs for {metric}")
    return len(entries)


def _verify_result_structure(path, staged, run):
    """Check declared row coverage and recalculated formula cells."""
    if not _inside(path, Path(run["output"]) / INTERNAL / run["id"]):
        raise DataError("verification file must be in this run's private folder")
    try:
        spec = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise DataError("verification file is not readable JSON") from exc
    row_checks = spec.get("row_checks", [])
    formula_checks = spec.get("formula_checks", [])
    if not isinstance(row_checks, list) or not isinstance(formula_checks, list):
        raise DataError("row_checks and formula_checks must be lists")
    for check in row_checks:
        if (not isinstance(check, dict) or not isinstance(check.get("sheet"), str) or
                not isinstance(check.get("key"), str) or not isinstance(check.get("expected"), int) or
                isinstance(check["expected"], bool) or check["expected"] < 0):
            raise DataError("row check needs sheet, key column and nonnegative expected count")
        count = 0
        for _, _, values in _selected_rows(staged, check["sheet"], [check["key"]],
                                           check.get("where", []), check.get("header_row")):
            if values[0] is not None and str(values[0]).strip():
                count += 1
        if count != check["expected"]:
            raise DataError(f"result row count differs for {check['sheet']}: {count} != {check['expected']}")
    if not formula_checks:
        return
    try:
        import openpyxl
    except ImportError as exc:
        raise DataError("formula checks need openpyxl") from exc
    with closing(openpyxl.load_workbook(staged, read_only=True, data_only=False)) as formulas, closing(
            openpyxl.load_workbook(staged, read_only=True, data_only=True)) as values:
        for check in formula_checks:
            if (not isinstance(check, dict) or not isinstance(check.get("sheet"), str) or
                    not isinstance(check.get("cell"), str) or
                    not re.fullmatch(r"[A-Z]{1,3}[1-9]\d{0,6}", check["cell"].upper())):
                raise DataError("formula check needs sheet and Excel cell")
            sheet, cell = check["sheet"], check["cell"].upper()
            if sheet not in formulas or sheet in (AUDIT_SHEET, CONTROL_SHEET, "fskill close"):
                raise DataError(f"formula check sheet is not a result work sheet: {sheet}")
            expression = formulas[sheet][cell].value
            cached = values[sheet][cell].value
            if not isinstance(expression, str) or not expression.startswith("="):
                raise DataError(f"result formula missing at {sheet}!{cell}")
            if "expected_formula" in check and expression != check["expected_formula"]:
                raise DataError(f"result formula changed at {sheet}!{cell}")
            if cached is None:
                raise DataError(f"result formula has no calculated value at {sheet}!{cell}")
            if "expected_value" in check:
                actual = _number(cached, "auto")
                expected = _number(check["expected_value"], "auto")
                if actual is None or expected is None or actual != expected:
                    raise DataError(f"result formula value differs at {sheet}!{cell}")


def _worksheet_parts(path):
    """Map worksheet titles to OOXML parts for the cheap unchanged-sheet path."""
    spreadsheet = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    office = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    package = "http://schemas.openxmlformats.org/package/2006/relationships"
    try:
        with ZipFile(path) as archive:
            workbook = ET.fromstring(archive.read("xl/workbook.xml"))
            relations = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    except (BadZipFile, KeyError, ET.ParseError) as exc:
        raise DataError(f"cannot inspect workbook sheets: {Path(path).name}") from exc
    targets = {item.get("Id"): item.get("Target") for item in relations.findall(f"{{{package}}}Relationship")
               if item.get("Type", "").endswith("/worksheet")}
    parts = {}
    for sheet in workbook.findall(f"{{{spreadsheet}}}sheets/{{{spreadsheet}}}sheet"):
        target = targets.get(sheet.get(f"{{{office}}}id"))
        if not target:
            raise DataError(f"worksheet relationship missing: {sheet.get('name')}")
        parts[sheet.get("name")] = (target.lstrip("/") if target.startswith("/") else
                                     posixpath.normpath(posixpath.join("xl", target)))
    return parts


def _trim_empty(row):
    values = list(row)
    while values and values[-1] is None:
        values.pop()
    return values


def _verify_copied_source_sheets(staged, sources):
    """A copied source worksheet remains intact; proposals belong on review tabs.

    Totals can agree after detail rows are zeroed and a replacement is added.
    Compare formulas and values at physical cells, streaming only sheets whose
    OOXML differs. This is a review-copy handoff guard, not an accounting match.
    """
    excel_sources = [source for source in sources if Path(source["path"]).suffix.lower() in EXCEL]
    if not excel_sources:
        return 0
    try:
        import openpyxl
    except ImportError as exc:
        raise DataError("copied-sheet verification needs openpyxl") from exc
    result_parts = _worksheet_parts(staged)
    matched = set()
    failures = {}
    with ZipFile(staged) as result_archive, closing(
            openpyxl.load_workbook(staged, read_only=True, data_only=False)) as result_book:
        for source in excel_sources:
            source_parts = _worksheet_parts(source["path"])
            shared = set(source_parts) & set(result_parts) - {AUDIT_SHEET, CONTROL_SHEET, "fskill close"}
            roles = {item["sheet"]: item.get("roles", []) for item in source.get("sheets", [])}
            ordered = sorted(shared, key=lambda title: ("journal" not in roles.get(title, []), title))
            if not ordered:
                continue
            with ZipFile(source["path"]) as source_archive, closing(
                    openpyxl.load_workbook(source["path"], read_only=True, data_only=False)) as source_book:
                for title in ordered:
                    if title in matched:
                        continue
                    try:
                        if source_archive.read(source_parts[title]) == result_archive.read(result_parts[title]):
                            matched.add(title)
                            continue
                    except KeyError as exc:
                        raise DataError(f"worksheet part missing for {title}") from exc
                    left = source_book[title].iter_rows(values_only=True)
                    right = result_book[title].iter_rows(values_only=True)
                    mismatch = None
                    for rownum, (before, after) in enumerate(itertools.zip_longest(left, right, fillvalue=()), 1):
                        original, result = _trim_empty(before), _trim_empty(after)
                        if original == result:
                            continue
                        for colnum, (a, b) in enumerate(itertools.zip_longest(original, result), 1):
                            if a != b or (isinstance(a, bool) != isinstance(b, bool)):
                                from openpyxl.utils import get_column_letter
                                cell = f"{get_column_letter(colnum)}{rownum}"
                                mismatch = cell
                                break
                        if mismatch:
                            break
                    if mismatch:
                        failures.setdefault(title, (source["name"], mismatch))
                    else:
                        matched.add(title)
    for title in failures:
        if title in matched:
            continue
        source_name, cell = failures[title]
        raise DataError(f"copied source sheet changed: {source_name} :: {title}!{cell}; "
                        "keep source rows intact and place proposed journals on a review sheet")
    return len(matched)


def cmd_finish(a):
    run_path, run = _load_run(a.run)
    _sources_unchanged(run)
    out = Path(run["output"])
    staged = Path(a.result).resolve()
    if not staged.is_file() or staged.suffix.lower() not in EXCEL:
        raise DataError("result must be an existing .xlsx or .xlsm workbook")
    if not _inside(staged, run_path.parent):
        raise DataError("stage the result inside this run's private work folder")
    monthly_trace = []
    check_run = run
    if run.get("monthly"):
        from monthly import _active, check_ready_for_handoff, trace_files
        check_ready_for_handoff(run_path, run, staged, a.verify)
        check_run = {**run, "sources": _active(run)}
        monthly_trace = trace_files(run_path, run, a.verify)
    monthly = (run_path, run, a.verify) if run.get("monthly") else None
    audit_count, metrics = _verify_workbook(staged, check_run["sources"], monthly)
    _verify_against_sources(a.verify, staged, check_run, metrics)
    _verify_result_structure(a.verify, staged, check_run)
    copied_sheets = _verify_copied_source_sheets(staged, check_run["sources"])
    backup = out / "backup"
    final = out / ("HASIL-FSKILL" + staged.suffix.lower())
    temporary = out / (".publishing" + staged.suffix.lower())
    for own in (final, temporary):
        if own.is_symlink():
            raise DataError(f"publication path is a link: {own.name}")
        if own.exists() and (not own.is_file() or digest(own) != digest(staged)):
            raise DataError(f"existing publication differs from this run: {own.name}")
    outside = [p.name for p in out.iterdir() if p.name not in
               (INTERNAL, "backup", final.name, temporary.name)]
    if outside:
        raise DataError("output folder already has files; move them aside before finishing: " + ", ".join(outside[:5]))
    if backup.is_symlink() or (backup.exists() and any(p.is_symlink() for p in backup.rglob("*"))):
        raise DataError("backup contains a link; choose a fresh output folder")
    if backup.exists() and any(backup.iterdir()):
        expected = {str((backup / (Path(s["backup_relative"]) if "backup_relative" in s else
                                   Path(s["path"]).relative_to(Path(run["input"])))).resolve()): s["sha256"]
                    for s in run["sources"]}
        expected.update({str((backup / rel).resolve()): digest(src) for src, rel in monthly_trace})
        existing = {str(p.resolve()): digest(p) for p in backup.rglob("*") if p.is_file()}
        if any(path not in expected or value != expected[path] for path, value in existing.items()):
            raise DataError("backup contains files not matching this run; choose a fresh output folder")
    backup.mkdir(exist_ok=True)
    try:
        for source in run["sources"]:
            src = Path(source["path"])
            rel = (Path(source["backup_relative"]) if "backup_relative" in source else
                   src.relative_to(Path(run["input"])))
            if rel.is_absolute() or ".." in rel.parts or not _inside(backup / rel, backup):
                raise DataError("backup source path escapes the backup folder")
            dest = backup / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
            if digest(dest) != source["sha256"]:
                raise DataError(f"backup verification failed: {rel}")
        for src, rel in monthly_trace:
            dest = backup / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
            if digest(dest) != digest(src):
                raise DataError(f"month trace backup verification failed: {rel}")
        shutil.copy2(staged, temporary)
        if digest(temporary) != digest(staged):
            raise DataError("result copy verification failed")
        os.replace(temporary, final)
        if digest(final) != digest(staged):
            raise DataError("published result verification failed")
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    if final.is_file() and _inside(run_path.parent, out / INTERNAL) and run_path.parent.name == run["id"]:
        shutil.rmtree(run_path.parent)
        if not any((out / INTERNAL).iterdir()):
            (out / INTERNAL).rmdir()
    print(f"Ready for review: {final}. {audit_count} audit row(s), {len(metrics)} source-tied control(s), "
          f"{len(run['sources'])} verified source backup(s), {copied_sheets} copied source sheet(s) unchanged. "
          "Private work removed.")
    return 0
