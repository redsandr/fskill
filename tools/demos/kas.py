"""Petty cash demo: one receipt never reached the ledger.

    python tools/demos/kas.py [output.gif]
"""
from common import (CREAM, INK, INK_2, LIME, MUTED, ROW, TERRA, between, card, cross, ease_in_out, fade_out, mix, pill,
                    progress, rp, save, story, text, tick)

S = [(0.0, "Petty cash is off by Rp250,000."), (3.6, "fskill matches every receipt to the ledger."),
     (10.0, "It drafts the missing entry and tests it.")]
END = 16.5
ITEMS = [("KK-015", "Photocopies", 45_000), ("KK-016", "Paper", 120_000), ("KK-017", "Water and gas", 250_000),
         ("KK-018", "Parking", 15_000), ("KK-019", "Cleaning", 80_000)]


def frame(t, img, draw):
    story(draw, t, S, ["Question", "Missing receipt", "Tested fix"])
    k = between(t, 0.3, 3.6)
    for i, (name, amount) in enumerate((("Receipts", 1_976_000), ("Ledger", 1_726_000))):
        x, ki = 48 + i * 524, k * progress(t, 0.4 + i * 0.5, 0.5)
        card(draw, (x, 180, x + 500, 440), ki)
        text(draw, (x + 36, 262), name, 28, MUTED, ki, INK_2)
        text(draw, (x + 36, 336), rp(amount), 56, CREAM if i == 0 else TERRA, ki, INK_2, "bold")
    k = between(t, 3.6, 10.0)
    if k:
        for x, name in ((48, "Receipts"), (632, "Ledger")):
            card(draw, (x, 140, x + 440, 548), k)
            text(draw, (x + 24, 170), name, 22, MUTED, k, INK_2)
        for i, (no, what, amount) in enumerate(ITEMS):
            y, ki = 194 + i * 69, k * progress(t, 3.8 + i * 0.12, 0.4)
            miss = no == "KK-017"
            hit = progress(t, 5.0 + i * 0.5, 0.4, ease_in_out)
            tint = mix(ROW, TERRA, 0.38 * hit) if miss else ROW
            draw.rounded_rectangle((64, y, 472, y + 58), radius=8, fill=mix(INK_2, tint, ki))
            text(draw, (80, y + 29), no, 21, LIME if miss and hit > .5 else MUTED, ki, INK_2, "bold")
            text(draw, (170, y + 29), what, 22, CREAM, ki, INK_2)
            text(draw, (456, y + 29), f"{amount:,}", 22, CREAM, ki, INK_2, "bold", "rm")
            if miss:
                if hit:
                    draw.rounded_rectangle((648, y, 1056, y + 58), radius=8, outline=mix(INK_2, TERRA, k * hit), width=2)
                    text(draw, (852, y + 29), "Not in the ledger", 23, TERRA, k * hit, INK_2, "bold", "mm")
                    cross(draw, 552, y + 29, k * hit)
            else:
                draw.rounded_rectangle((648, y, 1056, y + 58), radius=8, fill=mix(INK_2, ROW, ki))
                text(draw, (664, y + 29), what, 22, CREAM, ki, INK_2)
                text(draw, (1040, y + 29), f"{amount:,}", 22, CREAM, ki, INK_2, "bold", "rm")
                if hit:
                    draw.line((492, y + 29, 492 + 120 * hit, y + 29), fill=mix(INK, LIME, k), width=3)
                    tick(draw, 552, y + 29, k * hit)
    k = progress(t, 10.0, 0.5)
    if k:
        card(draw, (48, 140, 1072, 330), k)
        text(draw, (80, 178), "Proposed entry for KK-017", 22, MUTED, k, INK_2)
        for i, (side, account) in enumerate((("Debit", "Household supplies"), ("Credit", "Petty cash"))):
            ki = progress(t, 10.5 + i * 0.4, 0.4)
            text(draw, (80, 228 + i * 54), side, 26, LIME, ki, INK_2, "bold")
            text(draw, (190, 228 + i * 54), account, 28, CREAM, ki, INK_2)
            text(draw, (1040, 228 + i * 54), "Rp250,000", 28, CREAM, ki, INK_2, "bold", "rm")
        for i, line in enumerate(("Receipts and ledger now agree, on a copy", "The books still balance",
                                  "The original file is unchanged")):
            ki = progress(t, 11.8 + i * 0.6, 0.4)
            tick(draw, 68, 376 + i * 48, ki, bg=INK)
            text(draw, (100, 376 + i * 48), line, 26, CREAM, ki)
        pill(draw, 1072, 424, "Waiting for your approval", LIME, progress(t, 13.8, 0.5), 23)
    fade_out(img, t, END)


if __name__ == "__main__":
    save(frame, END, "demo.gif")
