"""Meeting demo: the same question to an ordinary AI chat and to fskill.

    python tools/demos/rapat.py [output.gif]
"""
from common import (CREAM, INK, INK_2, LIME, MUTED, ROW, TERRA, between, card, fade_out, mix, pill, progress, save,
                    story, text)

S = [(0.0, "Meeting in 10 minutes. Is this total right?"), (4.0, "A chat gives advice. fskill gives the rows."),
     (11.0, "Now you know what to say in the meeting.")]
END = 16.5
ADVICE = ["Check the sales account.", "Some rows may be duplicates.", "Can you send totals by branch?"]


def frame(t, img, draw):
    story(draw, t, S, ["Question", "Two answers", "Ready"])
    k = progress(t, 0.5, 0.5)
    draw.rounded_rectangle((48, 134, 1072, 202), radius=14, fill=mix(INK, CREAM, k))
    text(draw, (74, 168), "“Please check May sales before my meeting.”", 27, INK, k, CREAM)
    k = between(t, 1.4, 4.0)
    card(draw, (48, 222, 1072, 548), k)
    text(draw, (560, 330), "May sales in the ledger", 28, MUTED, k, INK_2, anchor="mm")
    text(draw, (560, 408), "Rp412,860,000", 72, CREAM, k, INK_2, "bold", "mm")
    for x0, x1, name, at in ((48, 456, "Ordinary AI chat", 4.0), (480, 1072, "With fskill", 5.8)):
        ours = x0 > 48
        k = progress(t, at, 0.5)
        card(draw, (x0, 222, x1, 548), k, edge=LIME if ours else "#39423b")
        text(draw, (x0 + 26, 256), name, 22, LIME if ours else MUTED, k, INK_2, "bold")
    for i, line in enumerate(ADVICE):
        text(draw, (74, 316 + i * 62), line, 24, CREAM, progress(t, 4.3 + i * 0.4, 0.5), INK_2)
    text(draw, (74, 518), "Example reply", 18, MUTED, progress(t, 4.6, 0.5), INK_2)
    k = progress(t, 6.4, 0.5)
    text(draw, (506, 308), "No. It is Rp5,760,000 too high.", 32, CREAM, k, INK_2, "bold")
    text(draw, (506, 350), "One sale on 14 May is recorded twice.", 24, CREAM, progress(t, 7.2, 0.5), INK_2)
    for i, row in enumerate(("JU-0302", "JU-0303")):
        ki, y = progress(t, 8.0 + i * 0.4, 0.5), 380 + i * 52
        if not ki:
            continue
        draw.rounded_rectangle((506, y, 1046, y + 44), radius=8, fill=mix(INK_2, mix(ROW, TERRA, 0.3 * i), ki))
        text(draw, (522, y + 22), row, 22, LIME, ki, INK_2, "bold")
        text(draw, (640, y + 22), "South branch", 22, CREAM, ki, INK_2)
        text(draw, (1030, y + 22), "Rp5,760,000", 22, CREAM, ki, INK_2, "bold", "rm")
    text(draw, (506, 518), "Cashier report: one sale, not two.", 22, MUTED, progress(t, 9.2, 0.5), INK_2)
    pill(draw, 1046, 256, "Fix ready to approve", LIME, progress(t, 11.4, 0.5))
    fade_out(img, t, END)


if __name__ == "__main__":
    save(frame, END, "demo-meeting.gif")
