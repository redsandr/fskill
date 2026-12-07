"""Incremental month intake with immutable sources and typed, traceable facts.

The agent chooses accounting meaning; this module checks identities, versions,
row provenance and readiness. It never posts to a ledger.
"""

import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sqlite3
import tempfile
import uuid
from contextlib import closing, nullcontext
from decimal import Decimal
from pathlib import Path

from readers import DataError
from workflow import INTERNAL, _inside, _load_run, _number, _profile, _selected_rows, digest


SLOT_ID = re.compile(r"[a-z][a-z0-9_-]{0,47}\Z")
PERIOD = re.compile(r"20\d{2}-(0[1-9]|1[0-2])\Z")
HOST_FORMATS = {".pdf", ".docx", ".doc"}
TABLE_FORMATS = {".xlsx", ".xlsm", ".csv", ".tsv"}


def _save(path, run):
    temporary = path.with_suffix(".writing")
    temporary.write_text(json.dumps(run, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temporary, path)


def _month(path):
    run_path, run = _load_run(path)
    if not isinstance(run.get("monthly"), dict):
        raise DataError("this run was not started with month-start")
    return run_path, run


def _requirement_document(path):
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise DataError("requirements must be a readable JSON file") from exc
    if not isinstance(raw, dict):
        raise DataError("requirements must be a JSON object")
    return raw


def _requirements(raw, allow_empty=False):
    items = raw.get("sources", [])
    if not isinstance(items, list) or (not items and not allow_empty):
        raise DataError("requirements need a nonempty sources list")
    seen, result = set(), []
    for item in items:
        if not isinstance(item, dict) or not SLOT_ID.fullmatch(str(item.get("id", ""))):
            raise DataError("each source requirement needs a short lowercase id")
        slot = item["id"]
        if slot in seen:
            raise DataError(f"repeated source requirement: {slot}")
        seen.add(slot)
        if not isinstance(item.get("owner"), str) or not item["owner"].strip():
            raise DataError(f"source requirement {slot} needs an owner role")
        for flag in ("required", "multiple", "evidence_only"):
            if flag in item and not isinstance(item[flag], bool):
                raise DataError(f"{flag} must be true or false for {slot}")
        entities = item.get("entities", [])
        if not isinstance(entities, list) or any(not isinstance(x, str) or not x.strip() for x in entities):
            raise DataError(f"entities must be a list of names for {slot}")
        entities = [value.strip() for value in entities]
        if len(entities) != len(set(entities)):
            raise DataError(f"repeated entity in source requirement {slot}")
        result.append({"id": slot, "label": str(item.get("label") or slot),
                       "owner": item["owner"].strip(), "required": item.get("required", True),
                       "multiple": item.get("multiple", False),
                       "evidence_only": item.get("evidence_only", False), "entities": entities})
    return result


def _workstreams(raw, sources, prior=()):
    items = raw.get("workstreams", [])
    if not isinstance(items, list):
        raise DataError("workstreams must be a list")
    slots = {item["id"]: item for item in sources}
    known = {item["id"] for item in prior}
    result = []
    for item in items:
        if not isinstance(item, dict) or not SLOT_ID.fullmatch(str(item.get("id", ""))):
            raise DataError("each workstream needs a short lowercase id")
        name = item["id"]
        if name in known:
            raise DataError(f"repeated workstream: {name}")
        known.add(name)
        source_slots = item.get("sources")
        dependencies = item.get("depends_on", [])
        entities = item.get("entities", [])
        if (not isinstance(source_slots, list) or not source_slots or
                any(not isinstance(slot, str) for slot in source_slots) or
                len(source_slots) != len(set(map(str, source_slots))) or
                any(slot not in slots for slot in source_slots)):
            raise DataError(f"workstream {name} needs distinct known source types")
        if (not isinstance(dependencies, list) or
                any(not isinstance(dep, str) or not SLOT_ID.fullmatch(dep) for dep in dependencies) or
                len(dependencies) != len(set(dependencies))):
            raise DataError(f"workstream {name} has invalid dependencies")
        if (not isinstance(entities, list) or
                any(not isinstance(entity, str) or not entity.strip() for entity in entities)):
            raise DataError(f"workstream {name} has invalid entities")
        entities = [entity.strip() for entity in entities]
        if len(entities) != len(set(entities)):
            raise DataError(f"workstream {name} has repeated entities")
        if not isinstance(item.get("required", True), bool):
            raise DataError(f"workstream {name} required must be true or false")
        for entity in entities:
            for slot in source_slots:
                scope = slots[slot]["entities"]
                if scope and entity not in scope:
                    raise DataError(f"workstream {name} cannot use {slot} for {entity}")
        result.append({"id": name, "label": str(item.get("label") or name),
                       "sources": source_slots, "depends_on": dependencies,
                       "entities": entities, "required": item.get("required", True)})
    graph = {item["id"]: item for item in [*prior, *result]}
    visiting, visited = set(), set()

    def visit(name):
        if name in visiting:
            raise DataError(f"workstream dependency cycle at {name}")
        if name in visited:
            return
        visiting.add(name)
        for dep in graph[name]["depends_on"]:
            if dep not in graph:
                raise DataError(f"workstream {name} depends on unknown {dep}")
            visit(dep)
        visiting.remove(name)
        visited.add(name)

    for name in graph:
        visit(name)
    for item in graph.values():
        for entity in item["entities"]:
            for dep in item["depends_on"]:
                scope = graph[dep]["entities"]
                if scope and entity not in scope:
                    raise DataError(f"workstream {item['id']} cannot depend on {dep} for {entity}")
    return result


def cmd_start(a):
    data = Path(a.data_folder).resolve()
    if not data.is_dir():
        raise DataError(f"data folder not found: {data}")
    if not PERIOD.fullmatch(a.period):
        raise DataError("period must be YYYY-MM")
    if not a.goal.strip():
        raise DataError("describe the result with --goal")
    document = _requirement_document(a.requirements)
    requirements = _requirements(document)
    workstreams = _workstreams(document, requirements)
    out = Path(a.out).resolve() if a.out else data / "fskill-output"
    if out == data:
        raise DataError("output must be separate from the input folder")
    if out.exists() and any(p.name != INTERNAL for p in out.iterdir()):
        raise DataError("output already contains a result; choose a fresh --out folder")
    workroot = out / INTERNAL
    if workroot.exists() and any(workroot.iterdir()):
        raise DataError(f"unfinished work in {workroot}; resume its run.json")
    run_id = dt.datetime.now().strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:6]
    run_dir = workroot / run_id
    run_dir.mkdir(parents=True)
    try:
        shutil.copy2(a.requirements, run_dir / "requirements.json")
        run = {"schema": 1, "id": run_id, "goal": a.goal.strip(), "input": str(data),
               "output": str(out), "period": a.period, "created": dt.datetime.now().isoformat(timespec="seconds"),
               "sources": [], "matches": [], "monthly": {"requirements": requirements,
               "workstreams": workstreams,
               "requirement_files": [{"file": "requirements.json",
                                      "sha256": digest(run_dir / "requirements.json")}], "imports": {},
               "links": [], "exceptions": [], "events": []}}
        run_path = run_dir / "run.json"
        _save(run_path, run)
    except Exception:
        shutil.rmtree(run_dir)
        raise
    files = [p for p in data.rglob("*") if p.is_file() and not p.name.startswith("~$")
             and "fskill-output" not in p.relative_to(data).parts and not _inside(p, out)]
    print(f"Month {a.period}: {len(requirements)} expected source type(s), "
          f"{len(workstreams)} workstream(s), {len(files)} incoming file(s). Work record: {run_path}")
    for item in requirements[:8]:
        scope = ", ".join(item["entities"][:4]) if item["entities"] else "all entities"
        print(f"  {item['id']}: {item['owner']} | {scope} | {'required' if item['required'] else 'optional'}")
    if len(requirements) > 8:
        print(f"  {len(requirements) - 8} more requirement(s) in run.json")
    return 0


def cmd_extend(a):
    """Add newly identified source types without weakening earlier coverage."""
    run_path, run = _month(a.run)
    document = _requirement_document(a.requirements)
    additions = _requirements(document, allow_empty=True)
    known = {item["id"] for item in run["monthly"]["requirements"]}
    repeated = known & {item["id"] for item in additions}
    if repeated:
        raise DataError("source requirement already exists: " + ", ".join(sorted(repeated)))
    workstreams = _workstreams(document, [*run["monthly"]["requirements"], *additions],
                               run["monthly"].get("workstreams", []))
    if not additions and not workstreams:
        raise DataError("month-extend needs new sources or workstreams")
    version = len(run["monthly"]["requirement_files"]) + 1
    name = f"requirements-{version}.json"
    source = Path(a.requirements).resolve()
    target = run_path.parent / name
    shutil.copy2(source, target)
    if digest(source) != digest(target):
        target.unlink(missing_ok=True)
        raise DataError("requirements snapshot differs from requested additions")
    run["monthly"]["requirements"].extend(additions)
    run["monthly"].setdefault("workstreams", []).extend(workstreams)
    run["monthly"]["requirement_files"].append({"file": name, "sha256": digest(target)})
    run["monthly"]["events"].append({"action": "requirements_extended", "file": name,
                                      "slots": [item["id"] for item in additions],
                                      "workstreams": [item["id"] for item in workstreams]})
    _save(run_path, run)
    print(f"Added {len(additions)} source requirement(s), {len(workstreams)} workstream(s); "
          f"total {len(run['monthly']['requirements'])} sources. Earlier requirements remain in force.")
    return 0


def _active(run):
    return [source for source in run["sources"] if source.get("active", True)]


def _source_by_id(run, source_id):
    for source in run["sources"]:
        if source.get("id") == source_id:
            return source
    raise DataError(f"source id not in this month: {source_id}")


def cmd_add(a):
    run_path, run = _month(a.run)
    slots = {item["id"]: item for item in run["monthly"]["requirements"]}
    if a.slot not in slots:
        raise DataError(f"unknown source requirement: {a.slot}")
    requirement = slots[a.slot]
    entity = (a.entity or "").strip()
    if requirement["entities"] and entity not in requirement["entities"]:
        raise DataError(f"choose an expected entity for {a.slot}: {', '.join(requirement['entities'])}")
    original = Path(a.file).resolve()
    if not original.is_file() or _inside(original, Path(run["output"])):
        raise DataError("source must be an existing file outside this run's output")
    checksum = digest(original)
    for source in _active(run):
        if (source["slot"], source["entity"], source["original"], source["sha256"]) == (
                a.slot, entity, str(original), checksum):
            print(f"Already registered: {source['id']} ({source['name']})")
            return 0
    source_id = uuid.uuid4().hex[:12]
    rel = Path("raw") / source_id / original.name
    snapshot = run_path.parent / rel
    snapshot.parent.mkdir(parents=True)
    shutil.copy2(original, snapshot)
    if digest(snapshot) != checksum:
        snapshot.unlink(missing_ok=True)
        raise DataError("source snapshot differs from original")
    try:
        profile = _profile(snapshot)
    except Exception:
        snapshot.unlink(missing_ok=True)
        raise
    profile.update({"id": source_id, "name": original.name, "slot": a.slot, "entity": entity,
                    "owner": requirement["owner"], "original": str(original),
                    "original_size": original.stat().st_size,
                    "original_mtime_ns": original.stat().st_mtime_ns,
                    "backup_relative": str(rel), "active": True,
                    "received": dt.datetime.now().isoformat(timespec="seconds")})
    if not requirement["multiple"]:
        for previous in _active(run):
            if previous["slot"] == a.slot and previous["entity"] == entity:
                previous["active"] = False
    else:
        for previous in _active(run):
            if previous["slot"] == a.slot and previous["entity"] == entity and previous["original"] == str(original):
                previous["active"] = False
    run["sources"].append(profile)
    run["monthly"]["events"].append({"action": "source_added", "id": source_id,
                                      "slot": a.slot, "entity": entity, "sha256": checksum})
    _save(run_path, run)
    print(f"Registered {source_id}: {original.name} | {a.slot} | {entity or 'all entities'} | {len(profile['sheets'])} table(s)")
    return 0


def _fact_id(source_id, locator, revision):
    return hashlib.sha256(f"{source_id}\0{locator}\0{revision}".encode("utf-8")).hexdigest()[:20]


def _inside_run(path, run_path):
    resolved = Path(path).resolve()
    if not resolved.is_file() or not _inside(resolved, run_path.parent):
        raise DataError("mapping or extraction file must be inside this run's private folder")
    return resolved


def _write_facts(run_path, source, records, revision, mode):
    target = run_path.parent / f"facts-{source['id']}.jsonl"
    temporary = target.with_suffix(".writing")
    count = bad = 0
    seen_locators = set()
    try:
        with temporary.open("w", encoding="utf-8", newline="\n") as output:
            for record in records:
                locator = record["locator"]
                if locator in seen_locators:
                    raise DataError(f"repeated source locator: {locator}")
                seen_locators.add(locator)
                record["id"] = _fact_id(source["id"], locator, revision)
                record["source_id"] = source["id"]
                record["entity"] = source["entity"]
                record["period"] = source.get("period")
                if record.get("status") != "measured":
                    bad += 1
                output.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
                count += 1
            if not count:
                raise DataError("source mapping or extraction selected no facts")
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    os.replace(temporary, target)
    return {"file": target.name, "sha256": digest(target), "count": count,
            "open": bad, "mode": mode, "revision": revision}


def cmd_import(a):
    run_path, run = _month(a.run)
    source = _source_by_id(run, a.source_id)
    if not source["active"] or Path(source["path"]).suffix.lower() not in TABLE_FORMATS:
        raise DataError("choose an active CSV or Excel source")
    if digest(source["path"]) != source["sha256"]:
        raise DataError("source snapshot changed")
    mapping_path = _inside_run(a.mapping, run_path)
    try:
        mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise DataError("mapping is not valid JSON") from exc
    columns = mapping.get("columns") if isinstance(mapping, dict) else None
    if not isinstance(columns, dict) or not columns or any(
            not isinstance(k, str) or not k.strip() or not isinstance(v, str) or not v.strip()
            for k, v in columns.items()):
        raise DataError("mapping needs a nonempty columns object")
    record_type = mapping.get("record_type")
    constants = mapping.get("constants", {})
    numeric = mapping.get("numeric", [])
    where = mapping.get("where", [])
    if not isinstance(record_type, str) or not record_type.strip() or not isinstance(constants, dict):
        raise DataError("mapping needs record_type and optional constants object")
    if not isinstance(numeric, list) or any(field not in columns for field in numeric):
        raise DataError("numeric must name mapped columns")
    revision = digest(mapping_path)
    mapping_snapshot = run_path.parent / f"mapping-{source['id']}-{revision[:10]}.json"
    if not mapping_snapshot.exists():
        shutil.copy2(mapping_path, mapping_snapshot)
    if digest(mapping_snapshot) != revision:
        raise DataError("mapping snapshot differs from requested mapping")
    old = run["monthly"]["imports"].get(source["id"])
    if old and old["revision"] == revision and digest(run_path.parent / old["file"]) == old["sha256"]:
        print(f"Already imported {source['id']}: {old['count']} fact(s)")
        return 0
    names = list(columns)
    def records():
        for sheet, rownum, values in _selected_rows(source["path"], mapping.get("sheet"),
                                                     list(columns.values()), where, mapping.get("header_row")):
            fields = {name: str(value).strip() if value is not None else "" for name, value in zip(names, values)}
            fields.update({str(k): str(v) for k, v in constants.items()})
            status = "measured"
            raw_fields = {}
            for field in numeric:
                amount = _number(fields[field], mapping.get("decimal", "auto"))
                if amount is None:
                    raw_fields[field] = fields[field]
                    status = "unreadable"
                else:
                    fields[field] = str(amount)
            yield {"locator": f"{sheet} row {rownum}", "type": record_type.strip(),
                   "fields": fields, "raw_fields": raw_fields, "status": status,
                   "method": "table", "source_hash": source["sha256"]}

    source["period"] = run["period"]
    imported = _write_facts(run_path, source, records(), revision, "table")
    imported["mapping_file"] = mapping_snapshot.name
    run["monthly"]["imports"][source["id"]] = imported
    run["monthly"]["events"].append({"action": "source_imported", "id": source["id"],
                                      "revision": revision})
    _save(run_path, run)
    result = run["monthly"]["imports"][source["id"]]
    print(f"Imported {source['id']}: {result['count']} fact(s), {result['open']} unreadable; detail kept private")
    return 1 if result["open"] else 0


def cmd_import_host(a):
    run_path, run = _month(a.run)
    source = _source_by_id(run, a.source_id)
    if not source["active"] or Path(source["path"]).suffix.lower() not in HOST_FORMATS:
        raise DataError("choose an active PDF or Word source")
    if digest(source["path"]) != source["sha256"]:
        raise DataError("source snapshot changed")
    extraction = _inside_run(a.records, run_path)
    revision = digest(extraction)
    extraction_snapshot = run_path.parent / f"extraction-{source['id']}-{revision[:10]}.jsonl"
    if not extraction_snapshot.exists():
        shutil.copy2(extraction, extraction_snapshot)
    if digest(extraction_snapshot) != revision:
        raise DataError("extraction snapshot differs from requested records")
    old = run["monthly"]["imports"].get(source["id"])
    if old and old["revision"] == revision and digest(run_path.parent / old["file"]) == old["sha256"]:
        print(f"Already imported {source['id']}: {old['count']} fact(s)")
        return 0

    def records():
        with extraction_snapshot.open("r", encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                try:
                    item = json.loads(line)
                except ValueError as exc:
                    raise DataError("host extraction needs one JSON record per line") from exc
                if not isinstance(item, dict) or not isinstance(item.get("fields"), dict) or not isinstance(item.get("type"), str):
                    raise DataError("host record needs type and fields")
                locator = item.get("locator", "")
                if not isinstance(locator, str) or not re.fullmatch(
                        r"(?i)(?:page|paragraph)\s+[1-9]\d*(?:[.-][1-9]\d*)?(?:\s+.*)?", locator):
                    raise DataError("host record needs a page or paragraph locator")
                yield {"locator": locator, "type": item["type"].strip(), "fields": item["fields"],
                       "status": "needs_source_review", "method": "host_extraction",
                       "source_hash": source["sha256"]}

    source["period"] = run["period"]
    imported = _write_facts(run_path, source, records(), revision, "host")
    imported["extraction_file"] = extraction_snapshot.name
    run["monthly"]["imports"][source["id"]] = imported
    run["monthly"]["events"].append({"action": "host_extraction_imported", "id": source["id"],
                                      "revision": revision})
    _save(run_path, run)
    result = run["monthly"]["imports"][source["id"]]
    print(f"Imported {source['id']}: {result['count']} host fact(s); source review remains open")
    return 1


def _active_facts(run_path, run):
    for source in _active(run):
        imported = run["monthly"]["imports"].get(source["id"])
        if not imported:
            continue
        path = run_path.parent / imported["file"]
        if not path.is_file() or digest(path) != imported["sha256"]:
            raise DataError(f"facts changed or missing for {source['id']}")
        with path.open("r", encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    try:
                        yield json.loads(line)
                    except ValueError as exc:
                        raise DataError(f"facts are unreadable for {source['id']}") from exc


def _origin_changes(run, full=False):
    changed = []
    for source in _active(run):
        original = Path(source["original"])
        if not original.is_file():
            continue  # The immutable snapshot still exists and is the cited version.
        stat = original.stat()
        if (full or stat.st_size != source.get("original_size") or
                stat.st_mtime_ns != source.get("original_mtime_ns")) and digest(original) != source["sha256"]:
            changed.append(source["id"])
    return changed


def cmd_scan(a):
    _, run = _month(a.run)
    folder = Path(a.folder).resolve()
    if not folder.is_dir():
        raise DataError(f"folder not found: {folder}")
    known = {s["original"] for s in run["sources"]}
    new = sorted((p for p in folder.rglob("*") if p.is_file() and not p.name.startswith("~$")
                  and "fskill-output" not in p.relative_to(folder).parts and
                  not _inside(p, run["output"]) and str(p.resolve()) not in known), key=lambda p: str(p))
    changed = _origin_changes(run)
    print(f"Incoming: {len(new)} new file(s), {len(changed)} changed registered source(s)")
    for path in new[:8]:
        print(f"  new: {path.name[:100]}")
    for source_id in changed[:8]:
        print(f"  changed: {source_id}")
    if len(new) > 8 or len(changed) > 8:
        print("  more detail remains in the folders and run.json")
    return 1 if new or changed else 0


def _link_fingerprint(run):
    active = sorted((s["id"], s["sha256"],
                     run["monthly"]["imports"].get(s["id"], {}).get("sha256", "")) for s in _active(run))
    return hashlib.sha256(json.dumps(active, sort_keys=True).encode("utf-8")).hexdigest()


def cmd_link_exact(a):
    run_path, run = _month(a.run)
    keys = [x.strip() for x in a.keys.split(",") if x.strip()]
    if not keys or a.left_type == a.right_type:
        raise DataError("choose different fact types and at least one business key")
    fingerprint = _link_fingerprint(run)
    signature = hashlib.sha256(json.dumps([a.left_type, a.right_type, keys, fingerprint]).encode()).hexdigest()
    for prior in run["monthly"]["links"]:
        if prior["signature"] == signature and digest(run_path.parent / prior["file"]) == prior["sha256"]:
            print(f"Already linked: {prior['paired']} exact pair(s), {prior['open']} open group(s)")
            return 1 if prior["open"] else 0
    from fcheck import _norm
    paired = opened = 0
    examples = []
    name = f"links-{len(run['monthly']['links']) + 1}.json"
    path = run_path.parent / name
    with tempfile.TemporaryDirectory(dir=run_path.parent, prefix="link-index-") as temp:
        temp = Path(temp)
        pair_path, open_path = temp / "paired.json", temp / "open.json"
        with closing(sqlite3.connect(temp / "facts.sqlite")) as database, \
                pair_path.open("w", encoding="utf-8") as pairs, \
                open_path.open("w", encoding="utf-8") as unresolved:
            database.execute("CREATE TABLE facts (side INTEGER, key TEXT, id TEXT, source_id TEXT)")
            pairs.write("[")
            unresolved.write("[")
            for fact in _active_facts(run_path, run):
                if fact["type"] not in (a.left_type, a.right_type):
                    continue
                values = tuple(_norm(fact.get(key, fact["fields"].get(key))) for key in keys)
                if not all(values) or fact["status"] != "measured":
                    if opened:
                        unresolved.write(",")
                    item = {"fact_id": fact["id"], "source_id": fact["source_id"],
                            "locator": fact["locator"], "reason": "missing_key_or_unverified"}
                    json.dump(item, unresolved, ensure_ascii=False)
                    opened += 1
                    if len(examples) < 5:
                        examples.append(f"{item['reason']}: {item['source_id']} {item['locator'][:60]}")
                    continue
                database.execute("INSERT INTO facts VALUES (?, ?, ?, ?)",
                                 (int(fact["type"] == a.right_type),
                                  json.dumps(values, ensure_ascii=False), fact["id"], fact["source_id"]))
            database.commit()
            database.execute("CREATE INDEX facts_key_side ON facts(key, side)")
            groups = database.execute("SELECT key, SUM(side=0), SUM(side=1) FROM facts GROUP BY key ORDER BY key")
            for encoded, left_count, right_count in groups:
                key = json.loads(encoded)
                if left_count == right_count == 1:
                    left = database.execute("SELECT id, source_id FROM facts WHERE key=? AND side=0", (encoded,)).fetchone()
                    right = database.execute("SELECT id, source_id FROM facts WHERE key=? AND side=1", (encoded,)).fetchone()
                    if left[1] != right[1]:
                        if paired:
                            pairs.write(",")
                        json.dump({"left": left[0], "right": right[0],
                                   "basis": dict(zip(keys, key)), "status": "measured"},
                                  pairs, ensure_ascii=False)
                        paired += 1
                        continue
                if opened:
                    unresolved.write(",")
                reason = "multiple_candidates" if left_count and right_count else (
                    "left_only" if left_count else "right_only")
                unresolved.write('{"key":')
                json.dump(key, unresolved, ensure_ascii=False)
                for side, label in ((0, "left"), (1, "right")):
                    unresolved.write(f',"{label}":[')
                    for index, (fact_id,) in enumerate(database.execute(
                            "SELECT id FROM facts WHERE key=? AND side=? ORDER BY id", (encoded, side))):
                        if index:
                            unresolved.write(",")
                        json.dump(fact_id, unresolved)
                    unresolved.write("]")
                unresolved.write(',"reason":')
                json.dump(reason, unresolved)
                unresolved.write("}")
                opened += 1
                if len(examples) < 5:
                    examples.append(f"{reason}: {left_count} left, {right_count} right")
            pairs.write("]")
            unresolved.write("]")
        with path.open("w", encoding="utf-8") as output:
            output.write('{"left_type":')
            json.dump(a.left_type, output)
            output.write(',"right_type":')
            json.dump(a.right_type, output)
            output.write(',"keys":')
            json.dump(keys, output)
            output.write(',"fingerprint":')
            json.dump(fingerprint, output)
            output.write(',"paired":')
            with pair_path.open("r", encoding="utf-8") as pairs:
                shutil.copyfileobj(pairs, output)
            output.write(',"open":')
            with open_path.open("r", encoding="utf-8") as unresolved:
                shutil.copyfileobj(unresolved, output)
            output.write("}")
    run["monthly"]["links"].append({"file": name, "sha256": digest(path), "signature": signature,
                                    "fingerprint": fingerprint, "left_type": a.left_type,
                                    "right_type": a.right_type, "keys": keys,
                                    "paired": paired, "open": opened})
    _save(run_path, run)
    print(f"Exact links: {paired}; open groups: {opened}. Detail: {path}")
    for example in examples:
        print(f"  {example}")
    return 1 if opened else 0


def cmd_link_proposed(a):
    """Store human/agent reasoning separately from deterministic exact links."""
    run_path, run = _month(a.run)
    proposals = _inside_run(a.links, run_path)
    revision = digest(proposals)
    fingerprint = _link_fingerprint(run)
    signature = hashlib.sha256(f"proposed\0{revision}\0{fingerprint}".encode()).hexdigest()
    for prior in run["monthly"]["links"]:
        if prior["signature"] == signature and digest(run_path.parent / prior["file"]) == prior["sha256"]:
            print(f"Already recorded {prior['open']} proposed link(s)")
            return 1
    requests, needed = [], set()
    with proposals.open("r", encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except ValueError as exc:
                raise DataError("proposed links need one JSON record per line") from exc
            if not isinstance(item, dict) or item.get("status") not in ("inferred", "open") or not str(item.get("reason", "")).strip():
                raise DataError("proposed link needs status inferred/open and a reason")
            requests.append(item)
            if len(requests) > 2000:
                raise DataError("proposed links exceed one review batch; split the file")
            if not isinstance(item.get("left"), str) or not isinstance(item.get("right"), str):
                raise DataError("proposed link must name two fact ids")
            needed.update((item.get("left"), item.get("right")))
    facts = {fact["id"]: fact for fact in _active_facts(run_path, run) if fact["id"] in needed}
    entries, seen = [], set()
    for item in requests:
        left, right = item.get("left"), item.get("right")
        if left not in facts or right not in facts or left == right:
            raise DataError("proposed link must name two active fact ids")
        pair = (left, right)
        if pair in seen:
            raise DataError("repeated proposed link")
        seen.add(pair)
        entries.append({"left": left, "right": right, "relation": str(item.get("relation", "supports")),
                        "reason": item["reason"].strip(), "status": item["status"],
                        "left_source": facts[left]["source_id"], "left_locator": facts[left]["locator"],
                        "right_source": facts[right]["source_id"], "right_locator": facts[right]["locator"]})
    if not entries:
        raise DataError("proposed link file is empty")
    name = f"links-proposed-{len(run['monthly']['links']) + 1}.json"
    path = run_path.parent / name
    path.write_text(json.dumps({"fingerprint": fingerprint, "proposed": entries},
                               ensure_ascii=False, indent=2), encoding="utf-8")
    run["monthly"]["links"].append({"file": name, "sha256": digest(path), "signature": signature,
                                    "fingerprint": fingerprint, "left_type": "proposed", "right_type": "proposed",
                                    "keys": [], "paired": 0, "open": len(entries)})
    _save(run_path, run)
    print(f"Recorded {len(entries)} proposed link(s) for review. Detail: {path}")
    return 1


def _coverage(run):
    active = _active(run)
    missing = []
    for requirement in run["monthly"]["requirements"]:
        if not requirement["required"]:
            continue
        scopes = requirement["entities"] or [""]
        for entity in scopes:
            found = [s for s in active if s["slot"] == requirement["id"] and
                     (not entity or s["entity"] == entity)]
            if not found:
                missing.append(f"{requirement['id']}:{entity or 'all'}")
    missing_workstreams = []
    for workstream in run["monthly"].get("workstreams", []):
        if not workstream["required"]:
            continue
        for entity in workstream["entities"] or [""]:
            for slot in workstream["sources"]:
                if not any(source["slot"] == slot and
                           (not entity or source["entity"] in ("", entity)) for source in active):
                    missing_workstreams.append(f"{workstream['id']}:{entity or 'all'} <- {slot}")
    unimported = []
    for source in active:
        requirement = next(r for r in run["monthly"]["requirements"] if r["id"] == source["slot"])
        if not requirement["evidence_only"] and source["id"] not in run["monthly"]["imports"]:
            unimported.append(source["id"])
    stale = []
    current = _link_fingerprint(run)
    for link in run["monthly"]["links"]:
        if link["fingerprint"] != current and not any(
                newer["fingerprint"] == current and newer["left_type"] == link["left_type"] and
                newer["right_type"] == link["right_type"] and newer["keys"] == link["keys"]
                for newer in run["monthly"]["links"]):
            stale.append(link["file"])
    open_sources = [s["id"] for s in active if run["monthly"]["imports"].get(s["id"], {}).get("open", 0)]
    return {"missing": missing, "missing_workstreams": missing_workstreams,
            "unimported": unimported, "stale_links": stale,
            "changed_origins": _origin_changes(run),
            "open_sources": open_sources, "active": len(active)}


def cmd_status(a):
    run_path, run = _month(a.run)
    coverage = _coverage(run)
    print(f"Month {run['period']}: {coverage['active']} active source(s), "
          f"{len(run['monthly']['imports'])} import(s), {len(run['monthly']['links'])} link pass(es)")
    for label in ("missing", "missing_workstreams", "unimported", "stale_links",
                  "changed_origins", "open_sources"):
        items = coverage[label]
        print(f"  {label}: {len(items)}" + (" | " + ", ".join(items[:5]) if items else ""))
    workstreams = run["monthly"].get("workstreams", [])
    if workstreams:
        expected = sum(len(item["entities"] or [""]) for item in workstreams if item["required"])
        print(f"  close_workstreams: {expected} required entity/workstream result(s) to account for")
    print(f"  work record: {run_path}")
    return 1 if any(coverage[label] for label in
                    ("missing", "missing_workstreams", "unimported", "stale_links",
                     "changed_origins", "open_sources")) else 0


def check_ready_for_handoff(run_path, run, staged, verification):
    """Block missing coverage and require visible audit of unresolved evidence."""
    coverage = _coverage(run)
    coverage["changed_origins"] = _origin_changes(run, full=True)
    for label in ("missing", "missing_workstreams", "unimported", "stale_links", "changed_origins"):
        if coverage[label]:
            raise DataError(f"month has {label}: {', '.join(coverage[label][:5])}")
    if not _active(run):
        raise DataError("month has no active sources")
    for requirement_file in run["monthly"]["requirement_files"]:
        path = run_path.parent / requirement_file["file"]
        if not path.is_file() or digest(path) != requirement_file["sha256"]:
            raise DataError("month source requirements changed")
    for source in _active(run):
        imported = run["monthly"]["imports"].get(source["id"])
        if imported and (not (run_path.parent / imported["file"]).is_file() or
                         digest(run_path.parent / imported["file"]) != imported["sha256"]):
            raise DataError(f"facts changed for {source['id']}")
    for link in run["monthly"]["links"]:
        if not (run_path.parent / link["file"]).is_file() or digest(run_path.parent / link["file"]) != link["sha256"]:
            raise DataError(f"links changed for {link['file']}")
    _check_numeric_coverage(run_path, run, verification)
    open_links = [link for link in run["monthly"]["links"]
                  if link["fingerprint"] == _link_fingerprint(run) and link["open"]]
    from contextlib import closing
    from readers import _open_workbook
    with closing(_open_workbook(staged)) as book:
        if "fskill audit" not in book:
            raise DataError("month needs a source-backed audit sheet")
        rows = list(book["fskill audit"].iter_rows(values_only=True))
        if not rows or tuple(rows[0][:5]) != ("Source", "Action", "Reason", "Status", "Reference"):
            raise DataError("month audit needs the standard columns")
        marked = [row for row in rows[1:] if len(row) >= 5 and
                  any(word in str(row[3]).casefold() for word in
                      ("open", "review", "terbuka", "menunggu"))]
        for source in _active(run):
            if not any(source["id"] in str(row[4]) for row in rows[1:] if len(row) >= 5):
                raise DataError(f"source version missing from audit: {source['id']}")
        for source_id in coverage["open_sources"]:
            source = _source_by_id(run, source_id)
            if not any(source["name"] in str(row[0]) and source_id in str(row[4]) for row in marked):
                raise DataError(f"unverified source not marked open in audit: {source['name']}")
        for link in open_links:
            if not any(link["file"] in str(row[4]) for row in marked):
                raise DataError(f"link exceptions not marked open in audit: {link['file']}")
    return coverage


def _separated(value):
    return [part.strip() for part in str(value or "").split(";") if part.strip()]


def check_workstreams(run_path, run, verification, metrics, book):
    """Bind each required close activity to live sources, controls and a result cell."""
    workstreams = run["monthly"].get("workstreams", [])
    if not workstreams:
        return
    verification_path = _inside_run(verification, run_path)
    checks = json.loads(verification_path.read_text(encoding="utf-8"))["checks"]
    source_by_path = {}
    for source in _active(run):
        source_by_path.setdefault(source["path"], set()).add(source["id"])
    metric_source = {}
    for check in checks:
        if (not isinstance(check, dict) or not str(check.get("metric", "")).strip() or
                not isinstance(check.get("source"), str)):
            raise DataError("close workstream verification needs metric and source path")
        metric = str(check["metric"])
        matches = source_by_path.get(str(Path(check["source"]).resolve()), set())
        declared = check.get("source_id")
        if declared is not None and declared not in matches:
            raise DataError(f"control {metric} names a source version outside its file")
        if declared is None and len(matches) != 1:
            raise DataError(f"control {metric} needs source_id to distinguish source versions")
        metric_source[metric] = declared or next(iter(matches))
    expected_rows = {(item["id"], entity): item for item in workstreams
                     for entity in (item["entities"] or [""])}
    with nullcontext(book):
        if "fskill close" not in book:
            raise DataError("month with workstreams needs a 'fskill close' sheet")
        sheet = book["fskill close"]
        header = ("Workstream", "Entity", "Status", "Source Versions", "Control Metrics",
                  "Result Sheet", "Result Cell", "Open Decision")
        rows = sheet.iter_rows(values_only=True)
        if tuple(next(rows, ())[:8]) != header:
            raise DataError("fskill close needs the standard eight columns")
        audit_rows = list(book["fskill audit"].iter_rows(values_only=True))[1:]
        completed = {}
        for row in rows:
            if not any(value is not None for value in row):
                continue
            values = list(row[:8]) + [None] * max(0, 8 - len(row))
            name, entity, status, source_values, metric_values, result_sheet, result_cell, decision = values
            key = (str(name or "").strip(), str(entity or "").strip())
            if key not in expected_rows or key in completed:
                raise DataError(f"unknown or repeated close workstream: {key[0]}:{key[1]}")
            workstream = expected_rows[key]
            if status not in ("ready", "open"):
                raise DataError(f"close workstream {key[0]}:{key[1]} needs status ready or open")
            sources = {source["id"]: source for source in _active(run)
                       if source["slot"] in workstream["sources"] and
                       (not key[1] or source["entity"] in ("", key[1]))}
            for slot in workstream["sources"]:
                if not any(source["slot"] == slot for source in sources.values()):
                    raise DataError(f"close workstream {key[0]}:{key[1]} lacks {slot} source")
            listed_sources = _separated(source_values)
            if len(listed_sources) != len(set(listed_sources)) or set(listed_sources) != set(sources):
                raise DataError(f"close workstream {key[0]}:{key[1]} has stale or missing source versions")
            listed_metrics = _separated(metric_values)
            if len(listed_metrics) != len(set(listed_metrics)) or any(
                    metric not in metrics or metric_source.get(metric) not in sources
                    for metric in listed_metrics):
                raise DataError(f"close workstream {key[0]}:{key[1]} has invalid control metrics")
            for source in sources.values():
                if run["monthly"]["imports"].get(source["id"], {}).get("mode") == "table":
                    mapping = run_path.parent / run["monthly"]["imports"][source["id"]]["mapping_file"]
                    if json.loads(mapping.read_text(encoding="utf-8")).get("numeric") and not any(
                            metric_source.get(metric) == source["id"] for metric in listed_metrics):
                        raise DataError(f"close workstream {key[0]}:{key[1]} lacks a control for {source['id']}")
            audit_ref = f"{key[0]}:{key[1]}" if key[1] else key[0]
            audit = [row for row in audit_rows if audit_ref in _separated(row[4] if len(row) > 4 else None)]
            if not audit:
                raise DataError(f"close workstream {key[0]}:{key[1]} is missing from audit")
            if status == "open":
                if not str(decision or "").strip() or not any(
                        any(word in str(item[3]).casefold() for word in
                            ("open", "review", "terbuka", "menunggu")) for item in audit):
                    raise DataError(f"open close workstream {key[0]}:{key[1]} needs an audit and decision")
            else:
                if str(decision or "").strip():
                    raise DataError(f"ready close workstream {key[0]}:{key[1]} still has an open decision")
                if any(run["monthly"]["imports"].get(source["id"], {}).get("open", 0) or
                       (Path(source["path"]).suffix.lower() in HOST_FORMATS and
                        source["id"] not in run["monthly"]["imports"])
                       for source in sources.values()):
                    raise DataError(f"close workstream {key[0]}:{key[1]} has unverified source facts")
                normalized_cell = result_cell.upper() if isinstance(result_cell, str) else ""
                coordinate = re.fullmatch(r"([A-Z]{1,3})([1-9]\d{0,6})", normalized_cell)
                column = 0
                if coordinate:
                    for letter in coordinate.group(1):
                        column = column * 26 + ord(letter) - ord("A") + 1
                if (not isinstance(result_sheet, str) or result_sheet not in book or
                        result_sheet in ("fskill audit", "fskill control", "fskill close") or
                        not isinstance(result_cell, str) or
                        not coordinate or column > 16384 or int(coordinate.group(2)) > 1048576 or
                        book[result_sheet][normalized_cell].value is None):
                    raise DataError(f"ready close workstream {key[0]}:{key[1]} lacks a result cell")
            completed[key] = status
        for key, item in expected_rows.items():
            if item["required"] and key not in completed:
                raise DataError(f"required close workstream missing from result: {key[0]}:{key[1]}")
        by_id = {item["id"]: item for item in workstreams}
        for (name, entity), status in completed.items():
            if status != "ready":
                continue
            for dependency in by_id[name]["depends_on"]:
                dep = by_id[dependency]
                dep_keys = ([(dependency, entity)] if entity in dep["entities"] else
                            [(dependency, part) for part in dep["entities"]] if dep["entities"] else
                            [(dependency, "")])
                if any(completed.get(dep_key) != "ready" for dep_key in dep_keys):
                    raise DataError(f"ready close workstream {name}:{entity} depends on open {dependency}")


def _check_numeric_coverage(run_path, run, verification):
    """Every imported numeric population needs a matching source selection."""
    path = _inside_run(verification, run_path)
    try:
        checks = json.loads(path.read_text(encoding="utf-8"))["checks"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise DataError("verification file needs a checks list") from exc
    if not isinstance(checks, list):
        raise DataError("verification file needs a checks list")
    for source in _active(run):
        imported = run["monthly"]["imports"].get(source["id"], {})
        if imported.get("mode") != "table":
            continue
        mapping_path = run_path.parent / imported["mapping_file"]
        if not mapping_path.is_file() or digest(mapping_path) != imported["revision"]:
            raise DataError(f"mapping changed for {source['id']}")
        mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
        for field in mapping.get("numeric", []):
            selection = (source["path"], mapping.get("sheet") or source["sheets"][0]["sheet"],
                         mapping["columns"][field], mapping.get("where", []),
                         mapping.get("header_row"), mapping.get("decimal", "auto"))
            if not any(isinstance(check, dict) and
                       check.get("source_id", source["id"]) == source["id"] and
                       (str(Path(check.get("source", "")).resolve()), check.get("sheet"),
                        check.get("value"), check.get("where"), check.get("header_row"),
                        check.get("decimal", "auto")) == selection for check in checks):
                raise DataError(f"numeric population missing from verification: {source['id']} {field}")


def trace_files(run_path, run, verification):
    """Files kept with backups so the month can be audited after work cleanup."""
    verification_path = _inside_run(verification, run_path)
    names = {"run.json"} | {item["file"] for item in run["monthly"]["requirement_files"]}
    for imported in run["monthly"]["imports"].values():
        facts_path = run_path.parent / imported["file"]
        if not facts_path.is_file() or digest(facts_path) != imported["sha256"]:
            raise DataError("month fact trace changed")
        names.add(imported["file"])
        for field in ("mapping_file", "extraction_file"):
            if field in imported:
                origin = run_path.parent / imported[field]
                if not origin.is_file() or digest(origin) != imported["revision"]:
                    raise DataError("month mapping or extraction trace changed")
                names.add(imported[field])
    names.update(link["file"] for link in run["monthly"]["links"])
    files = []
    for name in sorted(names):
        path = run_path.parent / name
        if not path.is_file() or not _inside(path, run_path.parent):
            raise DataError(f"month trace file is missing: {name}")
        files.append((path, Path("trace") / name))
    files.append((verification_path, Path("trace") / "verification.json"))
    return files
