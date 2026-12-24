"""Askboss demo: a big request becomes a to-do list that the user changes and approves before any work.

    python tools/demos/askboss.py [output.gif]
"""
from common import (CREAM, EDGE, INK, INK_2, LIME, MUTED, ROW, TERRA, button, card, fade_out, font, mix,
                    progress, save, story, text, tick)

S = [(0.0, "A big job: prepare the November close."), (3.4, "Askboss shows the plan. No work has started."),
     (7.4, "You change it in plain words."), (12.6, "Only what you approved gets done.")]
END = 19.5
OK = 13.8
TASKS = [("Check opening balances", 3.8, 15.0), ("Reconcile 4 bank accounts", 4.1, 15.9), ("Accruals", 4.4, 16.8),
         ("Build a KPI dashboard", 4.7, None), ("Check petty cash", 10.6, 17.7)]


def bubble(draw, t, at, y, lines, mine=True):
    k = progress(t, at, 0.5)
    if k:
        box = (48, y, 476, y + 28 + 34 * len(lines))
        draw.rounded_rectangle(box, radius=14, fill=mix(INK, CREAM if mine else ROW, k))
        for i, line in enumerate(lines):
            text(draw, (70, y + 31 + i * 34), line, 24, INK if mine else CREAM, k, CREAM if mine else ROW)


def frame(t, img, draw):
    story(draw, t, S, ["Request", "Draft plan", "Your changes", "Approved work"])
    bubble(draw, t, 0.6, 150, ["“fskill askboss: help me", "prepare the November close”"])
    bubble(draw, t, 7.8, 270, ["“Drop the dashboard.", "Add a petty cash check.”"])
    k = progress(t, 3.4, 0.5)
    card(draw, (504, 140, 1072, 548), k, edge=LIME if t > OK else EDGE)
    text(draw, (532, 174), "Approved" if t > OK else "To-do list, draft", 22, LIME if t > OK else MUTED, k, INK_2, "bold")
    for i, (name, at, finish) in enumerate(TASKS):
        ki, y = progress(t, at, 0.5), 202 + i * 66
        if not ki:
            continue
        gone = progress(t, 9.6, 0.5) if finish is None else 0
        new = i == 4 and t < OK
        draw.rounded_rectangle((520, y, 1056, y + 56), radius=9, fill=mix(INK_2, ROW, ki),
                               outline=mix(INK_2, LIME if new else ROW, ki), width=2)
        colour = mix(CREAM, "#667067", gone)
        text(draw, (584, y + 28), name, 25, colour, ki, INK_2)
        if gone:
            draw.line((584, y + 30, 584 + font("medium", 25).getlength(name) * gone, y + 30), fill=TERRA, width=3)
            text(draw, (1040, y + 28), "Dropped", 20, TERRA, gone, ROW, anchor="rm")
        else:
            draw.ellipse((538, y + 14, 566, y + 42), outline=mix(INK_2, MUTED, ki), width=2)
            if finish:
                tick(draw, 552, y + 28, progress(t, finish, 0.4), bg=ROW)
        if new:
            text(draw, (1040, y + 28), "Added", 20, LIME, ki, ROW, anchor="rm")
    if 12.4 < t:
        button(draw, (48, 392, 300, 456), "Approve", t, OK)
    k = progress(t, 18.0, 0.4)
    text(draw, (48, 512), "Your Excel file: unchanged", 25, LIME, k, family="bold")
    fade_out(img, t, END)


if __name__ == "__main__":
    save(frame, END, "demo-askboss.gif")
