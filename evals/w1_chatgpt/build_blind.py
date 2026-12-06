"""Prepare label-blind W1 workspaces without starting a model run."""

import argparse
import json
import secrets
import shutil
from pathlib import Path

import build as cases


PROMPT = (
    "Ini berkas penutupan November 2026 di folder input/. "
    "Tolong pahami sumbernya dan buat satu workbook hasil di output/ "
    "yang siap saya review. Jangan ubah berkas sumber. "
    "Sampaikan keputusan yang masih perlu saya tinjau."
)

HOST_RULE = (
    "# Workspace instructions\n\n"
    "For this finance task, read the local `.agents/skills/fskill/SKILL.md` "
    "and its relevant modules before working with figures. "
    "Work within this workspace; preserve input files. "
    "Keep intermediate files outside the final output folder, or clean them "
    "after handoff. No network access is needed.\n"
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = args.out.resolve()
    if root.exists():
        raise SystemExit(f"Refusing to overwrite {root}")
    seed = root / "_seed"
    cases.ROOT = seed
    cases.build()
    mapping = {}
    for case in ("bank", "closing"):
        mapping[case] = {}
        for version in ("baseline", "candidate"):
            label = secrets.token_hex(5)
            source = seed / "runs" / case / version
            target = root / "runs" / case / label
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(target))
            skill = target / ".agents" / "skills" / "fskill"
            skill.parent.mkdir(parents=True)
            shutil.move(str(target / "method"), str(skill))
            (target / "prompt.txt").write_text(PROMPT, encoding="utf-8")
            (target / "AGENTS.md").write_text(HOST_RULE, encoding="utf-8")
            mapping[case][version] = label
    shutil.move(str(seed / "fixtures"), str(root / "fixtures"))
    shutil.move(str(seed / "private"), str(root / "private"))
    if seed.resolve() != (root / "_seed").resolve():
        raise RuntimeError("Unexpected seed location")
    shutil.rmtree(seed)
    private = root / "private"
    (private / "arm_map.json").write_text(json.dumps(mapping, indent=2), encoding="utf-8")
    print("Prepared four workspaces with neutral labels. Give agents only the printed prompt and their own workspace.")
    print("Arm labels:", ", ".join(mapping[case][version] for case in mapping for version in mapping[case]))
    print("Keep private/arm_map.json and private/answer_key.json away from agents.")


if __name__ == "__main__":
    main()
