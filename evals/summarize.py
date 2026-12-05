"""Summarise every graded run set in evals/runs into one table. Read-only; prints Markdown.

    python evals/summarize.py
"""
import json
from pathlib import Path

RUNS = Path(__file__).resolve().parent / "runs"
SETS = [
    ("maret-k-c1-20261204", "Maret, kandidat 1 (teks 1.3.0)", "Haiku"),
    ("maret-k-c2-20261204", "Maret, kandidat 2 (langkah 5 dipulihkan)", "Haiku"),
    ("maret-k-c3-20261204", "Maret, kandidat 3 (teks final)", "Haiku"),
    ("maret-k-c3b-20261204", "Maret, kandidat 3 (set kedua)", "Haiku"),
    ("maret-k-ctrl-20261204", "Maret, kontrol tanpa skill (xlsx)", "Haiku"),
    ("maret-ctrl-csv-20261205", "Maret, kontrol tanpa skill (CSV)", "Haiku"),
    ("maret-skill-csv-20261205", "Maret, skill dengan CSV saja (format sama dengan kontrol)", "Haiku"),
    ("maret-fix2-20261204", "Maret, teks eksperimen (dicabut)", "Haiku"),
    ("maret-opus-20261204", "Maret, kandidat 3 (3 run)", "Opus"),
    ("otros-tiga-kasus-20261205", "Tiga kasus lain (bank, gaji, cocok-Mei)", "Haiku"),
    ("bank-opus-20261205", "Kasus bank", "Opus"),
]


def row(name, model, run):
    grades = json.loads((RUNS / run / "grades.json").read_text(encoding="utf-8"))
    n = len(grades)
    hard = sum(1 for g in grades if g["hard_pass"])
    facts = sum(sum(1 for f in g["facts"] if f) for g in grades)
    facts_total = sum(len(g["facts"]) for g in grades)
    false = sum(len(g.get("false_findings") or []) for g in grades)
    proposal = sum(1 for g in grades if (g["hard"] if isinstance(g["hard"], dict) else {}).get("proposal_proven"))
    return (f"| {name} | {model} | {n} | {hard}/{n} ({100*hard//n}%) | {facts}/{facts_total} ({100*facts//facts_total}%) "
            f"| {proposal}/{n} | {false} |")


print("| Set | Model | Run | Aturan keras lulus | Fakta ditemukan | Usulan terbukti | Temuan palsu |")
print("|---|---|---|---|---|---|---|")
for run, name, model in SETS:
    if (RUNS / run / "grades.json").exists():
        print(row(name, model, run))
    else:
        print(f"| {name} | {model} | - | belum digrade | - | - | - |")
