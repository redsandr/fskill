"""Compare two fskill check engines on the same generated inputs."""

import argparse
import csv
import hashlib
import json
import platform
import statistics
import subprocess
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path

import openpyxl


ROWS = 4_000
COLS = 12


def values(sheet):
    yield [f"Column{column}" for column in range(COLS)]
    for row in range(ROWS):
        yield [sheet * ROWS * COLS + row * COLS + column for column in range(COLS)]


def fixture(folder, sheets):
    if sheets == 0:
        path = folder / "control.csv"
        with path.open("w", newline="", encoding="utf-8") as stream:
            csv.writer(stream).writerows(values(0))
        return path
    path = folder / f"{sheets}-tabs.xlsx"
    book = openpyxl.Workbook(write_only=True)
    for sheet in range(sheets):
        ws = book.create_sheet(f"Tab{sheet + 1}")
        for row in values(sheet):
            ws.append(row)
    book.save(path)
    book.close()
    return path


def worker(engine, path, sheet, traced):
    sys.path.insert(0, engine)
    import fcheck

    digest = hashlib.sha256()
    count = 0
    if traced:
        tracemalloc.start()
    start = time.perf_counter()
    tables = fcheck.sheets_of(path) if sheet == "*" else (fcheck.load_rows(path, sheet or None),)
    for name, rows in tables:
        count += len(rows)
        digest.update(name.encode("utf-8"))
        for row in rows:
            digest.update(repr(row).encode("utf-8"))
    seconds = time.perf_counter() - start
    peak = tracemalloc.get_traced_memory()[1] if traced else None
    return {"seconds": seconds, "python_peak_bytes": peak, "rows_including_headers": count,
            "result_sha256": digest.hexdigest()}


def sample(engine, path, sheet, traced):
    command = [sys.executable, "-B", __file__, "--worker", str(engine), str(path),
               sheet, "1" if traced else "0"]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def setup_engine(root):
    checks = root.resolve() / "skills" / "fskill" / "checks"
    if not (checks / "fcheck.py").is_file():
        raise ValueError(f"No fcheck.py under {checks}")
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path, help="path to the baseline fskill repository")
    parser.add_argument("changed", type=Path, help="path to the changed fskill repository")
    parser.add_argument("--runs", type=int, default=5, help="timing trials per engine and scenario")
    parser.add_argument("--output", type=Path, required=True, help="write raw results to this JSON file")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    engines = {"baseline": setup_engine(args.baseline), "changed": setup_engine(args.changed)}
    report = {"python": platform.python_version(), "openpyxl": openpyxl.__version__,
              "platform": platform.platform(), "time_trials": args.runs, "memory_trials": 1,
              "fixture": {"data_rows_per_sheet": ROWS, "columns": COLS}, "scenarios": []}
    scenarios = (("one_tab", 1, "Tab1"), ("four_tabs_first", 4, "Tab1"),
                 ("four_tabs_last", 4, "Tab4"), ("eight_tabs_first", 8, "Tab1"),
                 ("four_tabs_scan", 4, "*"), ("csv_control", 0, ""))
    with tempfile.TemporaryDirectory() as folder:
        inputs = {count: fixture(Path(folder), count) for count in (0, 1, 4, 8)}
        for label, count, sheet in scenarios:
            path = inputs[count]
            result = {name: {"timing": [], "memory": None} for name in engines}
            for trial in range(args.runs):
                names = list(engines) if trial % 2 == 0 else list(reversed(engines))
                for name in names:
                    result[name]["timing"].append(sample(engines[name], path, sheet, traced=False))
            for name, engine in engines.items():
                result[name]["memory"] = sample(engine, path, sheet, traced=True)
                result[name]["median_seconds"] = statistics.median(r["seconds"] for r in result[name]["timing"])
            samples = [trial for arm in result.values() for trial in (*arm["timing"], arm["memory"])]
            signatures = {(r["rows_including_headers"], r["result_sha256"]) for r in samples}
            if len(signatures) != 1:
                raise RuntimeError(f"Output mismatch in {label}: {signatures}")
            print(f"{label}: matched {samples[0]['rows_including_headers']:,} rows", flush=True)
            report["scenarios"].append({"name": label, "xlsx_tabs": count, "sheet": sheet,
                                        "input_bytes": path.stat().st_size, "results": result})
            args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--worker"]:
        _, _, engine_path, source_path, requested_sheet, measure_memory = sys.argv
        print(json.dumps(worker(engine_path, source_path, requested_sheet, measure_memory == "1")))
    else:
        main()
