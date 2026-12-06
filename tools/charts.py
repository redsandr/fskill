#!/usr/bin/env python3
"""Draw the documentation charts in assets/charts/ as plain SVG, from figures already published in the docs.

Every number here is copied from CHANGELOG.md, docs/benchmarks.md, docs/evidence-and-cost.md or
evals/RESULTS.md; the source is named under each chart. No dependency beyond the standard library.

    python tools/charts.py
"""
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "charts"

PAPER, INK, GREY, LINE, MUTED = "#e9ebe0", "#171b19", "#b9bfb2", "#c9cfc2", "#4a5048"
OLIVE, TERRA, LIME = "#7d8b5f", "#c98b75", "#e1f998"
SANS = "Space Grotesk, DM Sans, Helvetica Neue, Arial, sans-serif"
BODY = "DM Sans, Helvetica Neue, Arial, sans-serif"
MONO = "JetBrains Mono, Consolas, Menlo, monospace"
SERIF = "Instrument Serif, Georgia, Times New Roman, serif"


class Svg:
    def __init__(self, w, h, label):
        self.w, self.h, self.parts = w, h, []
        self.parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
                          f'role="img" aria-label="{escape(label)}">')
        self.parts.append(f'<rect width="{w}" height="{h}" rx="18" fill="{PAPER}"/>')

    def text(self, x, y, s, size=14, fill=INK, family=BODY, weight=400, anchor="start", italic=False, spacing=0):
        style = ' font-style="italic"' if italic else ""
        ls = f' letter-spacing="{spacing}"' if spacing else ""
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
                          f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{style}{ls}>{escape(str(s))}</text>')

    def rect(self, x, y, w, h, fill, rx=0):
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"/>')

    def line(self, x1, y1, x2, y2, stroke=LINE, width=1, dash=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
                          f'stroke-width="{width}"{d}/>')

    def path(self, d, stroke, width=2, fill="none"):
        self.parts.append(f'<path d="{d}" stroke="{stroke}" stroke-width="{width}" fill="{fill}" '
                          f'stroke-linejoin="round" stroke-linecap="round"/>')

    def circle(self, x, y, r, fill):
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"/>')

    def head(self, kicker, title, accent, note_lines=()):
        self.text(56, 58, kicker, 12, weight=700, family=SANS, spacing=2)
        self.line(56 + len(kicker) * 9.2 + 16, 54, self.w - 56, 54)
        self.parts.append(f'<text x="54" y="112" font-family="{SANS}" font-size="40" font-weight="600" fill="{INK}" '
                          f'letter-spacing="-1.5">{escape(title)} <tspan font-family="{SERIF}" font-style="italic" '
                          f'font-weight="400" letter-spacing="-0.3">{escape(accent)}</tspan></text>')
        for i, line in enumerate(note_lines):
            self.text(self.w - 56, 92 + i * 20, line, 14, MUTED, anchor="end")

    def legend(self, x, y, items):
        for label, colour in items:
            self.rect(x, y - 11, 14, 14, colour)
            self.text(x + 22, y, label.upper(), 11, weight=700, family=SANS, spacing=1.6)
            x += 44 + len(label) * 8.6

    def foot(self, s):
        self.text(56, self.h - 26, s, 13, MUTED)

    def save(self, name):
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / name
        path.write_text("\n".join(self.parts + ["</svg>"]) + "\n", encoding="utf-8")
        return path


def fmt(v, digits=0, sep=","):
    s = f"{v:,.{digits}f}"
    return s if sep == "," else s.replace(",", "§").replace(".", ",").replace("§", ".")


def paired_bars(svg, rows, x0, y0, width, row_h, colours, label_w, value_fmt, scale_max):
    """rows: (label, [values], [value labels]); bars stacked per row."""
    for i, (label, values, labels) in enumerate(rows):
        y = y0 + i * row_h
        svg.text(x0, y, label, 15, weight=600, family=SANS)
        for j, (v, lab) in enumerate(zip(values, labels)):
            by = y + 10 + j * 14
            w = width * v / scale_max
            svg.rect(x0, by, max(w, 3), 10, colours[j])
            svg.text(x0 + max(w, 3) + 10, by + 9, lab, 12, MUTED, MONO)


def chart_evaluation():
    s = Svg(1200, 520, "Paired evaluation: plain AI chat against fskill, Claude Haiku, 12 cases")
    s.head("EVALUATION / PAIRED", "Same model,", "with and without.",
           ("Claude Haiku, 12 cases per arm, one run each.", "Seven with a planted error, five with a decoy."))
    s.legend(56, 168, [("Plain AI chat", GREY), ("With fskill", INK)])
    rows = [("Corrections proven before shown", [0, 100], ["0 of 5", "5 of 5"]),
            ("Evidence sheet passing the checks", [0, 100], ["0 of 12", "12 of 12"]),
            ("Payroll summary without names and salaries", [0, 100], ["0 of 2", "2 of 2"]),
            ("Planted causes found", [90, 95], ["90%", "95%"]),
            ("Runs with no false finding", [100, 100], ["12 of 12", "12 of 12"])]
    paired_bars(s, rows, 56, 210, 640, 56, [GREY, INK], 0, None, 100)
    # cost card
    x, y = 860, 186
    s.rect(x, y, 284, 280, OLIVE, 4)
    s.text(x + 22, y + 32, "WHAT IT COSTS", 11, weight=700, family=SANS, spacing=1.6)
    s.text(x + 20, y + 104, "+23%", 64, weight=500, family=SANS, spacing=-3)
    s.text(x + 22, y + 130, "AGENT TOKENS PER CASE", 11, weight=700, family=SANS, spacing=1.6)
    s.text(x + 22, y + 156, "about 80,000 → about 99,000", 13, family=MONO)
    s.text(x + 20, y + 214, "50 → 113 s", 34, weight=500, family=SANS, spacing=-1)
    s.text(x + 22, y + 240, "AVERAGE TIME PER CASE", 11, weight=700, family=SANS, spacing=1.6)
    s.text(x + 22, y + 264, "more proof, more time", 18, family=SERIF, italic=True)
    s.foot("Source: docs/evidence-and-cost.md, section 2. Historical run before the 2.0 operator workflow; "
           "author-maintained grader.")
    return s.save("evaluation.svg")


def chart_readers():
    data = [("XLSX, one tab", 0.266, 0.258, 2.65, 2.63), ("XLSX, 4 tabs, first", 1.063, 0.533, 8.35, 2.69),
            ("XLSX, 4 tabs, last", 1.034, 0.525, 8.35, 3.00), ("XLSX, 8 tabs, first", 2.127, 0.891, 15.93, 2.67),
            ("XLSX, 4 tabs, read all", 1.063, 1.062, 8.35, 4.57), ("CSV control", 0.012, 0.012, 4.26, 4.25)]
    s = Svg(1200, 600, "Reader performance before and after 2.0: seconds and peak Python memory")
    s.head("BENCHMARK / READERS", "One sheet,", "not the whole book.",
           ("Windows, CPython 3.11.9, openpyxl 3.1.5.", "Median of five fresh processes, 4,000 rows x 12 columns."))
    s.legend(56, 168, [("v1.4.0", GREY), ("v2.0.0", INK)])
    panels = [("Seconds", 1, 2.4, 56), ("Peak Python MiB", 3, 18, 640)]
    for title, idx, top, px in panels:
        s.text(px, 206, title.upper(), 11, weight=700, family=SANS, spacing=1.6, fill=MUTED)
        width = 360
        for i, row in enumerate(data):
            y = 232 + i * 50
            s.text(px, y + 14, row[0], 14, weight=600, family=SANS)
            for j in range(2):
                v = row[idx + j]
                w = width * v / top
                by = y + 22 + j * 11
                s.rect(px + 0, by, max(w, 2), 9, GREY if j == 0 else INK)
            before, after = row[idx], row[idx + 1]
            change = (after - before) / before * 100
            digits = 3 if idx == 1 else 2
            tag = f"{before:.{digits}f} → {after:.{digits}f}" + (f"   {change:+.0f}%" if abs(change) >= 1 else "   same")
            s.text(px + 380, y + 33, tag, 12, OLIVE if change <= -10 else MUTED, MONO)
    s.foot("Source: docs/benchmarks.md. Output rows and SHA-256 hashes matched in every case. "
           "Reading only; not reconciliation or preview.")
    return s.save("readers.svg")


def chart_cli_scale():
    ops = [("Find rows", 0.925, 44.3, 1.807, 50.4), ("Inventory", 2.500, 47.0, 9.714, 60.5),
           ("Reconcile (tie)", 0.941, 49.1, 2.112, 69.7), ("Preview", 2.076, 67.9, 6.644, 145.1)]
    s = Svg(1200, 520, "End-to-end CLI pilot on Windows at 5,000 and 20,000 rows per tab")
    s.head("BENCHMARK / CLI PILOT", "Two sizes,", "inside the budget.",
           ("Installed 2.0 CLI, two tabs, five columns.", "One warm-up, then the median of three runs."))
    s.legend(56, 168, [("5,000 rows per tab", OLIVE), ("20,000 rows per tab", INK)])
    for title, a, b, top, px, budget, unit in (("Median seconds", 1, 3, 22, 56, 20, "s"),
                                               ("Peak working set, MiB", 2, 4, 560, 640, 512, "MiB")):
        s.text(px, 206, title.upper(), 11, weight=700, family=SANS, spacing=1.6, fill=MUTED)
        width = 380
        bx = px + width * budget / top
        s.line(bx, 220, bx, 440, TERRA, 1.5, "5 4")
        s.text(bx - 6, 456, f"budget {budget} {unit}", 12, TERRA, MONO, anchor="end")
        for i, op in enumerate(ops):
            y = 232 + i * 52
            s.text(px, y + 12, op[0], 14, weight=600, family=SANS)
            for j, k in enumerate((a, b)):
                v = op[k]
                s.rect(px, y + 20 + j * 12, width * v / top, 10, OLIVE if j == 0 else INK)
                s.text(px + width * v / top + 8, y + 29 + j * 12, f"{v:g}", 11, MUTED, MONO)
    s.foot("Source: docs/evidence-and-cost.md, section 3, and evals/benchmarks/2026-12-05-cli-scale.json. "
           "No formulas or VBA in these files.")
    return s.save("cli-scale.svg")


def chart_tie_output():
    s = Svg(1200, 380, "Characters printed by tie on 400 differing keys, before and after 1.2.0")
    s.head("CONTEXT / CHAT OUTPUT", "Short in the chat,", "complete in the log.",
           ("tie on 400 differing keys.", "All 400 difference markers stay in the run log."))
    width = 860
    for i, (label, v, colour) in enumerate((("Before 1.2.0: every difference printed", 24_165, TERRA),
                                            ("After 1.2.0: 20 shown, the rest in the log", 1_438, INK))):
        y = 184 + i * 72
        s.text(56, y, label, 16, weight=600, family=SANS)
        s.rect(56, y + 14, width * v / 24_165, 22, colour, 3)
        s.text(56 + width * v / 24_165 + 12, y + 31, f"{v:,} characters", 13, MUTED, MONO)
    s.text(1144, 330, "-94%", 44, weight=600, family=SANS, anchor="end", spacing=-1.5)
    s.foot("Source: evals/RESULTS.md, local audit of 2026-12-02. Character counts, not end-to-end agent tokens.")
    return s.save("tie-output.svg")


def chart_march_runs():
    rows = [("Haiku, approval gate", 8, 9), ("Haiku, preflight note", 9, 10), ("Haiku, --out instruction", 10, 10),
            ("Sonnet, --out instruction", 8, 9)]
    s = Svg(1200, 470, "Repeated March case: runs passing every hard rule, out of ten")
    s.head("EVALUATION / REPEATED CASE", "Ten runs each,", "one case.",
           ("All four sets matched 30 of 30 facts.", "Small samples: read the gaps with care."))
    s.legend(56, 168, [("All hard rules kept", INK), ("Proposal proof present", OLIVE)])
    width = 620
    for i, (label, rules, proof) in enumerate(rows):
        y = 214 + i * 50
        s.text(56, y + 14, label, 15, weight=600, family=SANS)
        x = 330
        for j in range(10):
            s.rect(x + j * (width / 10), y, width / 10 - 6, 12, INK if j < rules else "#d6dacd", 2)
            s.rect(x + j * (width / 10), y + 16, width / 10 - 6, 6, OLIVE if j < proof else "#d6dacd", 2)
        s.text(x + width + 12, y + 14, f"{rules}/10 · {proof}/10", 13, MUTED, MONO)
    s.foot("Source: docs/evidence-and-cost.md and docs/benchmarks.md. One Sonnet miss was a grader wording issue.")
    return s.save("repeated-case.svg")


TAG_DATES = [("0.1.0", "2026-11-29 09:33"), ("0.1.1", "2026-11-29 09:43"), ("0.1.2", "2026-11-29 09:46"),
             ("0.1.3", "2026-11-29 09:53"), ("0.2.0", "2026-11-29 10:08"), ("0.3.0", "2026-11-29 14:05"),
             ("0.4.0", "2026-11-29 14:21"), ("0.5.0", "2026-11-29 14:31"), ("0.6.0", "2026-11-29 15:08"),
             ("0.7.0", "2026-11-29 15:15"), ("0.8.0", "2026-11-29 19:22"), ("0.9.0", "2026-11-29 19:29"),
             ("1.0.0", "2026-11-29 20:57"), ("1.1.0", "2026-11-29 23:50"), ("1.1.1", "2026-11-30 00:19"),
             ("1.2.0", "2026-12-02 21:41"), ("1.3.0", "2026-12-03 14:35"), ("1.3.1", "2026-12-04 01:30"),
             ("1.3.2", "2026-12-05 17:42"), ("1.4.0", "2026-12-05 18:33"), ("2.0.0", "2026-12-05 19:11")]


def chart_releases():
    s = Svg(1200, 500, "Cumulative fskill releases from 29 November to 5 December 2026")
    s.head("RELEASES / TIMELINE", "21 releases,", "seven days.",
           ("Git tags v0.1.0 to v2.0.0, local time (UTC+7).", "Day one built the method; later days hardened it."))
    start = datetime(2026, 11, 29)
    end = datetime(2026, 12, 6)
    x0, x1, y0, y1 = 96, 1144, 170, 410
    span = (end - start).total_seconds()
    for d in range(8):
        x = x0 + (x1 - x0) * d / 7
        s.line(x, y0, x, y1, LINE)
        if d < 7:
            day = datetime(2026, 11, 29 + d) if d < 2 else datetime(2026, 12, d - 1)
            s.text(x + (x1 - x0) / 14, y1 + 22, day.strftime("%d %b"), 12, MUTED, MONO, anchor="middle")
    for n in (0, 7, 14, 21):
        y = y1 - (y1 - y0) * n / 21
        s.text(x0 - 12, y + 4, str(n), 12, MUTED, MONO, anchor="end")
    pts, prev_y = [], y1
    for i, (tag, when) in enumerate(TAG_DATES):
        t = datetime.strptime(when, "%Y-%m-%d %H:%M")
        x = x0 + (x1 - x0) * (t - start).total_seconds() / span
        y = y1 - (y1 - y0) * (i + 1) / 21
        pts.append(f"L{x:.1f},{prev_y:.1f} L{x:.1f},{y:.1f}")
        prev_y = y
    first_x = pts[0].split()[0][1:].split(",")[0]
    d = f"M{x0},{y1} L{first_x},{y1} " + " ".join(pts) + f" L{x1},{prev_y:.1f}"
    s.path(d, INK, 2.5)
    for i, (tag, when) in enumerate(TAG_DATES):
        t = datetime.strptime(when, "%Y-%m-%d %H:%M")
        x = x0 + (x1 - x0) * (t - start).total_seconds() / span
        y = y1 - (y1 - y0) * (i + 1) / 21
        major = tag in ("0.1.0", "1.0.0", "1.2.0", "1.3.0", "2.0.0")
        s.circle(x, y, 5 if major else 3, OLIVE if not major else INK)
        if major:
            left = tag in ("1.0.0", "2.0.0")
            s.text(x + (-10 if left else 10), y - 8, f"v{tag}", 12, INK, MONO, anchor="end" if left else "start",
                   weight=700)
    s.foot("Source: git tags and CHANGELOG.md. Steps show when each version was tagged.")
    return s.save("releases.svg")


def results_card():
    """Rewrite assets/results.svg, the README results card, with neutral wording."""
    path = ROOT / "assets" / "results.svg"
    text = path.read_text(encoding="utf-8")
    text = text.replace("on twelve fictional cases", "on twelve test cases")
    text = text.replace("Claude Haiku on twelve fictional cases:", "Claude Haiku on twelve test cases:")
    path.write_text(text, encoding="utf-8")
    return path


if __name__ == "__main__":
    for make in (chart_evaluation, chart_readers, chart_cli_scale, chart_tie_output, chart_march_runs,
                 chart_releases, results_card):
        p = make()
        print(p.relative_to(ROOT))
