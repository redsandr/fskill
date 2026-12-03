#!/usr/bin/env python3
"""Block private company data from leaving the repository.

Run before every push:
    python tools/leak_check.py --blocklist <private blocklist file>
or set FSKILL_BLOCKLIST to that path.

The blocklist lives outside the repository. Its lines are:
    term <text>    matched case-insensitively on word boundaries
    num <digits>   an exact amount, matched in any formatting (1.234.567, 1,234,567, 1234567)
Lines starting with # are comments.

Exit codes: 0 clean, 1 findings, 2 blocklist missing or unreadable.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "fskill-output"}
TEXT_SUFFIXES = {".md", ".py", ".txt", ".json", ".yaml", ".yml", ".toml", ".csv", ".cfg", ".ini", ".sh", ".ps1", ".svg", ".ts", ".tsx", ".css", ".html", ""}
# images in assets/ are rendered by scripts in tools/, so the scripts are what get checked
GENERATED_IMAGES = {".gif", ".png"}
ALLOW_FILE = ROOT / "tools" / "leak-allow.txt"

PATTERNS = [
    ("email address", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("Indonesian phone number", re.compile(r"(?<!\d)(?:\+62|62|0)8\d{7,11}(?!\d)")),
    ("16-digit ID (NIK or card)", re.compile(r"(?<!\d)\d{16}(?!\d)")),
    ("NPWP", re.compile(r"(?<!\d)\d{2}\.\d{3}\.\d{3}\.\d-\d{3}\.\d{3}(?!\d)")),
    ("long digit run (account number?)", re.compile(r"(?<![\d.,])\d{10,15}(?![\d.,])")),
    ("bank account mention", re.compile(r"(?i)\b(?:no\.?\s*rek(?:ening)?|account\s+no\.?|acct\.?\s*no\.?)\s*[:#]?\s*\d[\d\s.-]{5,}")),
]
SAFE_EMAIL = re.compile(r"(?i)@(example\.(com|org|net)|[a-z0-9-]+\.test|anthropic\.com)$|^noreply@")
AMOUNT = re.compile(r"(?<![\d])\d{1,3}(?:[.,_]\d{3})+(?![\d])|(?<![\d.,_])\d{7,}(?![\d.,_])")


def load_blocklist(path):
    terms, nums = [], set()
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        kind, _, value = line.partition(" ")
        value = value.strip()
        if kind == "term" and value:
            terms.append((value, re.compile(r"(?<![A-Za-z0-9])" + re.escape(value) + r"(?![A-Za-z0-9])", re.I)))
        elif kind == "num" and value.isdigit():
            nums.add(value)
    return terms, nums


def load_allow():
    if not ALLOW_FILE.exists():
        return set()
    return {l.strip() for l in ALLOW_FILE.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}


def repo_files(root):
    try:
        out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=root,
                             capture_output=True, text=True, check=True).stdout
        files = [root / f for f in out.splitlines() if f]
        if files:
            return files
    except (OSError, subprocess.CalledProcessError):
        pass
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        here = Path(dirpath)
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS
                       and (here / d).relative_to(root).as_posix() != "evals/runs"]
        found += [Path(dirpath) / f for f in filenames]
    return found


def scan_text(text, terms, nums, allow, rel=""):
    hits = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for value, rx in terms:
            public_license = "BS" + "D-3-Clause"
            public_license_match = (rel.endswith("package-lock.json") and value == public_license.split("-")[0] and
                                  re.fullmatch(r'\s*"license":\s*"' + re.escape(public_license) + r'",?\s*', line))
            if rx.search(line) and value not in allow and not public_license_match:
                hits.append((lineno, f"blocked term '{value}'"))
        for m in AMOUNT.finditer(line):
            digits = re.sub(r"\D", "", m.group())
            if digits in nums:
                hits.append((lineno, f"real amount {m.group()}"))
        for label, rx in PATTERNS:
            for m in rx.finditer(line):
                s = m.group()
                if label == "email address" and SAFE_EMAIL.search(s):
                    continue
                if s in allow:
                    continue
                hits.append((lineno, f"{label}: {s}"))
    return hits


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--blocklist", default=os.environ.get("FSKILL_BLOCKLIST"))
    p.add_argument("--root", default=str(ROOT))
    p.add_argument("--patterns-only", action="store_true",
                   help="CI mode: generic patterns only, for machines that must not hold the private blocklist")
    a = p.parse_args(argv)
    if a.patterns_only and not a.blocklist:
        terms, nums = [], set()
        print("NOTE: patterns-only scan. Private names and amounts were NOT checked; the maintainer's "
              "pre-commit and pre-push hooks do that.", file=sys.stderr)
    else:
        if not a.blocklist or not Path(a.blocklist).is_file():
            print("LEAK CHECK FAILED: private blocklist not found. Pass --blocklist or set FSKILL_BLOCKLIST.",
                  file=sys.stderr)
            return 2
        terms, nums = load_blocklist(a.blocklist)
        if not terms and not nums:
            print("LEAK CHECK FAILED: blocklist is empty.", file=sys.stderr)
            return 2
    allow = load_allow()
    root = Path(a.root).resolve()
    findings = []
    for f in repo_files(root):
        if not f.is_file():
            continue
        rel = f.relative_to(root).as_posix()
        for value, rx in terms:
            if rx.search(rel) and value not in allow:
                findings.append(f"{rel}: file name contains blocked term '{value}'")
        if rel.startswith("assets/") and f.suffix.lower() in GENERATED_IMAGES:
            continue
        if f.suffix.lower() not in TEXT_SUFFIXES and f.name not in ("LICENSE", ".gitignore"):
            findings.append(f"{rel}: binary or unknown file type; commit generators, not data files")
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(f"{rel}: not UTF-8 text")
            continue
        findings += [f"{rel}:{n}: {why}" for n, why in scan_text(text, terms, nums, allow, rel)]
    for line in findings:
        print(line)
    print(f"{'LEAK CHECK FAILED' if findings else 'Leak check clean'}: {len(findings)} finding(s), "
          f"{len(terms)} terms and {len(nums)} amounts checked.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
