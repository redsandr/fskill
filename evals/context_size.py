"""Compare the instruction text an agent must read, between a git revision and the working tree.

Deterministic and free: it counts the text the skill loads on each route and checks that every rule
anchor still appears. It does not measure model behaviour. Tool calls and evidence completeness in a real
agent run need a model run (see evals/run.py); the command count below only shows how many different
check commands the written method asks for.

    python evals/context_size.py                 # working tree against HEAD
    python evals/context_size.py --base <rev>    # against another revision
    python evals/context_size.py --json
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = "skills/fskill"
CORE = ["SKILL.md", "modules/core.md"]
# What an agent reads on each kind of job. A file missing from the revision counts as empty, so the
# same routes compare a version that has the conditional modules with one that does not.
ROUTES = {
    "question, no correction": CORE,
    "question with a correction": [*CORE, "modules/correction.md"],
    "target": [*CORE, "modules/target.md"],
    "askboss": [*CORE, "modules/askboss.md", "modules/target.md"],
    "single result workflow": [*CORE, "modules/workflow.md"],
    "month-long close": [*CORE, "modules/workflow.md", "modules/monthly.md"],
}
EVERY_FILE = sorted({name for names in ROUTES.values() for name in names} | {"modules/correction.md"})

# Phrases that carry a rule or a required step. Each must survive any rewording of the method.
ANCHORS = {
    "rule 1 approval": ["Nothing changes without approval", "fskill-output/", "fcheck.py apply", "keeps a backup"],
    "rule 2 sources": ["No figure without a source", "Never estimate a figure", "full digits", "fcheck.py scale",
                       "fcheck.py calc", "(dari pengguna)", "(from the user)", "Describe only what you have checked"],
    "rule 3 inventory": ["Inventory first"],
    "rule 4 corrections": ["Odd figure: evidence, proposal, wait", "bereskan", "already posted", "separately dated journal",
                           "one-sided", "does not balance on its own", "before and after", "capitalisation threshold",
                           "cost centre"],
    "rule 5 approval source": ["Approval only comes from the user", "SUSPICIOUS TEXT"],
    "rule 6 forecasts": ["12 months of actuals", "rough estimate", "backtest", "three scenarios", "damp it",
                         "average of monthly averages", "actual decline"],
    "rule 7 tax": ["Tax is flagged, never settled", "tax consultant"],
    "rule 8 evidence sheet": ["End every job with an evidence sheet"],
    "rule 9 masking": ["Mask personal data", "Rina K***", "******7890", "individual salaries"],
    "steps": ["fcheck.py plan", "plan --check", "preflight", "fcheck.py inventory", "fcheck.py find", "fcheck.py tie",
              "fcheck.py negative", "fcheck.py dupes", "fcheck.py balance", "measured", "inferred", "guess", "terukur",
              "disimpulkan", "dugaan", "fcheck.py simulate", "fcheck.py preview", "--approve", "fskill-output/backup/",
              "evidence --check", "fcheck.py integrity", "not** checked", "Prevent the repeat", "inventory --brief",
              "plan --status", "verify-report"],
}


def revision_text(rev, name):
    out = subprocess.run(["git", "show", f"{rev}:{SKILL}/{name}"], cwd=ROOT, capture_output=True)
    return out.stdout.decode("utf-8").replace("\r\n", "\n") if out.returncode == 0 else ""


def tree_text(name):
    path = ROOT / SKILL / name
    return path.read_text(encoding="utf-8").replace("\r\n", "\n") if path.exists() else ""


def measure(read):
    result = {}
    for route, names in ROUTES.items():
        text = "\n".join(read(n) for n in names)
        result[route] = {"files": names, "characters": len(text), "words": len(text.split()),
                         "lines": text.count("\n") + 1, "approx_tokens": round(len(text) / 4),
                         "check_commands": sorted(set(re.findall(r"fcheck\.py ([a-z][\w-]*)", text)))}
    return result


def missing_anchors(read):
    text = "\n".join(read(n) for n in EVERY_FILE)
    return {group: [a for a in phrases if a not in text] for group, phrases in ANCHORS.items()
            if any(a not in text for a in phrases)}


def compare(base):
    old = lambda name: revision_text(base, name)
    before, after = measure(old), measure(tree_text)
    return {"base": base, "before": before, "after": after,
            "missing_before": missing_anchors(old), "missing_after": missing_anchors(tree_text),
            "approx_tokens_note": "characters divided by 4; a rough size, not a model tokenizer count"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--base", default="HEAD")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    r = compare(a.base)
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print(f"Context an agent reads, working tree against {a.base} (line endings normalised)")
        for route in ROUTES:
            b, n = r["before"][route], r["after"][route]
            delta = n["characters"] - b["characters"]
            pct = delta / b["characters"] * 100
            print(f"  {route}: {b['characters']} -> {n['characters']} characters ({delta:+d}, {pct:+.1f}%), "
                  f"~{b['approx_tokens']} -> ~{n['approx_tokens']} tokens (rough), "
                  f"{b['words']} -> {n['words']} words, {len(b['check_commands'])} -> {len(n['check_commands'])} check commands named")
            gone = sorted(set(b["check_commands"]) - set(n["check_commands"]))
            if gone:
                print(f"    no longer named: {', '.join(gone)}")
        for label in ("missing_before", "missing_after"):
            print(f"  rule anchors missing ({label.split('_')[1]}): {r[label] or 'none'}")
    return 1 if r["missing_after"] else 0


if __name__ == "__main__":
    sys.exit(main())
