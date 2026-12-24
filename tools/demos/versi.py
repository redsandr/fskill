"""Release-history demo: what each group of releases added for the user.

Dates and features follow CHANGELOG.md. Add a row to MILESTONES when a release changes what users get.

    python tools/demos/versi.py [output.gif]
"""
from common import (CREAM, EDGE, INK, INK_2, LIME, MUTED, VERSION, W, card, ease_in_out, fade_out, mix, progress, save,
                    text)

# (version, date, what users got)
MILESTONES = [
    ("0.1", "29 Nov", "Every figure has a source"),
    ("0.3", "29 Nov", "Preview before any change"),
    ("0.8", "29 Nov", "Askboss: approve the plan first"),
    ("2.0", "5 Dec", "A person applies the fix, not the AI"),
    ("2.1", "19 Dec", "Every job ends with an evidence sheet"),
    ("2.2", "20 Dec", "Faster on large files"),
    ("2.2.1", "25 Dec", "Replies you can scan"),
]
STEP = 1.5
END = 1.0 + STEP * len(MILESTONES) + 3.5


def frame(t, img, draw):
    draw.ellipse((48, 27, 58, 37), fill=LIME)
    text(draw, (68, 32), f"fskill {VERSION}", 18, MUTED, family="bold")
    text(draw, (48, 88), "What each release added", 40, CREAM, progress(t, 0, 0.5), family="bold")
    text(draw, (W - 48, 92), "2026", 24, MUTED, progress(t, 0, 0.5), anchor="rm")
    pos = max(0.0, min(len(MILESTONES) - 1, (t - 1.0) / STEP))
    draw.line((68, 164, 68, 164 + 62 * (len(MILESTONES) - 1)), fill=EDGE, width=4)
    if t > 1:
        draw.line((68, 164, 68, 164 + 62 * pos), fill=LIME, width=4)
    for i, (version, day, what) in enumerate(MILESTONES):
        k, y = progress(t, 1.0 + i * STEP, 0.5, ease_in_out), 164 + i * 62
        now = k and (t < 1.0 + (i + 1) * STEP or i == len(MILESTONES) - 1)
        draw.ellipse((57, y - 11, 79, y + 11), fill=mix(EDGE, LIME, k))
        if now:
            card(draw, (100, y - 28, W - 48, y + 28), k, edge=LIME, radius=10)
        bg = INK_2 if now else INK
        text(draw, (120, y), version, 28, LIME, k, bg, "bold")
        text(draw, (240, y), what, 28, CREAM, k, bg)
        text(draw, (W - 72, y), day, 22, MUTED, k, bg, anchor="rm")
    fade_out(img, t, END)


if __name__ == "__main__":
    save(frame, END, "demo-versions.gif")
