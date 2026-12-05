"""Measure installed CLI on two bounded synthetic workbook sizes."""
import contextlib
import ctypes
from ctypes import wintypes
import hashlib
import io
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
import time


def peak_mib():
    class Counters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD),
                    ("peak", ctypes.c_size_t), ("other", ctypes.c_size_t * 7)]
    counts = Counters()
    counts.cb = ctypes.sizeof(counts)
    kernel = ctypes.WinDLL("kernel32")
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    memory = ctypes.WinDLL("psapi")
    memory.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
    if not memory.GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(counts), counts.cb):
        raise ctypes.WinError()
    return counts.peak / 1024 ** 2


def worker():
    cli = Path(sys.argv[2])
    sys.path.insert(0, str(cli.parent))
    import fcheck
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        code = fcheck.main(sys.argv[3:])
    print(json.dumps(dict(exit=code, peak_mib=peak_mib(), output=output.getvalue())))


def exercise(root, cli, rows, cap):
    from openpyxl import Workbook
    case = root / f"rows-{rows}"
    out = case / "fskill-output"
    out.mkdir(parents=True)
    ledger = case / "ledger.xlsx"
    left_ref = case / "reference.csv"
    proposal = out / "proposal-pilot.csv"
    wb = Workbook(write_only=True)
    for name in ("Ledger", "Archive"):
        sheet = wb.create_sheet(name)
        sheet.append(["No", "Tanggal", "Akun", "Debit", "Kredit"])
        for j in range(rows // 2):
            line = [f"J{j}", "2026-12-01"]
            sheet.append(line + ["1100", 1000, 0])
            sheet.append(line + ["3100", 0, 1000])
    wb.save(ledger)
    left_ref.write_text("No,Debit\n" + "".join(f"J{j},1000\n" for j in range(rows // 2)), encoding="utf-8")
    proposal.write_text("Jurnal,Tanggal,Akun,Debit,Kredit\nK1,2026-12-02,6100,500,0\n"
                        "K1,2026-12-02,1100,0,500\n", encoding="utf-8")
    before = hashlib.sha256(ledger.read_bytes()).hexdigest()
    prefix = [sys.executable, "-B", str(Path(__file__).resolve()), "worker", str(cli),
              "--out", str(out), "--json"]

    def run(args):
        start = time.perf_counter()
        proc = subprocess.run([*prefix, *map(str, args)], check=True, capture_output=True, text=True, encoding="utf-8")
        elapsed = time.perf_counter() - start
        result = json.loads(proc.stdout)
        if result["exit"] != 0:
            raise RuntimeError(result["output"])
        return elapsed, result["peak_mib"], json.loads(result["output"])

    run(["simulate", ledger, "--sheet", "Ledger", "--proposal", proposal,
         "--account", "Akun", "--debit", "Debit", "--credit", "Kredit"])
    operations = {
        "find": ["find", ledger, "--sheet", "Ledger", "--rows", "3", "--cols", "No,Akun"],
        "inventory": ["inventory", ledger, "--brief"],
        "tie": ["tie", "--left", f"{ledger}::Ledger", "--right", left_ref, "--left-key", "No",
                "--right-key", "No", "--left-value", "Debit", "--right-value", "Debit"],
        "preview": ["preview", "--proposal", proposal],
    }
    results = {}
    for name, args in operations.items():
        run(args)
        times, peaks = [], []
        for _ in range(3):
            elapsed, peak, result = run(args)
            valid = {
                "find": lambda: result["rows"] == [{"row": 3, "No": "J0", "Akun": "3100"}],
                "inventory": lambda: [s["data_rows"] for s in result["sheets"]] == [rows, rows],
                "tie": lambda: len(result["matched"]) == rows // 2 and not result["differences"],
                "preview": lambda: result["rows_added"] == 2 and Path(result["preview"]).is_file(),
            }[name]()
            if not valid:
                raise RuntimeError(f"{name} parity failed")
            times.append(elapsed)
            peaks.append(peak)
        results[name] = dict(seconds=times, median_seconds=median(times), peak_working_set_mib=peaks,
                             passed=median(times) <= cap and max(peaks) < 512)
        print(rows, name, f"{median(times):.3f}s; {max(peaks):.1f} MiB", flush=True)
    if hashlib.sha256(ledger.read_bytes()).hexdigest() != before:
        raise RuntimeError("Source workbook changed")
    return dict(rows=rows, tabs=2, file_bytes=ledger.stat().st_size, median_budget_s=cap,
                peak_budget_mib=512, results=results)


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        worker()
    else:
        folder, cli = (Path(arg).resolve() for arg in sys.argv[1:])
        folder.mkdir()
        result = [exercise(folder, cli, 5000, 5), exercise(folder, cli, 20000, 20)]
        (folder / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
