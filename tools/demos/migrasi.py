"""Migration demo: can the team move to the new workbook without changing the reported totals?

    python tools/demos/migrasi.py [output.gif]
"""
from common import (CREAM, INK_2, LIME, MUTED, TERRA, between, card, cross, ease_in_out, fade_out, mix, pill,
                    progress, save, story, text, tick)

S = [(0.0, "Can we switch to the new Excel file?"), (3.6, "fskill compares every total, old against new."),
     (8.4, "It finds the one sale that was left out."), (13.2, "Checked again: all six totals match.")]
END = 19.0
MONTHS, BRANCHES = ("January", "February", "March"), ("North", "South")


def grid(t, draw, k):
    for c, name in enumerate(MONTHS):
        text(draw, (344 + c * 294, 164), name, 24, MUTED, k, anchor="mm")
    for r, branch in enumerate(BRANCHES):
        y = 190 + r * 120
        text(draw, (48, y + 50), branch, 26, CREAM, k, family="bold")
        for c in range(3):
            n = r * 3 + c
            bad = (r, c) == (1, 1)
            on = progress(t, 4.4 + n * 0.45, 0.4)
            fixed = progress(t, 14.0, 0.6, ease_in_out) if bad else 0
            x = 204 + c * 294
            edge = mix("#39423b", mix(TERRA, LIME, fixed) if bad else LIME, on)
            card(draw, (x, y, x + 280, y + 100), k, edge=edge)
            if bad and fixed < 0.5:
                cross(draw, x + 38, y + 50, k * on)
                text(draw, (x + 66, y + 50), "Rp4,330,500 short", 21, TERRA, k * on, INK_2, "bold")
            else:
                shown = fixed if bad else on
                tick(draw, x + 38, y + 50, k * shown)
                text(draw, (x + 66, y + 50), "Match", 25, CREAM, k * shown, INK_2)


def frame(t, img, draw):
    story(draw, t, S, ["Question", "Compare", "Cause", "Decision"])
    k = between(t, 0.3, 3.6)
    for i, (name, note) in enumerate((("Old workbook", "Slow, but trusted"), ("New workbook", "Fast. Is it right?"))):
        x, ki = 48 + i * 524, k * progress(t, 0.4 + i * 0.5, 0.5)
        card(draw, (x, 180, x + 500, 440), ki, edge=LIME if i else "#39423b")
        text(draw, (x + 36, 276), name, 44, CREAM, ki, INK_2, "bold")
        text(draw, (x + 36, 342), note, 28, MUTED, ki, INK_2)
    k = progress(t, 3.6, 0.5)
    if k:
        grid(t, draw, k)
    k = between(t, 8.4, 13.2)
    if k:
        card(draw, (48, 440, 1072, 548), k, edge=TERRA)
        text(draw, (76, 474), "Daily sheet, row 90", 23, LIME, k, INK_2, "bold")
        text(draw, (76, 514), "South, 14 February", 25, CREAM, k, INK_2)
        text(draw, (700, 494), "Rp4,330,500", 34, CREAM, k * progress(t, 9.4, 0.5), INK_2, "bold", "rm")
        pill(draw, 1048, 494, "Not in the new workbook", TERRA, k * progress(t, 10.2, 0.5), 21)
    k = progress(t, 15.0, 0.5)
    if k:
        card(draw, (48, 440, 1072, 548), k, edge=LIME)
        text(draw, (76, 494), "6 of 6 totals match on a copy.", 30, CREAM, k, INK_2, "bold")
        pill(draw, 1048, 494, "The team decides to switch", LIME, progress(t, 16.2, 0.5), 23)
    fade_out(img, t, END)


if __name__ == "__main__":
    save(frame, END, "demo-terminal-migration.gif")
