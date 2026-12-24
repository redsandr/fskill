"""Main demo: the bank and the ledger differ; fskill finds the rows, tests the fix, a person applies it.

    python tools/demos/hero.py [output.gif]
"""
from common import (CREAM, INK_2, LIME, MUTED, ROW, TERRA, between, button, card, ease_in_out, fade_out, mix, pill,
                    progress, rp, save, story, text, tick)

S = [(0.0, "The bank and the books don't match. Why?"), (4.0, "fskill finds the exact rows."),
     (10.0, "It tests the fix on a copy first."), (15.0, "Nothing changes until a person approves.")]
END = 21.0
LEFT = (48, 140, 716, 540)
RIGHT = (740, 140, 1072, 540)
ROWS = [("213", "27 Nov", "Rent received", 1_800_000), ("214", "28 Nov", "Customer transfer", 2_640_000),
        ("217", "28 Nov", "Customer transfer", 2_640_000)]


def difference(t, draw):
    card(draw, RIGHT, progress(t, 0.6, 0.5), edge=LIME if t > 13.2 else "#39423b")
    k = progress(t, 1.8, 0.6)
    a, b = progress(t, 11.2, 0.9, ease_in_out), progress(t, 12.6, 0.6, ease_in_out)
    value = round(2_640_000 * (1 - a) + 15_000 * (1 - b))
    colour = mix(TERRA, LIME, b)
    x = (RIGHT[0] + RIGHT[2]) / 2
    text(draw, (x, 250), "Difference", 24, MUTED, k, INK_2, anchor="mm")
    text(draw, (x, 318), rp(value), 44, colour, k, INK_2, "bold", "mm")
    note = "" if t < 11.2 else "on the copy" if t < 18.4 else "in the ledger"
    text(draw, (x, 376), note, 22, MUTED, progress(t, 11.2, 0.5), INK_2, anchor="mm")


def frame(t, img, draw):
    story(draw, t, S, ["Question", "Cause", "Tested fix", "Your decision"])
    difference(t, draw)
    k = between(t, 0.3, 4.0)
    for i, (name, amount) in enumerate((("Bank statement", 182_345_000), ("Ledger", 185_000_000))):
        ki = k * progress(t, 0.4 + i * 0.5, 0.5)
        y = 140 + i * 208
        card(draw, (48, y, 716, y + 192), ki)
        text(draw, (80, y + 62), name, 26, MUTED, ki, INK_2)
        text(draw, (80, y + 122), rp(amount), 52, CREAM, ki, INK_2, "bold")
    k = between(t, 4.0, 10.0)
    if k:
        card(draw, LEFT, k)
        text(draw, (76, 172), "Ledger", 22, MUTED, k, INK_2)
        for i, (row, day, what, amount) in enumerate(ROWS):
            ki, y = k * progress(t, 4.3 + i * 0.25, 0.4), 196 + i * 78
            hot = progress(t, 5.8, 0.6) if i else 0
            draw.rounded_rectangle((68, y, 696, y + 66), radius=9, fill=mix(INK_2, mix(ROW, TERRA, hot * 0.32), ki))
            text(draw, (84, y + 33), f"Row {row}", 22, mix(MUTED, LIME, hot), ki, INK_2, "bold")
            text(draw, (184, y + 33), day, 22, CREAM, ki, INK_2)
            text(draw, (276, y + 33), what, 22, CREAM, ki, INK_2)
            text(draw, (680, y + 33), rp(amount), 24, CREAM, ki, INK_2, "bold", "rm")
        kt = k * progress(t, 6.3, 0.5)
        pill(draw, 696, 172, "Recorded twice. The bank has it once.", TERRA, kt)
        kf = k * progress(t, 7.8, 0.5)
        if kf:
            draw.rounded_rectangle((68, 446, 696, 512), radius=9, outline=mix(INK_2, TERRA, kf), width=2)
            text(draw, (84, 479), "Bank fee  Rp15,000", 24, CREAM, kf, INK_2)
            pill(draw, 684, 479, "Missing from the ledger", TERRA, kf)
    k = between(t, 10.0, 15.0)
    if k:
        card(draw, LEFT, k)
        text(draw, (76, 176), "Proposed fix", 22, MUTED, k, INK_2)
        for i, (what, amount, at) in enumerate((("Undo the second transfer", "- Rp2,640,000", 11.2),
                                                ("Record the bank fee", "- Rp15,000", 12.6))):
            y, ki = 206 + i * 104, k * progress(t, 10.3 + i * 0.4, 0.4)
            draw.rounded_rectangle((68, y, 696, y + 88), radius=9, fill=mix(INK_2, ROW, ki))
            text(draw, (92, y + 44), what, 26, CREAM, ki, INK_2)
            text(draw, (640, y + 44), amount, 26, LIME, ki, INK_2, "bold", "rm")
            tick(draw, 668, y + 44, k * progress(t, at, 0.4), bg=ROW)
        kt = k * progress(t, 13.4, 0.5)
        text(draw, (76, 474), "Your original file has not been touched.", 26, LIME, kt, INK_2)
    k = progress(t, 15.0, 0.5)
    if k:
        card(draw, LEFT, k)
        text(draw, (80, 190), "ledger.xlsx", 30, CREAM, k, INK_2, "bold")
        done = t > 18.4
        text(draw, (80, 238), "Corrected, with a backup of the original" if done else "Original, unchanged", 24,
             LIME if done else MUTED, k, INK_2)
        if t > 15.8:
            button(draw, (80, 300, 420, 370), "Approve and apply", t, 18.0)
        for i, line in enumerate(("Every figure points to its row.", "A person applies the change, not the AI.")):
            ki = progress(t, 18.6 + i * 0.4, 0.4)
            tick(draw, 94, 430 + i * 50, ki)
            text(draw, (122, 430 + i * 50), line, 24, CREAM, ki, INK_2)
    fade_out(img, t, END)


if __name__ == "__main__":
    save(frame, END, "demo-hero.gif")
