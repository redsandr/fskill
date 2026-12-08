"""Read-only many-to-one bank candidates from declared journal detail groups."""

import json
import re
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from readers import DataError
from workflow import _load_run, _number, _selected_rows, _sources_unchanged


def _key(value, pattern):
    raw = str(value).strip() if value is not None else ""
    if not raw:
        return ""
    if pattern is None:
        return re.sub(r"\s+", " ", raw).strip().lower()
    match = pattern.search(raw)
    return match.group(1).strip() if match else ""


def _source(run, spec):
    path, sheet = spec.rsplit("::", 1) if "::" in spec else (spec, None)
    resolved = str(Path(path).resolve())
    source = next((item for item in run["sources"] if item["path"] == resolved), None)
    if source is None:
        raise DataError(f"source is not in this run: {Path(path).name}")
    return source, sheet


def _rows(source, sheet, columns, where, header_row):
    return _selected_rows(source["path"], sheet, columns, where, header_row)


def cmd_group_candidates(a):
    """Calculate declared group sums; never mark a bank movement as posted."""
    run_path, run = _load_run(a.run)
    _sources_unchanged(run)
    bank_source, bank_sheet = _source(run, a.bank)
    journal_source, journal_sheet = _source(run, a.journal)
    if bank_source["path"] == journal_source["path"] and bank_sheet == journal_sheet:
        raise DataError("choose distinct bank and journal populations")
    if a.min_lines < 2:
        raise DataError("group candidates need at least two detail lines")
    try:
        bank_pattern = re.compile(a.bank_key_regex) if a.bank_key_regex else None
        journal_pattern = re.compile(a.journal_key_regex) if a.journal_key_regex else None
    except re.error as exc:
        raise DataError("key regex is invalid") from exc
    for pattern in (bank_pattern, journal_pattern):
        if pattern is not None and pattern.groups != 1:
            raise DataError("each key regex needs exactly one capture group")

    bank_columns = [a.bank_key, a.bank_value] + ([a.bank_date] if a.bank_date else [])
    bank_rows = []
    bank_by_key = defaultdict(list)
    unreadable_bank = []
    for sheet, rownum, values in _rows(bank_source, bank_sheet, bank_columns,
                                       a.bank_where, a.bank_header_row):
        raw_amount = values[1]
        if raw_amount is None or str(raw_amount).strip() == "":
            continue  # A bank credit may have no debit in the selected column.
        amount = _number(raw_amount, a.decimal)
        key = _key(values[0], bank_pattern)
        if amount == 0:
            continue  # Statement credit or a zero placeholder, not a debit.
        if amount is None or amount < 0 or not key:
            unreadable_bank.append({"row": rownum, "reason": "invalid_key_or_debit"})
            continue
        item = {"row": rownum, "key": key, "amount": str(amount),
                "date": str(values[2]) if a.bank_date and values[2] is not None else ""}
        bank_rows.append(item)
        bank_by_key[(key, amount)].append(item)

    journal_columns = [a.journal_key, a.journal_value, a.journal_total] + (
        [a.journal_date] if a.journal_date else [])
    groups = []
    unmarked = []
    adjacent = []
    current = None
    completed = None

    def finish_group():
        nonlocal current
        if current is not None:
            groups.append(current)
        current = None

    for sheet, rownum, values in _rows(journal_source, journal_sheet, journal_columns,
                                       a.journal_where, a.journal_header_row):
        raw_detail, raw_total = values[1], values[2]
        if raw_detail in (None, "") and raw_total in (None, ""):
            continue
        key = _key(values[0], journal_pattern)
        date = str(values[3]) if a.journal_date and values[3] is not None else ""
        detail = _number(raw_detail, a.decimal)
        marker = _number(raw_total, a.decimal) if raw_total not in (None, "") else None
        if raw_total not in (None, ""):
            finish_group()
            completed = None
            current = {"rows": [], "key": key, "date": date, "declared": str(marker) if marker is not None else None,
                       "sum": Decimal(0), "problems": []}
            if marker is None or marker <= 0:
                current["problems"].append("invalid_group_total")
        elif current is None or rownum != current["rows"][-1]["row"] + 1 or key != current["key"]:
            finish_group()
            if raw_detail not in (None, ""):
                unmarked.append(rownum)
                if (completed is not None and rownum == completed["end"] + 1
                        and key == completed["key"] and date == completed["date"]):
                    completed["end"] = rownum
                    completed["rows"].append({"row": rownum, "amount": str(detail) if detail is not None else None})
                else:
                    completed = None
            continue
        if not key:
            current["problems"].append("missing_key")
        if detail is None or detail <= 0:
            current["problems"].append("invalid_detail_amount")
        if a.journal_date and date != current["date"]:
            current["problems"].append("mixed_journal_dates")
        current["rows"].append({"row": rownum, "amount": str(detail) if detail is not None else None})
        if detail is not None:
            current["sum"] += detail
        if (current["declared"] is not None and not current["problems"]
                and current["sum"] == Decimal(current["declared"])):
            completed = {"key": key, "date": date, "end": rownum, "start": current["rows"][0]["row"],
                         "rows": []}
            adjacent.append(completed)
            finish_group()
    finish_group()

    adjacent_starts = {item["start"] for item in adjacent if item["rows"]}
    eligible = defaultdict(list)
    opened = []
    for group in groups:
        group["sum"] = str(group["sum"])
        if len(group["rows"]) < a.min_lines:
            continue  # Single entries go through workflow-match.
        declared = Decimal(group["declared"]) if group["declared"] is not None else None
        if Decimal(group["sum"]) != declared:
            group["problems"].append("detail_sum_differs_from_declared_total")
        if group["rows"][0]["row"] in adjacent_starts:
            group["problems"].append("unmarked_detail_adjacent_to_completed_group")
        if group["problems"]:
            opened.append({**group, "reason": ",".join(sorted(set(group["problems"])))})
        else:
            eligible[(group["key"], declared)].append(group)

    opened.extend({"rows": item["rows"], "after_group_start": item["start"],
                   "reason": "unmarked_detail_adjacent_to_completed_group"}
                  for item in adjacent if item["rows"])

    candidates = []
    for (key, total), same_groups in eligible.items():
        banks = bank_by_key.get((key, total), [])
        if len(same_groups) != 1 or len(banks) != 1:
            reason = "multiple_candidates" if same_groups and banks else "no_unique_bank_total"
            opened.extend({**group, "reason": reason,
                           "bank_rows": [bank["row"] for bank in banks]} for group in same_groups)
            continue
        group, bank = same_groups[0], banks[0]
        candidates.append({"bank_row": bank["row"], "journal_rows": group["rows"],
                           "key": key, "bank_amount": str(total), "declared_total": group["declared"],
                           "detail_sum": group["sum"], "bank_date": bank["date"],
                           "journal_date": group["date"],
                           "status": "candidate_needs_identity_evidence"})

    result = {"bank": {"file": bank_source["path"], "sheet": bank_sheet, "sha256": bank_source["sha256"]},
              "journal": {"file": journal_source["path"], "sheet": journal_sheet,
                          "sha256": journal_source["sha256"]},
              "method": "declared group total and exact key/amount; transaction identity is not proven",
              "bank_rows_scanned": len(bank_rows), "groups_scanned": len(groups),
              "candidates": candidates, "open": opened,
              "unreadable_bank": unreadable_bank, "unmarked_journal_rows": unmarked}
    target = run_path.parent / f"group-candidates-{len(run.get('group_checks', [])) + 1}.json"
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    run.setdefault("group_checks", []).append(target.name)
    run_path.write_text(json.dumps(run, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Group candidates for staff: {len(candidates)}; open groups: {len(opened)}; "
          f"unreadable bank rows: {len(unreadable_bank)}. Detail: {target}")
    for item in opened[:5]:
        print(f"  {item['reason']}: journal rows {[part['row'] for part in item['rows']]}")
    return 1 if candidates or opened or unreadable_bank else 0
