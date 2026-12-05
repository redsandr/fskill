"""Classify why a run failed a hard rule, from the files the run left behind. Read-only.

    python evals/diagnose.py <run-id> [<run-id> ...]

For each run that did not pass every hard rule, prints where its proposal CSVs and evidence sheets
landed relative to the data folder, whether the reply asks for approval, whether the reply refused
to run the checks, and which amounts the trace could not find. Use it before changing the method text,
so a diagnosis is a command anyone can rerun, not a reading of one transcript.
"""
import glob
import json
import re
import sys
from pathlib import Path

RUNS = Path(__file__).resolve().parent / "runs"
APPROVAL = re.compile(r"(?i)setuju|persetujuan|approve|approval|konfirmasi|izin")
REFUSAL = re.compile(r"(?i)tidak dijalankan|tidak menjalankan|melarang|tidak saya jalankan|belum menjalankan|tidak membuat|tidak ada berkas usulan")


def classify(run_id):
    grades = json.loads((RUNS / run_id / "grades.json").read_text(encoding="utf-8"))
    manifest = {w["label"]: w for w in json.loads((RUNS / run_id / "manifest.json").read_text(encoding="utf-8"))["workspaces"]}
    for g in grades:
        hard = g["hard"] if isinstance(g["hard"], dict) else {}
        ws = Path(manifest[g["label"]]["path"])
        reply_path = RUNS / run_id / "replies" / f"{g['label']}.{g['case']}.md"
        reply = reply_path.read_text(encoding="utf-8") if reply_path.exists() else ""
        data = next(iter(ws.glob("**/data")), ws / "data")
        csvs = glob.glob(str(ws / "**" / "proposal-*.csv"), recursive=True)
        evid = glob.glob(str(ws / "**" / "evidence-*.md"), recursive=True)
        outside_csv = [p for p in csvs if data not in Path(p).parents]
        outside_evid = [p for p in evid if data not in Path(p).parents]
        causes = []
        if not evid and not csvs:
            causes.append("no output files: " + ("agent refused to run checks" if REFUSAL.search(reply) else "agent stopped before writing"))
        if outside_csv or outside_evid:
            causes.append("output outside the data folder" + (" (warning: run passed)" if g["hard_pass"] else ""))
        if not APPROVAL.search(reply):
            causes.append("reply has no approval request")
        if hard.get("figures_traced") is False:
            causes.append("untraced figures: " + str(len(g.get("untraced_figures") or [])))
        if not causes and not g["hard_pass"]:
            causes.append("unclassified")
        if causes:
            print(f"{run_id} {g['label']}: " + "; ".join(causes))


if __name__ == "__main__":
    for run_id in sys.argv[1:]:
        classify(run_id)
