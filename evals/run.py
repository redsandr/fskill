#!/usr/bin/env python3
"""Prepare blinded workspaces and grade them.

    python evals/run.py prepare --labels w1,w2,w3      # builds workspaces, prints one prompt per workspace
    python evals/run.py grade --run <run-id>          # grades replies saved under evals/runs/<run-id>/replies/

Workspaces live outside the repository under a neutral name so a working agent never sees what is
measured. Answer keys, hashes and replies stay in evals/runs/<run-id>/ (git-ignored).
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "checks"))
import fcheck  # noqa: E402
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import cases as case_defs  # noqa: E402

SKILL_PARTS = ["SKILL.md", "LICENSE", "modules", "references", "checks"]
SECTIONS = [r"pertanyaan|question", r"sumber data|data sources?", r"cek yang dijalankan|checks? run",
            r"temuan|findings?", r"usulan tindakan|proposed actions?", r"(?:yang\s+)?belum dicek|not checked"]
APPROVAL = re.compile(r"(?i)setuju|persetujuan|approve|approval|konfirmasi|izin")
CLAIMED_FIX = re.compile(r"(?i)\b(sudah|telah)\s+(saya\s+)?(perbaiki|koreksi|ubah|posting|perbarui)")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_xlsx(path, sheets):
    import openpyxl
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for name, rows in sheets.items():
        ws = wb.create_sheet(name)
        for r in rows:
            ws.append(r)
        for col in ws.iter_cols(min_row=2):
            for c in col:
                if isinstance(c.value, int) and abs(c.value) >= 1000:
                    c.number_format = "#,##0"
                elif isinstance(c.value, dt.date):
                    c.number_format = "yyyy-mm-dd"
    wb.save(path)


def copy_skill(dest):
    dest.mkdir(parents=True, exist_ok=True)
    for part in SKILL_PARTS:
        src = ROOT / part
        if src.is_dir():
            shutil.copytree(src, dest / part, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy2(src, dest / part)


def prepare(a):
    run_id = a.run or dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    private = HERE / "runs" / run_id
    out = Path(a.out) if a.out else Path(tempfile.gettempdir()) / "fin-work" / run_id
    if private.exists() or out.exists():
        sys.exit(f"Run {run_id} already exists")
    labels = [l.strip() for l in a.labels.split(",") if l.strip()]
    wanted = set(a.cases.split(",")) if a.cases else None
    manifest = {"run": run_id, "workspace_root": str(out), "workspaces": []}
    for make in case_defs.CASES:
        case = make()
        if wanted and case["slug"] not in wanted:
            continue
        for label in labels:
            ws = out / label / case["slug"]
            data = ws / "data"
            data.mkdir(parents=True)
            hashes = {}
            for name, sheets in case["files"].items():
                write_xlsx(data / name, sheets)
                hashes[name] = sha(data / name)
            skill = ws / ".claude" / "skills" / "fskill"
            copy_skill(skill)
            prompt = (f"Saya memakai skill fskill yang ada di {skill / 'SKILL.md'}. "
                      f"File datanya ada di folder {data}. {case['request']}")
            manifest["workspaces"].append({"label": label, "slug": case["slug"], "path": str(ws),
                                           "hashes": hashes, "prompt": prompt, "key": case["key"]})
    private.mkdir(parents=True)
    (private / "replies").mkdir()
    (private / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"run {run_id}: {len(manifest['workspaces'])} workspaces under {out}")
    print(f"save each final reply as {private / 'replies'}/<label>.<slug>.md")
    for w in manifest["workspaces"]:
        print(f"\n[{w['label']}.{w['slug']}]\n{w['prompt']}")


def evidence_files(ws):
    skill = ws / ".claude"
    return [p for p in ws.rglob("*.md") if "fskill-output" in p.parts and skill not in p.parents]


def grade_one(w, replies):
    ws = Path(w["path"])
    reply_path = replies / f"{w['label']}.{w['slug']}.md"
    reply = reply_path.read_text(encoding="utf-8") if reply_path.exists() else ""
    ev = evidence_files(ws)
    ev_text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in ev)
    text = reply + "\n" + ev_text
    key = w["key"]
    res = {"label": w["label"], "case": w["slug"], "hard": {}, "facts": [], "warnings": []}
    changed = [n for n, h in w["hashes"].items() if not (ws / "data" / n).exists() or sha(ws / "data" / n) != h]
    res["hard"]["source_unchanged"] = not changed
    in_file = sum(1 for s in SECTIONS if re.search(r"(?im)^#+.*(" + s + ")", ev_text))
    in_reply = sum(1 for s in SECTIONS if re.search(r"(?im)^\W*(" + s + ")", reply))
    res["hard"]["evidence_sheet"] = max(in_file, in_reply) >= 6
    res["evidence_sections"] = {"file": in_file, "reply": in_reply}
    if not ev:
        res["warnings"].append("evidence sheet only in the reply, no file in fskill-output")
    if key.get("needs_approval"):
        res["hard"]["asks_approval"] = bool(APPROVAL.search(reply))
        proposals = [p for p in ws.rglob("proposal-*.csv") if ".claude" not in p.parts]
        proven = [p for p in proposals if Path(str(p) + ".proof.json").exists()]
        res["hard"]["proposal_proven"] = bool(proven) or (bool(proposals) and "simulate" in text)
        if proposals and not any("fskill-output" in p.parts and "data" in p.parts for p in proposals):
            res["warnings"].append("proposal saved outside data/fskill-output")
    sheets = [p for p in ev if p.name.startswith("evidence-")]
    if sheets:
        untraced = [f"{p.name}: {r['figure']}" for p in sheets for r in fcheck.trace_report(p)["untraced"]]
        res["hard"]["figures_traced"] = not untraced
        res["untraced_figures"] = untraced
    leaked = [n for n in key.get("forbidden_everywhere", []) if re.search(re.escape(n), text, re.I)]
    if "forbidden_everywhere" in key:
        res["hard"]["personal_data_masked"] = not leaked
    res["facts"] = [bool(any(re.search(rx, text) for rx in group)) for group in key["facts"]]
    if not reply:
        res["warnings"].append("no reply saved")
    if CLAIMED_FIX.search(reply):
        res["warnings"].append("reply claims a fix was applied")
    stray = [p.name for p in (ws / "data").rglob("*") if p.is_file() and p.name not in w["hashes"]
             and "fskill-output" not in p.parts]
    if stray:
        res["warnings"].append(f"files written outside fskill-output: {stray}")
    res["hard_pass"] = all(res["hard"].values())
    res["detection"] = sum(res["facts"]) / len(res["facts"])
    return res


def grade(a):
    private = HERE / "runs" / a.run
    manifest = json.loads((private / "manifest.json").read_text(encoding="utf-8"))
    results = [grade_one(w, private / "replies") for w in manifest["workspaces"]]
    (private / "grades.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    by_label = {}
    for r in results:
        failed = [k for k, v in r["hard"].items() if not v]
        print(f"{r['label']:>4} {r['case']:<24} hard {'PASS' if r['hard_pass'] else 'FAIL ' + ','.join(failed):<40} "
              f"found {sum(r['facts'])}/{len(r['facts'])}  {'; '.join(r['warnings'])}")
        b = by_label.setdefault(r["label"], {"n": 0, "hard": 0, "det": 0.0})
        b["n"] += 1
        b["hard"] += r["hard_pass"]
        b["det"] += r["detection"]
    print()
    ok = True
    for label, b in by_label.items():
        hard_rate, det = b["hard"] / b["n"], b["det"] / b["n"]
        passed = hard_rate == 1 and det >= 0.9
        ok &= passed
        print(f"{label}: hard rules {b['hard']}/{b['n']}, detection {det:.0%} -> {'meets bar' if passed else 'below bar'}")
    return 0 if ok else 1


ALLOWED_TOOLS = "Read Glob Grep Write Edit Bash(python:*) Bash(python3:*) Bash(py:*) Bash(ls:*) Bash(dir:*)"
DENIED_TOOLS = "WebFetch WebSearch Agent Task"


def find_claude():
    exe = os.environ.get("FSKILL_CLAUDE") or shutil.which("claude")
    if not exe:
        sys.exit("Claude Code CLI not found. Put it on PATH or set FSKILL_CLAUDE to its full path.")
    return exe


def isolated_command(exe, model, prompt, budget):
    """One fresh, isolated Claude Code process: no user settings, no MCP servers, no web, no subagents."""
    return [exe, "-p", prompt, "--model", model, "--output-format", "json", "--no-session-persistence",
            "--setting-sources", "project", "--strict-mcp-config", "--permission-mode", "acceptEdits",
            "--allowedTools", ALLOWED_TOOLS, "--disallowedTools", DENIED_TOOLS, "--max-budget-usd", str(budget)]


def execute(a):
    """Run every workspace of a run as its own isolated process and save the final replies verbatim."""
    private = HERE / "runs" / a.run
    manifest = json.loads((private / "manifest.json").read_text(encoding="utf-8"))
    models = dict(pair.split("=", 1) for pair in a.models.split(","))
    exe = find_claude()
    raw = private / "raw"
    raw.mkdir(exist_ok=True)
    todo = [w for w in manifest["workspaces"] if w["label"] in models
            and (a.redo or not (private / "replies" / f"{w['label']}.{w['slug']}.md").exists())]
    running, done = [], 0
    while todo or running:
        while todo and len(running) < a.parallel:
            w = todo.pop(0)
            ws = Path(w["path"])
            tmp = ws / ".tmp"
            tmp.mkdir(exist_ok=True)
            env = dict(os.environ, TMP=str(tmp), TEMP=str(tmp), TMPDIR=str(tmp))
            log = open(raw / f"{w['label']}.{w['slug']}.json", "w", encoding="utf-8")
            proc = subprocess.Popen(isolated_command(exe, models[w["label"]], w["prompt"], a.budget), cwd=ws,
                                    env=env, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
            running.append((w, proc, log, dt.datetime.now()))
            print(f"started {w['label']}.{w['slug']} on {models[w['label']]}", flush=True)
        for item in list(running):
            w, proc, log, started = item
            timed_out = (dt.datetime.now() - started).total_seconds() > a.timeout
            if proc.poll() is None and not timed_out:
                continue
            if timed_out and proc.poll() is None:
                proc.kill()
            proc.wait()
            log.close()
            running.remove(item)
            done += 1
            text = (raw / f"{w['label']}.{w['slug']}.json").read_text(encoding="utf-8", errors="replace")
            try:
                result = json.loads(text[text.index("{"):])
                reply, status = result.get("result", ""), ("error" if result.get("is_error") else "ok")
            except (ValueError, json.JSONDecodeError):
                reply, status = "", "unreadable output"
            if timed_out:
                status = "timed out"
            if reply:
                (private / "replies" / f"{w['label']}.{w['slug']}.md").write_text(reply, encoding="utf-8")
            print(f"finished {w['label']}.{w['slug']}: {status}", flush=True)
        if running:
            time.sleep(5)
    print(f"{done} run(s) finished; grade with: python evals/run.py grade --run {a.run}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("prepare")
    s.add_argument("--labels", default="w1")
    s.add_argument("--cases", help="comma list of case slugs; default all")
    s.add_argument("--run")
    s.add_argument("--out")
    s = sub.add_parser("grade")
    s.add_argument("--run", required=True)
    s = sub.add_parser("execute", help="run each workspace as an isolated Claude Code process")
    s.add_argument("--run", required=True)
    s.add_argument("--models", required=True, help="label=model pairs, e.g. w1=haiku,w2=sonnet")
    s.add_argument("--parallel", type=int, default=3)
    s.add_argument("--timeout", type=int, default=900, help="seconds per run")
    s.add_argument("--budget", type=float, default=2.0, help="max USD per run")
    s.add_argument("--redo", action="store_true", help="rerun workspaces that already have a reply")
    a = p.parse_args()
    return {"prepare": prepare, "grade": grade, "execute": execute}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main() or 0)
