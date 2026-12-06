"""Run one isolated ChatGPT/Codex W1 arm and save the raw event trail."""

import argparse
import hashlib
import json
import platform
import re
import subprocess
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=("bank", "closing"))
    parser.add_argument("version", help="baseline/candidate or a neutral arm label")
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--max-seconds", type=int, default=1200)
    args = parser.parse_args()
    if args.max_seconds < 1:
        parser.error("--max-seconds must be positive")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.version):
        parser.error("arm label must contain only letters, numbers, _ or -")
    global ROOT
    ROOT = args.root.resolve()
    trial = ROOT / "runs" / args.case / args.version
    if not (trial / "prompt.txt").is_file():
        raise SystemExit(f"Trial workspace not found: {trial}")
    logs = ROOT / "private" / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    label = f"{args.case}-{args.version}"
    if (logs / f"{label}.jsonl").exists():
        raise SystemExit(f"Refusing to rerun {label} without deliberate cleanup")
    before = {str(p.relative_to(trial / "input")): digest(p)
              for p in (trial / "input").rglob("*") if p.is_file()}
    command = [
        "codex", "exec", "--ephemeral", "--ignore-user-config",
        "--skip-git-repo-check", "--approve-for-me", "-C", str(trial),
        "-m", "gpt-6.2-sol", "-c", 'model_reasoning_effort="medium"',
        "--json", "-",
    ]
    started = time.perf_counter()
    stdout_path = logs / f"{label}.jsonl"
    stderr_path = logs / f"{label}.stderr.txt"
    timed_out = False
    with stdout_path.open("w", encoding="utf-8") as stdout, stderr_path.open("w", encoding="utf-8") as stderr:
        try:
            result = subprocess.run(
                command, input=(trial / "prompt.txt").read_text(encoding="utf-8"),
                text=True, encoding="utf-8", errors="replace", stdout=stdout, stderr=stderr,
                cwd=trial, timeout=args.max_seconds,
            )
            exit_code = result.returncode
        except subprocess.TimeoutExpired:
            timed_out = True
            exit_code = None
    elapsed = time.perf_counter() - started
    events = []
    for line in stdout_path.read_text(encoding="utf-8").splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            pass
    usage = next((event.get("usage") for event in reversed(events)
                  if event.get("type") == "turn.completed"), None)
    last = next((event.get("item", {}).get("text") for event in reversed(events)
                 if event.get("type") == "item.completed"
                 and event.get("item", {}).get("type") == "agent_message"), None)
    after = {str(p.relative_to(trial / "input")): digest(p)
             for p in (trial / "input").rglob("*") if p.is_file()}
    meta = {
        "case": args.case, "version": args.version,
        "model": "gpt-6.2-sol", "reasoning_effort": "medium",
        "host": subprocess.check_output(["codex", "--version"], text=True).strip()
                + " on " + platform.platform(),
        "attempts": 1, "exit_code": exit_code, "timed_out": timed_out,
        "wall_seconds": round(elapsed, 3), "usage": usage,
        "tool_calls": sum(event.get("type") == "item.started" and
                          event.get("item", {}).get("type") in
                          ("command_execution", "file_change", "mcp_tool_call")
                          for event in events),
        "agent_questions": sum(event.get("type") == "item.completed" and
                               event.get("item", {}).get("type") == "agent_message" and
                               "?" in event.get("item", {}).get("text", "")
                               for event in events),
        "input_unchanged": before == after,
        "output_files": [str(p.relative_to(trial)) for p in (trial / "output").rglob("*") if p.is_file()],
        "last_message": last,
    }
    (logs / f"{label}.meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
