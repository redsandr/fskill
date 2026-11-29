#!/usr/bin/env python3
"""Make the books of a fictional coffee company to try fskill on.

    python examples/make_example.py --list
    python examples/make_example.py kas C:\\Users\\me\\Desktop\\coba-fskill

Writes the Excel files of one example into <folder>/<example>/ and prints the question to ask the agent.
Everything is invented: the company, the people, the banks and the amounts.
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "evals"))
import cases  # noqa: E402
import run  # noqa: E402

PREFIX = "lembah-hijau-"


def examples():
    return {c["slug"][len(PREFIX):]: c for c in (make() for make in cases.CASES)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("example", nargs="?", help="example name; see --list")
    p.add_argument("folder", nargs="?", help="where to write it")
    p.add_argument("--list", action="store_true", help="list the examples")
    a = p.parse_args(argv)
    ex = examples()
    if a.list or not a.example:
        for name, c in ex.items():
            print(f"{name:<12} {c['request']}")
        return 0
    if a.example not in ex:
        p.error(f"unknown example '{a.example}'; choose one of: {', '.join(ex)}")
    if not a.folder:
        p.error("give the folder to write the example into")
    c = ex[a.example]
    target = Path(a.folder) / a.example
    if target.exists() and any(target.iterdir()):
        p.error(f"{target} already has files; choose another folder")
    target.mkdir(parents=True, exist_ok=True)
    for name, sheets in c["files"].items():
        run.write_xlsx(target / name, sheets)
    print(f"Files written to {target}")
    print("\nAsk the agent:\n")
    print(f"  File datanya ada di folder {target}. {c['request']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
