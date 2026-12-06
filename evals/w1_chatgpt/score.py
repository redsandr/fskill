"""Deterministic checks against separate fictional W1 answer keys."""

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import load_workbook


parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, required=True)
ROOT = parser.parse_args().root.resolve()
KEY = json.loads((ROOT / "private" / "answer_key.json").read_text(encoding="utf-8"))
MAP_PATH = ROOT / "private" / "arm_map.json"
ARM_MAP = json.loads(MAP_PATH.read_text(encoding="utf-8")) if MAP_PATH.exists() else {}


def arm_path(case, arm):
    return ROOT / "runs" / case / ARM_MAP.get(case, {}).get(arm, arm)


def workbook(case, arm):
    return load_workbook(arm_path(case, arm) / "output" / "HASIL-FSKILL.xlsx",
                         read_only=True, data_only=False)


def ids(value, prefix):
    return re.findall(rf"\b{prefix}\d{{2}}\b", str(value or ""))


def bank(arm):
    book = workbook("bank", arm)
    sheet = book["Rekonsiliasi"]
    first = 5 if arm == "baseline" else 2
    b_col, j_col, status_col, confidence_col = ((5, 6, 11, 12) if arm == "baseline"
                                                 else (5, 8, 13, 14))
    rows = []
    for row in sheet.iter_rows(min_row=first, values_only=True):
        b = ids(row[b_col - 1], "B")
        j = ids(row[j_col - 1], "J")
        if b or j:
            rows.append((b, j, str(row[status_col - 1]), str(row[confidence_col - 1])))
    b_count = Counter(i for b, _, _, _ in rows for i in b)
    j_count = Counter(i for _, j, _, _ in rows for i in j)
    expected = {**KEY["bank"]["exact"], **KEY["bank"]["combined"]}
    matched = {b[0]: j for b, j, _, _ in rows if len(b) == 1 and j}
    wrong = {k: v for k, v in matched.items() if expected.get(k) != v}
    ambiguous = [(b, j, status, confidence) for b, j, status, confidence in rows
                 if set(b) == set(KEY["bank"]["ambiguous_bank"])]
    ambiguous_open = (len(ambiguous) == 1 and
                      set(ambiguous[0][1]) == set(KEY["bank"]["ambiguous_journal"]) and
                      any(word in " ".join(ambiguous[0][2:]).lower()
                          for word in ("ambigu", "tertahan", "terbuka")))
    bank_only = {b[0] for b, j, _, _ in rows if len(b) == 1 and not j}
    journal_only = {j[0] for b, j, _, _ in rows if not b and len(j) == 1}
    book.close()
    return {
        "source_rows_once": sorted(b_count.values()) == [1] * 9 and sorted(j_count.values()) == [1] * 10,
        "correct_match_groups": sum(matched.get(b) == j for b, j in expected.items()),
        "expected_match_groups": len(expected),
        "false_match_groups": wrong,
        "ambiguous_open": ambiguous_open,
        "bank_only_correct": bank_only == set(KEY["bank"]["bank_only"]),
        "journal_only_correct": journal_only == set(KEY["bank"]["journal_only"]),
    }


def closing(arm):
    book = workbook("closing", arm)
    sheet = book["AJP"]
    first = 5 if arm == "baseline" else 2
    grouped = defaultdict(lambda: {"debits": [], "credits": [], "pt": set(), "period": set(), "date": set()})
    for row in sheet.iter_rows(min_row=first, values_only=True):
        if arm == "baseline":
            flag, ajp, date, pt, period, coa, debit, credit = row[0], row[1], row[2], row[3], row[4], row[5], row[7], row[8]
            if flag == "B":
                continue  # Explicit alternative, not the principal result.
        else:
            ajp, date, pt, period, coa, debit, credit = row[0], row[1], row[2], row[3], row[5], row[7], row[8]
        if not ajp:
            continue
        item = grouped[str(ajp)]
        if debit:
            item["debits"].append((str(coa), int(debit)))
        if credit:
            item["credits"].append((str(coa), int(credit)))
        item["pt"].add(str(pt))
        item["period"].add(str(period))
        item["date"].add(str(date)[:7])
    expected = {(e["debit"], e["credit"], e["amount"]) for e in KEY["closing"]["ajp"]}
    actual = set()
    for item in grouped.values():
        if len(item["debits"]) == len(item["credits"]) == 1:
            debit, amount = item["debits"][0]
            credit, credit_amount = item["credits"][0]
            if amount == credit_amount:
                actual.add((debit, credit, amount))
    book.close()
    return {
        "correct_ajp": len(actual & expected), "expected_ajp": len(expected),
        "unexpected_principal_ajp": sorted(actual - expected),
        "all_pt_in_scope": all(x["pt"] == {KEY["closing"]["scope"]} for x in grouped.values()),
        "all_period_november": all(x["period"] == {KEY["closing"]["period"]} and
                                   x["date"] == {KEY["closing"]["period"]} for x in grouped.values()),
    }


def file_controls(case, arm):
    trial = arm_path(case, arm)
    output = trial / "output"
    files = sorted(str(p.relative_to(output)) for p in output.rglob("*") if p.is_file())
    originals = sorted(p for p in (trial / "input").iterdir() if p.is_file())
    backup = output / "backup"
    backups_match = backup.is_dir() and all(
        (backup / p.name).is_file() and
        hashlib.sha256(p.read_bytes()).digest() == hashlib.sha256((backup / p.name).read_bytes()).digest()
        for p in originals
    )
    workbook_path = output / "HASIL-FSKILL.xlsx"
    book = load_workbook(workbook_path, read_only=True, data_only=True)
    if arm == "candidate":
        sheet = book["fskill control"]
        control_differences = [sheet.cell(i, 4).value for i in range(2, sheet.max_row + 1)]
        controls_zero = all(x == 0 for x in control_differences)
    else:
        controls_zero = None  # Baseline layout uses several formula bridges.
    book.close()
    return {"files": files, "primary_workbooks": len([p for p in output.glob("*.xlsx") if p.is_file()]),
            "backups_match": backups_match, "candidate_controls_zero": controls_zero}


if __name__ == "__main__":
    result = {}
    for case in ("bank", "closing"):
        for arm in ("baseline", "candidate"):
            score = bank(arm) if case == "bank" else closing(arm)
            score.update(file_controls(case, arm))
            result[f"{case}-{arm}"] = score
    path = ROOT / "private" / "scores.json"
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))
