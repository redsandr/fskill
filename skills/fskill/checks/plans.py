"""Askboss plan parsing, task approval, and lifecycle transitions."""

import datetime as dt
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

from readers import DataError


PLAN_HEADINGS = {
    "id": ["Target", "Selesai jika", "Garis besar", "Peran", "Langkah", "Keputusan dan pertanyaan terbuka"],
    "en": ["Target", "Done when", "Outline", "Roles", "Steps", "Decisions and open questions"],
}
PLAN_TABLE = {
    "id": "| No | Langkah | Oleh | Cek | Selesai jika | Status | Bukti |\n|---|---|---|---|---|---|---|",
    "en": "| No | Step | Who | Check | Done when | Status | Evidence |\n|---|---|---|---|---|---|---|",
}
PLAN_HINTS = {
    "id": ["Satu kalimat: apa yang ingin dicapai, untuk siapa, dan kenapa.",
           "Ukuran yang bisa gagal: angka, perbandingan, atau cek yang harus lulus. Contoh: selisih 0 di setiap sheet "
           "untuk 3 bulan data, dicek dengan tie.",
           "Paling banyak 7 bagian kerja besar, berurutan.",
           "Orang sungguhan dan tugasnya: pengguna, staf, penyetuju, agent.",
           "Langkah kecil. Status: usulan (belum disetujui), belum, berjalan, selesai, terhambat, batal. "
           "Langkah selesai wajib mencantumkan bukti.",
           "Keputusan yang sudah diambil, dan yang masih menunggu pengguna."],
    "en": ["One sentence: what is to be achieved, for whom, and why.",
           "A measure that can fail: a number, a comparison, or a check that must pass. For example: 0 differences on "
           "every sheet for 3 months of data, checked with tie.",
           "At most 7 workstreams, in order.",
           "Real people and what each does: the user, staff, the approver, the agent.",
           "Small steps. Status: proposed (not yet approved), todo, doing, done, blocked, dropped. "
           "A done step must name its evidence.",
           "Decisions taken, and those still waiting for the user."],
}
STATUSES = {"todo": "todo", "doing": "doing", "done": "done", "blocked": "blocked",
            "proposed": "proposed", "dropped": "dropped",
            "belum": "todo", "berjalan": "doing", "selesai": "done", "terhambat": "blocked",
            "usulan": "proposed", "batal": "dropped"}
STATUS_WORD = {"id": {"proposed": "usulan", "todo": "belum", "doing": "berjalan", "done": "selesai",
                      "blocked": "terhambat", "dropped": "batal"},
               "en": {k: k for k in ("proposed", "todo", "doing", "done", "blocked", "dropped")}}
STATUS_ORDER = ("proposed", "todo", "doing", "done", "blocked", "dropped")
CHECK_WORDS = re.compile(r"(?i)\b(tie|balance|negative|dupes|simulate|integrity|verify-report|find|inventory|"
                         r"selisih|difference|sama|equal|match|cocok|lulus|pass)\b")


def plan_task_fingerprint(cells, plan_text=""):
    """Bind approval to a task and the decisions that govern it."""
    scope = []
    for heading in ("Target", "Done when", "Selesai jika"):
        section = re.search(rf"(?ms)^## {re.escape(heading)}\s*\n(.*?)(?=^## |\Z)", plan_text)
        if section:
            body = re.sub(r"<!--.*?-->", "", section.group(1), flags=re.S)
            scope.append(" ".join(body.split()))
    decisions = re.search(r"(?ms)^### Askboss\s*\n(.*?)(?=^#{2,3} |\Z)", plan_text)
    if decisions:
        for line in decisions.group(1).splitlines():
            if not re.match(r"^\s*-\s*[DF]\d+\b", line):
                continue
            bound = re.search(r"\|\s*(?:tugas|steps)\s+([\d,\s-]+)\s*$", line, re.I)
            if bound:
                ids = set()
                for item in bound.group(1).split(","):
                    match = re.fullmatch(r"\s*(\d+)(?:-(\d+))?\s*", item)
                    if not match:
                        ids.clear()
                        break
                    lo, hi = int(match.group(1)), int(match.group(2) or match.group(1))
                    if hi < lo:
                        ids.clear()
                        break
                    ids.update(range(lo, hi + 1))
                if ids and cells[0].isdigit() and int(cells[0]) not in ids:
                    continue
            scope.append(" ".join(line.split()))
    payload = json.dumps([list(cells[1:5]), scope], ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def plan_approval_entries(text):
    """Read historical task approvals; a missing digest is a legacy, number-only entry."""
    section = re.search(r"(?ms)^### (?:Persetujuan to-do|To-do approval)\s*\n(.*?)(?=^#{2,3} |\Z)", text)
    entries = []
    if section:
        for line in section.group(1).splitlines():
            if " | " not in line:
                continue
            label = line.rsplit(" | ", 1)[1]
            match = re.fullmatch(r"(?:tugas|steps)\s+(\d+(?:@[0-9a-f]{16})?(?:,\s*\d+(?:@[0-9a-f]{16})?)*)", label)
            if match:
                entries.extend((int(number), digest or None) for number, digest in
                               re.findall(r"(\d+)(?:@([0-9a-f]{16}))?", match.group(1)))
    return entries


def plan_approval_ids(text, fingerprints):
    """Return active tasks whose recorded approval matches their current scope."""
    return {number for number, digest in plan_approval_entries(text)
            if digest and fingerprints.get(number) == digest}


def check_plan(path):
    """Problems in a plan, and a count of steps per status."""
    text = Path(path).read_text(encoding="utf-8-sig")
    heads = re.findall(r"(?m)^## (.+?)\s*$", text)
    lang = "id" if heads and heads[1:2] == ["Selesai jika"] else "en"
    want = PLAN_HEADINGS[lang]
    problems = []
    if heads != want:
        problems.append(f"headings must be exactly, in order: {', '.join(want)}")
    if "<!--" in text:
        problems.append("guidance comments are still in the plan; replace each with real content")
    sections = dict(zip(heads, re.split(r"(?m)^## .+$", text)[1:]))
    body = {h: re.sub(r"<!--.*?-->", "", sections.get(h, ""), flags=re.S).strip() for h in want}
    for h in want[:4]:
        if not body[h]:
            problems.append(f"section '{h}' is empty")
    done_when = body[want[1]]
    if done_when and not (re.search(r"\d", done_when) or CHECK_WORDS.search(done_when)):
        problems.append(f"'{want[1]}' has no measure: name a number, a comparison or a check that must pass")
    items = [l for l in body[want[2]].splitlines() if re.match(r"\s*(\d+[.)]|[-*])\s+\S", l)]
    if len(items) > 7:
        problems.append(f"'{want[2]}' has {len(items)} workstreams; keep it to 7 or fewer")
    rows = [l for l in body[want[4]].splitlines() if l.strip().startswith("|")]
    rows = [r for r in rows[2:] if r.strip("| -")]
    counts = defaultdict(int)
    seen_numbers = set()
    active_numbers = set()
    done_numbers = set()
    fingerprints = {}
    if not rows:
        problems.append(f"'{want[4]}' has no steps")
    for r in rows:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        if len(cells) < 7:
            problems.append(f"step row needs 7 columns: {r.strip()[:60]}")
            continue
        no, step, who, check, done, status, evidence = cells[:7]
        if not no.isdigit() or int(no) < 1:
            problems.append(f"step number '{no}' is not a positive integer")
        elif int(no) in seen_numbers:
            problems.append(f"duplicate step number {int(no)}")
        else:
            seen_numbers.add(int(no))
            fingerprints[int(no)] = plan_task_fingerprint(cells, text)
        st = STATUSES.get(status.lower())
        if st is None:
            problems.append(f"step {no}: status '{status}' is not one of {', '.join(sorted(set(STATUSES)))}")
            continue
        counts[st] += 1
        if no.isdigit() and st in ("todo", "doing", "blocked"):
            active_numbers.add(int(no))
        if no.isdigit() and st == "done":
            done_numbers.add(int(no))
        if not done:
            problems.append(f"step {no}: '{'Selesai jika' if lang == 'id' else 'Done when'}' is empty")
        if not who:
            problems.append(f"step {no}: nobody is responsible")
        if st == "done" and not evidence:
            problems.append(f"step {no} is done but names no evidence")
        if st in ("proposed", "dropped") and evidence:
            problems.append(f"step {no} is {st} but names evidence; only approved steps are worked on")
    has_askboss_record = re.search(r"(?m)^### Askboss\s*$", text)
    has_approval_history = re.search(r"(?m)^### (?:Persetujuan to-do|To-do approval)\s*$", text)
    if has_askboss_record or has_approval_history:
        for number in sorted(active_numbers - plan_approval_ids(text, fingerprints)):
            problems.append(f"step {number} has no current Askboss approval for its task definition")
        history = {number for number, _ in plan_approval_entries(text)}
        for number in sorted(done_numbers - history):
            problems.append(f"completed step {number} has no recorded Askboss approval")
    return problems, dict(counts)


def plan_steps(path):
    """The plan's language, title and step rows as (no, step, who, check, done_when, status, evidence)."""
    text = Path(path).read_text(encoding="utf-8-sig")
    heads = re.findall(r"(?m)^## (.+?)\s*$", text)
    lang = "id" if heads[1:2] == ["Selesai jika"] else "en"
    sections = dict(zip(heads, re.split(r"(?m)^## .+$", text)[1:]))
    rows = [l for l in sections.get(PLAN_HEADINGS[lang][4], "").splitlines() if l.strip().startswith("|")][2:]
    steps = []
    for r in rows:
        c = [x.strip() for x in r.strip().strip("|").split("|")]
        if len(c) >= 6 and r.strip("| -"):
            c += [""] * (7 - len(c))
            steps.append(tuple(c[:5]) + (STATUSES.get(c[5].lower(), c[5]), c[6]))
    title = text.splitlines()[0].lstrip("# ").strip() if text else Path(path).name
    return lang, title, steps


def plan_todo(path):
    """The steps as a short to-do list the user can edit: one line each, proposed ones marked."""
    lang, title, steps = plan_steps(path)
    word = STATUS_WORD[lang]
    print(f"To-do: {title}")
    for no, step, who, check, _, st, _ in steps:
        mark = {"done": "x", "dropped": "-", "doing": ">", "blocked": "!"}.get(st, " ")
        tail = f" · {check}" if check else ""
        print(f"[{mark}] {no}. {step[:100]} ({who}{tail}) · {word.get(st, st)}")
    counts = defaultdict(int)
    for s in steps:
        counts[s[5]] += 1
    print(", ".join(f"{word[k]} {counts[k]}" for k in STATUS_ORDER if counts.get(k)))
    if counts.get("proposed"):
        print("Menunggu persetujuan pengguna: ubah, hapus, tambah, atau setujui." if lang == "id"
              else "Waiting for the user's approval: change, remove, add, or approve.")
    return 0


def plan_status(path):
    """About fifteen lines that let a new session continue a plan without rereading everything."""
    text = Path(path).read_text(encoding="utf-8-sig")
    heads = re.findall(r"(?m)^## (.+?)\s*$", text)
    lang = "id" if heads[1:2] == ["Selesai jika"] else "en"
    want = PLAN_HEADINGS[lang]
    sections = dict(zip(heads, re.split(r"(?m)^## .+$", text)[1:]))
    body = {h: re.sub(r"<!--.*?-->", "", sections.get(h, ""), flags=re.S).strip() for h in want}
    title = text.splitlines()[0].lstrip("# ").strip() if text else Path(path).name
    first = lambda t, n: " ".join(t.split())[:n]
    print(title)
    print(f"{want[0]}: {first(body[want[0]], 220)}")
    print(f"{want[1]}: {first(body[want[1]], 220)}")
    steps = [(s[0], s[1], s[2], s[5]) for s in plan_steps(path)[2]]
    counts = defaultdict(int)
    for st in steps:
        counts[st[3]] += 1
    print("Steps: " + ", ".join(f"{k} {counts.get(k, 0)}" for k in ("done", "doing", "todo", "blocked")
                                + tuple(k for k in ("proposed", "dropped") if counts.get(k))))
    for label, st in (("Doing", "doing"), ("Blocked", "blocked"), ("Proposed, waiting for approval", "proposed")):
        for no, step, who, _ in [x for x in steps if x[3] == st][:3]:
            print(f"{label}: {no}. {step[:110]} ({who})")
    nxt = next((x for x in steps if x[3] == "todo"), None)
    if nxt:
        print(f"Next: {nxt[0]}. {nxt[1][:110]} ({nxt[2]})")
    waiting = [l.strip() for l in body[want[5]].splitlines() if l.strip().startswith("-")]
    marker = "Menunggu Anda" if lang == "id" else "Waiting"
    tail = body[want[5]].split(marker, 1)[1] if marker in body[want[5]] else ""
    open_q = [l.strip() for l in tail.splitlines() if l.strip().startswith("-")] or waiting[-3:]
    for q in open_q[:4]:
        print(f"Open: {q.lstrip('- ')[:140]}")
    return 0


def _step_numbers(spec, available):
    """'all', '3', '1-4' or '1-3,6' as a set of step numbers among those available."""
    if spec.strip().lower() in ("all", "semua"):
        return set(available)
    chosen = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        lo, _, hi = part.partition("-")
        if not lo.isdigit() or (hi and not hi.isdigit()):
            raise DataError(f"steps must look like 3, 1-4 or 1-3,6, not '{spec}'")
        chosen |= set(range(int(lo), int(hi or lo) + 1))
    missing = sorted(chosen - set(available))
    if missing:
        raise DataError(f"the plan has no step {', '.join(map(str, missing))}")
    return chosen


def plan_edit(path, approve=None, drop=None, add=None, reopen=None, quote=None, today=None):
    """Change a plan's step table the way the user asked: approve or drop steps, or add a proposed step.

    Every change is made in memory and the plan is written once, so a refused edit leaves it untouched.
    Approval sets the chosen proposed steps to todo and records the date, the user's words and the steps
    under the approval heading, so the plan always shows what was approved and by whom. A step dropped in
    the same edit is never approved, and a step added in an edit is never covered by that edit's approval."""
    path = Path(path)
    text = path.read_text(encoding="utf-8-sig")
    lang, _, _ = plan_steps(path)
    word = STATUS_WORD[lang]
    lines = text.split("\n")
    head = next((i for i, l in enumerate(lines) if l.strip() == f"## {PLAN_HEADINGS[lang][4]}"), None)
    if head is None:
        raise DataError(f"the plan has no '{PLAN_HEADINGS[lang][4]}' section")
    end = next((i for i in range(head + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    table = [i for i in range(head + 1, end) if lines[i].strip().startswith("|")]
    if len(table) < 2:
        raise DataError("the plan needs its step table header")
    numbers = {}
    for i in table[2:]:
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        if cells and cells[0].isdigit():
            if int(cells[0]) in numbers:
                raise DataError(f"step number {cells[0]} appears twice in the plan")
            numbers[int(cells[0])] = i
    if add and approve:
        raise DataError("add the proposed step first, then approve the updated list in a separate edit")
    if reopen and approve:
        raise DataError("reopen the changed task first, show the list, then record a new approval")
    if approve and not (quote and quote.strip()):
        raise DataError("give the user's own words with --quote, so the approval can be traced")
    for value in add or ():
        if any(ch in value for ch in ("|", "\n", "\r")):
            raise DataError("step text must be one line without '|'")
    dropped = _step_numbers(drop, numbers) if drop else set()
    reopened = _step_numbers(reopen, numbers) if reopen else set()
    chosen = _step_numbers(approve, numbers) if approve else set()
    if dropped & reopened:
        raise DataError("a task cannot be dropped and reopened in the same edit")
    changed = []

    def row(n):
        cells = [c.strip() for c in lines[numbers[n]].strip().strip("|").split("|")]
        return cells + [""] * (7 - len(cells))

    kept = [n for n in sorted(dropped) if row(n)[6]]
    if kept:
        raise DataError(f"step {', '.join(map(str, kept))} already names evidence ({row(kept[0])[6]}) and cannot be dropped; "
                        "keep it, or add a new step that supersedes it and tell the user why")

    def set_status(n, status):
        cells = row(n)
        cells[5] = word[status]
        lines[numbers[n]] = "| " + " | ".join(cells) + " |"

    for n in sorted(dropped):
        set_status(n, "dropped")
        changed.append(n)
    for n in sorted(reopened):
        status = STATUSES.get(row(n)[5].lower())
        if row(n)[6] or status == "done":
            raise DataError(f"step {n} has completed evidence; add a new proposed task instead of reopening its history")
        if status not in ("todo", "doing", "blocked", "dropped"):
            raise DataError(f"step {n} is not an approved or dropped task to reopen")
        set_status(n, "proposed")
        changed.append(n)
    heading = "### Persetujuan to-do" if lang == "id" else "### To-do approval"
    if add:
        task, who, check, done = add
        n = max(numbers, default=0) + 1
        at = (max(numbers.values()) if numbers else table[1]) + 1
        lines.insert(at, f"| {n} | {task} | {who} | {check} | {done} | {word['proposed']} | |")
        changed.append(n)
        # A proposed task starts the approval history, so check_plan refuses work on it until
        # an approval is recorded, even in a plan with no Askboss decision record.
        if heading not in lines:
            while lines and not lines[-1].strip():
                lines.pop()
            lines += ["", heading, ""]
    if approve:
        # Status is read from the table as edited above, so a step dropped here cannot come back.
        approved = sorted(n for n in chosen if STATUSES.get(row(n)[5].lower()) == "proposed")
        if not approved and not changed:
            raise DataError("none of those steps is proposed; nothing to approve")
        # Removing the last proposed steps while approving "the rest" is valid: the removal is kept and
        # no approval is recorded, because no step was left to approve.
        for n in approved:
            set_status(n, "todo")
        if approved:
            label = "tugas" if lang == "id" else "steps"
            approval_scope = "\n".join(lines)
            bindings = ", ".join(f"{n}@{plan_task_fingerprint(row(n), approval_scope)}" for n in approved)
            entry = f"- {today or dt.date.today().isoformat()} | {json.dumps(quote, ensure_ascii=False)} | {label} {bindings}"
            if heading in lines:
                at = lines.index(heading) + 1
                while at < len(lines) and lines[at].startswith("- "):
                    at += 1
                lines.insert(at, entry)
            else:
                while lines and not lines[-1].strip():
                    lines.pop()
                lines += ["", heading, entry, ""]
            changed += approved
    path.write_text("\n".join(lines), encoding="utf-8")
    return changed
