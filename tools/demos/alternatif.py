"""Combination demos: fskill working alongside other finance and spreadsheet tools.

Each GIF follows one job through two tools and ends with what the team keeps. The other tools are plain
panels labelled by name, never copies of their interfaces, and only with capabilities their own
documentation describes (December 2026). The cases and amounts are the ones used by the other demos.

    python tools/demos/alternatif.py [output folder]
"""
import sys
from pathlib import Path

from common import (CREAM, EDGE, INK_2, LIME, MUTED, ROOT, TERRA, card, fade_out, font, progress, render, story, text,
                    wrap)

END = 15.0
AT = (0.0, 4.4, 9.4)
WIDTH, GAP = 325, 24.5

# sentences for the three scenes, step labels, then per panel: name, big line, its colour, smaller lines
SCENES = {
    "demo-alt-claude-excel": (
        ["Claude for Excel explains the workbook.", "fskill checks it against the old file.",
         "You keep working, on figures you can trust."],
        ["Explain", "Check", "Result"],
        [("Claude for Excel", "Rp127,043,500", CREAM, ["South, February", "The formula is fine. The data comes from the Daily sheet."]),
         ("fskill", "Rp4,330,500", TERRA, ["is missing: row 90", "A 14 February sale is only in the old workbook."]),
         ("What you keep", "Rp0 left", LIME, ["Fixed copy, with proof", "Ready for you to approve."])]),
    "demo-alt-copilot": (
        ["Copilot builds the summary.", "fskill checks it before you send it.", "The chart you send comes with proof."],
        ["Build", "Check", "Send"],
        [("Copilot in Excel", "Sales by branch", CREAM, ["January to March", "A table and a chart on a new sheet."]),
         ("fskill", "South is short", TERRA, ["Rp4,330,500 missing", "Row 90 was left out of the summary."]),
         ("What you send", "Rp0 left", LIME, ["Summary fixed", "Every number points to its row."])]),
    "demo-alt-finance-plugin": (
        ["fskill finds why the bank doesn't match.", "The plugin prepares the paperwork.",
         "A person checks it, then it is applied."],
        ["Find", "Prepare", "Approve"],
        [("fskill", "Rp2,655,000 off", TERRA, ["Two causes found", "A transfer recorded twice and a missing bank fee."]),
         ("Finance & Accounting", "Reconciliation", CREAM, ["Workpaper and entries", "The plugin drafts both for review."]),
         ("What you keep", "Rp0 left", LIME, ["Entries tested", "Paperwork and proof stay together."])]),
    "demo-alt-power-query": (
        ["Power Query combines the monthly files.", "fskill finds what the ledger is missing.",
         "Next month: refresh, then check again."],
        ["Combine", "Check", "Repeat"],
        [("Power Query", "3 files, 1 table", CREAM, ["Petty cash by branch", "The original file and row are kept."]),
         ("fskill", "Rp250,000", TERRA, ["is missing: KK-017", "Row 18 of the original file, not in the ledger."]),
         ("What you keep", "Rp0 left", LIME, ["Entry tested", "The same query works again in May."])]),
}


def make_frame(scene):
    sentences, steps, panels = scene

    def frame(t, img, draw):
        story(draw, t, list(zip(AT, sentences)), steps)
        for i, (name, big, colour, lines) in enumerate(panels):
            x, at = 48 + i * (WIDTH + GAP), AT[i]
            active = t >= at and (i == 2 or t < AT[i + 1])
            k = progress(t, at + 0.2, 0.5)
            card(draw, (x, 150, x + WIDTH, 540), max(k, 0.35 * progress(t, 0.1, 0.4)), edge=LIME if active else EDGE)
            text(draw, (x + 26, 190), name, 24, LIME if name == "fskill" else MUTED, k, INK_2, "bold")
            text(draw, (x + 26, 282), big, 33, colour, progress(t, at + 0.9, 0.5), INK_2, "bold")
            text(draw, (x + 26, 344), lines[0], 24, CREAM, progress(t, at + 1.5, 0.5), INK_2)
            for j, line in enumerate(wrap(lines[1], font("sans", 23), WIDTH - 50)):
                text(draw, (x + 26, 396 + j * 33), line, 23, MUTED, progress(t, at + 2.0, 0.5), INK_2, "sans")
        fade_out(img, t, END)
    return frame


def render_scene(name, folder):
    return render(make_frame(SCENES[name]), END, Path(folder) / f"{name}.gif")


if __name__ == "__main__":
    for name in SCENES:
        path, n = render_scene(name, sys.argv[1] if len(sys.argv) > 1 else ROOT / "assets")
        print(f"{path.name}: {n} frames, {path.stat().st_size // 1024} KB")
