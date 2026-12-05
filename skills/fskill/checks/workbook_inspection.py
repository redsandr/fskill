"""Read formula patterns and VBA source without executing workbook code."""

import json
import re
from collections import OrderedDict, defaultdict
from pathlib import Path

from readers import DataError


def _ovba_decompress(data):
    """MS-OVBA run-length decompression of a VBA source stream."""
    import math
    if not data or data[0] != 1:
        raise DataError("VBA stream is not in the expected compressed format")
    out, pos = bytearray(), 1
    while pos < len(data):
        header = int.from_bytes(data[pos:pos + 2], "little")
        size, compressed = (header & 0x0FFF) + 3, header >> 15
        chunk_end = min(pos + size, len(data))
        pos += 2
        start = len(out)
        if not compressed:
            out += data[pos:pos + 4096]
            pos += 4096
            continue
        while pos < chunk_end:
            flags = data[pos]
            pos += 1
            for bit in range(8):
                if pos >= chunk_end:
                    break
                if not (flags >> bit) & 1:
                    out.append(data[pos])
                    pos += 1
                    continue
                token = int.from_bytes(data[pos:pos + 2], "little")
                pos += 2
                diff = len(out) - start
                bits = max(math.ceil(math.log2(diff)) if diff > 1 else 0, 4)
                offset, length = (token >> (16 - bits)) + 1, (token & (0xFFFF >> bits)) + 3
                for _ in range(length):
                    out.append(out[-offset])
    return bytes(out)


class _Compound:
    """Just enough of the compound-file format to read the streams of a vbaProject.bin."""

    def __init__(self, raw):
        import struct
        self.raw, u = raw, struct.unpack_from
        self.ss, self.mss = 1 << u("<H", raw, 0x1E)[0], 1 << u("<H", raw, 0x20)[0]
        first_dir, self.cutoff, first_minifat = u("<I", raw, 0x30)[0], u("<I", raw, 0x38)[0], u("<I", raw, 0x3C)[0]
        first_difat, n_difat = u("<II", raw, 0x44)
        difat, s = list(u("<109I", raw, 0x4C)), first_difat
        for _ in range(n_difat):
            vals = u(f"<{self.ss // 4}I", raw, (s + 1) * self.ss)
            difat += vals[:-1]
            s = vals[-1]
        self.fat = []
        for s in difat:
            if s < 0xFFFFFFFA:
                self.fat += u(f"<{self.ss // 4}I", raw, (s + 1) * self.ss)
        d = self._chain(first_dir)
        self.entries = []
        for i in range(len(d) // 128):
            e = d[i * 128:(i + 1) * 128]
            n = u("<H", e, 0x40)[0]
            left, right, child = u("<III", e, 0x44)
            start, size = u("<II", e, 0x74)
            self.entries.append({"name": e[:max(n - 2, 0)].decode("utf-16-le", "replace"), "left": left,
                                 "right": right, "child": child, "start": start, "size": size})
        root = self.entries[0]
        self.mini = self._chain(root["start"])[:root["size"]]
        mf = self._chain(first_minifat) if first_minifat < 0xFFFFFFFA else b""
        self.minifat = list(u(f"<{len(mf) // 4}I", mf, 0)) if mf else []

    def _chain(self, s):
        out, n = bytearray(), 0
        while s != 0xFFFFFFFE and s < len(self.fat) and n < 2_000_000:
            out += self.raw[(s + 1) * self.ss:(s + 2) * self.ss]
            s, n = self.fat[s], n + 1
        return bytes(out)

    def read(self, i):
        e = self.entries[i]
        if e["size"] >= self.cutoff:
            return self._chain(e["start"])[:e["size"]]
        out, s = bytearray(), e["start"]
        while s != 0xFFFFFFFE and s < len(self.minifat):
            out += self.mini[s * self.mss:(s + 1) * self.mss]
            s = self.minifat[s]
        return bytes(out[:e["size"]])

    def child(self, parent, name):
        stack = [self.entries[parent]["child"]]
        while stack:
            i = stack.pop()
            if i >= len(self.entries):
                continue
            if self.entries[i]["name"].lower() == name.lower():
                return i
            stack += [self.entries[i]["left"], self.entries[i]["right"]]
        return None


def vba_modules(path):
    """{module name: source text} from an .xlsm, .xlam, .xltm or .xlsb, read straight from the file."""
    import struct
    import zipfile
    try:
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.lower().endswith("vbaproject.bin")]
            if not names:
                raise DataError(f"{Path(path).name} has no VBA project")
            raw = z.read(names[0])
    except zipfile.BadZipFile:
        raise DataError("macros reads .xlsm, .xlam, .xltm or .xlsb files")
    cfb = _Compound(raw)
    vba = cfb.child(0, "VBA")
    d = _ovba_decompress(cfb.read(cfb.child(vba, "dir")))
    pos, cur, mods = 0, {}, []
    while pos + 6 <= len(d):
        rid, size = struct.unpack_from("<HI", d, pos)
        pos += 6
        if rid == 0x0009:
            size = 6
        data = d[pos:pos + size]
        pos += size
        if rid == 0x0019:
            cur = {"name": data.decode("latin-1")}
        elif rid == 0x001A:
            cur["stream"] = data.decode("latin-1")
        elif rid == 0x0031:
            cur["offset"] = struct.unpack_from("<I", data)[0]
        elif rid == 0x002B:
            if "stream" in cur:
                mods.append(cur)
            cur = {}
    out = {}
    for m in mods:
        i = cfb.child(vba, m["stream"])
        if i is not None:
            src = _ovba_decompress(cfb.read(i)[m.get("offset", 0):]).decode("cp1252", "replace")
            out[m["name"]] = "\n".join(l for l in src.splitlines() if not l.startswith("Attribute VB_"))
    return out


PROC = re.compile(r"(?i)^\s*(?:public\s+|private\s+|friend\s+)?(?:static\s+)?(sub|function|property\s+(?:get|let|set))\s+(\w+)")


def cmd_vba(a):
    """VBA in layers: modules and procedures first, then only the lines asked for."""
    mods = vba_modules(a.file)
    if a.proc:
        for name, src in mods.items():
            lines = src.splitlines()
            for i, line in enumerate(lines):
                m = PROC.match(line)
                if m and m.group(2).lower() == a.proc.lower():
                    end = next((j for j in range(i + 1, len(lines))
                                if re.match(r"(?i)^\s*end\s+(sub|function|property)\b", lines[j])), len(lines) - 1)
                    print(f"{name}:{i + 1}-{end + 1}")
                    for j in range(i, end + 1):
                        print(f"{j + 1:5}  {lines[j]}")
                    return 0
        raise DataError(f"no procedure named {a.proc}")
    if a.find:
        hits = [(n, i + 1, l.strip()) for n, src in mods.items() for i, l in enumerate(src.splitlines())
                if a.find.lower() in l.lower()]
        for n, i, l in hits[:a.limit]:
            print(f"{n}:{i}: {l[:160]}")
        if len(hits) > a.limit:
            print(f"... {len(hits) - a.limit} more; narrow the search or raise --limit")
        return 0 if hits else 1
    if a.module:
        src = mods.get(a.module) or next((s for n, s in mods.items() if n.lower() == a.module.lower()), None)
        if src is None:
            raise DataError(f"no module named {a.module}")
        for i, l in enumerate(src.splitlines(), start=1):
            print(f"{i:5}  {l}")
        return 0
    print(f"{Path(a.file).name}: {len(mods)} module(s)")
    for name, src in sorted(mods.items(), key=lambda kv: -len(kv[1])):
        procs = [m.group(2) for m in (PROC.match(l) for l in src.splitlines()) if m]
        if not procs and len(src.splitlines()) < 12:
            continue
        print(f"  {name} ({len(src.splitlines())} lines): {', '.join(procs[:40])}"
              + (f" ... {len(procs) - 40} more" if len(procs) > 40 else ""))
    print("Next: --find <text> for matching lines, --proc <name> for one procedure.")
    return 0


QUOTED = re.compile(r'"([^"]*)"')
SHEETCOL = re.compile(r"((?:'[^']+'|[A-Za-z_][\w.]*)!)\$?([A-Z]{1,3})\$?\d*(?::\$?([A-Z]{1,3}))?")


def cmd_formulas(a):
    """Formula patterns per column, and the cells whose formula names something its neighbours do not."""
    import openpyxl
    from openpyxl.utils import column_index_from_string, get_column_letter
    p = Path(a.file)
    if p.suffix.lower() not in (".xlsx", ".xlsm", ".xltx", ".xltm"):
        raise DataError("formulas reads .xlsx and .xlsm files")
    wb = openpyxl.load_workbook(p, read_only=True, data_only=False)
    try:
        if a.sheet not in wb.sheetnames:
            raise DataError(f"Sheet '{a.sheet}' not in {p.name}. Sheets: {', '.join(wb.sheetnames)}")
        ws = wb[a.sheet]
        lo, hi = 1, ws.max_row or 1
        if a.rows:
            m = re.fullmatch(r"\s*(\d+)\s*-\s*(\d+)\s*", a.rows)
            if not m:
                raise DataError("--rows takes a range, e.g. 1-650")
            lo, hi = int(m.group(1)), int(m.group(2))
        cols = None
        if a.cols:
            cols = {column_index_from_string(c.strip().upper()) for c in a.cols.split(",") if c.strip()}
        cells = defaultdict(list)
        for r, row in enumerate(ws.iter_rows(min_row=lo, max_row=hi, values_only=True), start=lo):
            for ci, v in enumerate(row, start=1):
                if isinstance(v, str) and v.startswith("="):
                    cells[ci].append((r, v))
    finally:
        wb.close()
    def tokens(f):
        out = {("text", q) for q in QUOTED.findall(f)}
        for s, c1, c2 in SHEETCOL.findall(f):
            a1 = column_index_from_string(c1)
            a2 = column_index_from_string(c2) if c2 else a1
            lo_c, hi_c = min(a1, a2), max(a1, a2)
            for c in range(lo_c, min(hi_c, lo_c + 30) + 1):
                out.add((s.rstrip("!"), get_column_letter(c)))
        return out

    usage, ident, per = {}, {}, {}
    for ci, fs in cells.items():
        kind_n, tok_n = defaultdict(int), defaultdict(int)
        for _, f in fs:
            ts = tokens(f)
            for k in {k for k, _ in ts}:
                kind_n[k] += 1
            for t in ts:
                tok_n[t] += 1
        usage[ci] = (kind_n, tok_n)
        ident[ci] = {t for t, n in tok_n.items() if kind_n[t[0]] >= 5 and n * 2 >= kind_n[t[0]]}
    outliers, summary = [], []
    for ci in sorted(cells):
        if cols is not None and ci not in cols:
            continue
        letter = get_column_letter(ci)
        kind_n, tok_n = usage[ci]
        summary.append((letter, len(cells[ci]), len(ident[ci])))
        for r, f in cells[ci]:
            for t in tokens(f):
                if t in ident[ci] or tok_n[t] > max(2, kind_n[t[0]] // 20):
                    continue
                owners = [get_column_letter(c2) for c2 in sorted(ident) if c2 != ci and t in ident[c2]]
                if not owners:
                    continue
                usual = sorted(x for x in ident[ci] if x[0] == t[0])
                label = (lambda x: f'"{x[1]}"' if x[0] == "text" else f"{x[0]}!{x[1]}")
                outliers.append((letter, r, label(t), ", ".join(owners[:3]), ", ".join(label(u) for u in usual[:3])))
    merged = OrderedDict()
    for c, r, t, o, u in outliers:
        m = merged.setdefault((c, r), [[], set(), u])
        m[0].append(t)
        m[1].update(o.split(", "))
    outliers = [(c, r, ", ".join(sorted(v[0])), ", ".join(sorted(v[1])), v[2]) for (c, r), v in merged.items()]
    if a.json:
        print(json.dumps({"columns": [{"column": c, "formulas": n, "identity_names": k} for c, n, k in summary],
                          "outliers": [{"cell": f"{c}{r}", "names": t, "belongs_to_columns": o, "column_usually_names": u}
                                       for c, r, t, o, u in outliers]}, indent=2, ensure_ascii=False))
    else:
        print(f"{p.name} :: {a.sheet} rows {lo}-{hi}: {sum(n for _, n, _ in summary)} formula(s) in {len(summary)} column(s)")
        for c, r, t, o, u in outliers[:a.limit]:
            print(f"  ODD {c}{r}: names {t}, which belongs to column {o}; column {c} usually names {u or 'something else'}")
        if len(outliers) > a.limit:
            print(f"  ... {len(outliers) - a.limit} more; use --json or narrow --cols/--rows")
        if not outliers:
            print("  No formula names what belongs to another column.")
    return 1 if outliers else 0
