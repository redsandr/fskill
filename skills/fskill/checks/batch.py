"""Run a bounded group of independent read-only checks with one log writer."""
import argparse
import contextlib
import io
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import fcheck

READ_ONLY = {"find", "inventory", "tie", "balance", "negative", "dupes"}


def run_one(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code, log = fcheck.execute(args)
    return code, out.getvalue(), err.getvalue(), log


def fingerprints(args):
    return tuple(fcheck._sha256(path) for path in fcheck._inputs_of(args))


def run(commands, out, jobs=1):
    if jobs not in (1, 2):
        raise ValueError("jobs must be 1 or 2")
    if not isinstance(commands, list) or not 1 <= len(commands) <= 32:
        raise ValueError("expected 1 to 32 commands")
    checks = []
    for cmd in commands:
        if not isinstance(cmd, list) or not cmd or not all(isinstance(x, str) for x in cmd):
            raise ValueError("each check needs a list of strings")
        if cmd[0] not in READ_ONLY or any(x in ("-h", "--help") for x in cmd):
            raise ValueError("only read-only checks are allowed")
        argv = ["--out", out, *cmd]
        args = fcheck.parse_args(argv)
        if args.cmd != cmd[0]:
            raise ValueError("unexpected command")
        checks.append((argv, args, fingerprints(args)))
    status = 0
    seen = {}
    with contextlib.ExitStack() as stack:
        pool = stack.enter_context(ProcessPoolExecutor(2)) if jobs == 2 else None
        for start in range(0, len(checks), jobs):
            pending = []
            for i in range(start, min(start + jobs, len(checks))):
                argv, args, hashes = checks[i]
                key = (tuple(argv), hashes)
                if key not in seen:
                    seen[key] = i
                    pending.append((i, pool.submit(run_one, args) if pool else None))
            for i, future in pending:
                argv, args, hashes = checks[i]
                code, output, err, log = future.result() if future else run_one(args)
                fcheck.OUT_ROOT = out
                fcheck.write_log(args, argv, code, log, expected=hashes)
                print(f"[{i+1}] {args.cmd} (exit {code})")
                print(output, end="")
                print(err, end="", file=sys.stderr)
                if code >= 2:
                    return code
                status = max(status, code)
    for i, (argv, args, hashes) in enumerate(checks):
        first = seen[tuple(argv), hashes]
        if i != first:
            if hashes != fingerprints(args):
                raise ValueError("input changed before reuse, discard this batch")
            print(f"[{i+1}] same result as [{first+1}]")
    return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--jobs", choices=[1, 2], type=int, default=1)
    options = parser.parse_args()
    try:
        sys.exit(run(json.load(sys.stdin), options.out, options.jobs))
    except (OSError, ValueError, fcheck.DataError) as exc:
        parser.error(str(exc))
