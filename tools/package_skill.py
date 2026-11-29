#!/usr/bin/env python3
"""Package the skill as a zip for agents that install skills by upload (ChatGPT, the Claude apps).

    python tools/package_skill.py

Writes dist/fskill-<version>.zip with one top-level folder, fskill/, holding only what a working agent needs:
the folder skills/fskill/ (SKILL.md, LICENSE, modules/, references/, checks/). The version comes from CHANGELOG.md.
"""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "fskill"
PARTS = ["SKILL.md", "LICENSE", "modules", "references", "checks"]


def version():
    m = re.search(r"(?m)^## (\d+\.\d+\.\d+)", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
    return m.group(1) if m else "0.0.0"


def files():
    for part in PARTS:
        p = SKILL / part
        if p.is_file():
            yield p
        else:
            yield from sorted(f for f in p.rglob("*") if f.is_file() and "__pycache__" not in f.parts)


def build(out_dir=None):
    out_dir = Path(out_dir) if out_dir else ROOT / "dist"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"fskill-{version()}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files():
            z.write(f, Path("fskill") / f.relative_to(SKILL))
    return out


if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else None))
