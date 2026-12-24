"""Opening demo: what fskill is for and how to use it, in four steps.

    python tools/demos/mulai.py [output.gif]
"""
from common import (CREAM, EDGE, INK, INK_2, LIME, MUTED, ROW, TERRA, between, card, fade_out, font, mix, pill,
                    progress, save, story, text, tick)

S = [(0.0, "What can you ask fskill?"), (5.0, "Add fskill to your AI agent, once."),
     (9.0, "Then ask in your own words."), (14.0, "Get the answer, the rows and a tested fix.")]
END = 22.0
USES = [("Bank reconciliation", "Why don't they match?"), ("Journals", "What is recorded wrong?"),
        ("Month-end close", "What is still open?"), ("Reports", "Can I present this?"),
        ("Budget and forecast", "What is it based on?"), ("New Excel file", "Can the team switch?")]
COMMAND = "npx skills add redsandr/fskill -g"
QUESTION = "The bank and our ledger don't match. Where is the difference?"


def typed(t, start, words, cps):
    return words[:max(0, int((t - start) * cps))]


def frame(t, img, draw):
    story(draw, t, S, ["What it is for", "Install", "Ask", "Answer"])
    k = between(t, 0.3, 5.0)
    for i, (name, ask) in enumerate(USES):
        ki = k * progress(t, 0.5 + i * 0.3, 0.5)
        x, y = 48 + (i % 3) * 349.5, 150 + (i // 3) * 198
        card(draw, (x, y, x + 325, y + 178), ki)
        text(draw, (x + 26, y + 68), name, 27, LIME, ki, INK_2, "bold")
        text(draw, (x + 26, y + 114), ask, 23, CREAM, ki, INK_2)
    k = between(t, 5.0, 9.0)
    if k:
        card(draw, (48, 170, 1072, 330), k)
        line = typed(t, 5.4, COMMAND, 22)
        text(draw, (84, 250), "$", 34, LIME, k, INK_2, "mono_bold")
        text(draw, (124, 250), line, 34, CREAM, k, INK_2, "mono")
        if t < 7.4:
            x = 128 + font("mono", 34).getlength(line)
            draw.rectangle((x, 232, x + 14, 268), fill=mix(INK_2, LIME, k))
        x = 48
        for i, name in enumerate(("Claude Code", "Codex", "OpenCode", "and more")):
            ki = k * progress(t, 7.2 + i * 0.2, 0.4)
            w = font("medium", 25).getlength(name) + 48
            draw.rounded_rectangle((x, 370, x + w, 424), radius=27, fill=mix(INK, ROW, ki), outline=mix(INK, EDGE, ki))
            text(draw, (x + w / 2, 397), name, 25, CREAM, ki, ROW, anchor="mm")
            x += w + 16
        text(draw, (48, 478), "ChatGPT: upload the zip from Releases. Works on Excel and CSV files.", 25, MUTED, k * progress(t, 7.8, 0.4))
    k = between(t, 9.0, 14.0)
    if k:
        for i, name in enumerate(("bank-november.xlsx", "ledger.xlsx")):
            ki, x = k * progress(t, 9.3 + i * 0.3, 0.4), 48 + i * 400
            card(draw, (x, 160, x + 376, 236), ki)
            draw.rounded_rectangle((x + 22, 180, x + 50, 216), radius=4, outline=mix(INK_2, LIME, ki), width=3)
            text(draw, (x + 70, 198), name, 25, CREAM, ki, INK_2)
        draw.rounded_rectangle((48, 270, 1072, 360), radius=16, fill=mix(INK, CREAM, k))
        text(draw, (78, 315), typed(t, 10.0, QUESTION, 30), 29, INK, k, CREAM)
        for i, line in enumerate(("Reads your files", "Matches every amount", "Leaves the originals alone")):
            ki = k * progress(t, 12.2 + i * 0.35, 0.4)
            tick(draw, 64, 406 + i * 50, ki, bg=INK)
            text(draw, (96, 406 + i * 50), line, 26, CREAM, ki)
    k = progress(t, 14.0, 0.5)
    if k:
        card(draw, (48, 140, 1072, 548), k, edge=LIME)
        text(draw, (80, 188), "The ledger is Rp2,655,000 too high.", 34, CREAM, k, INK_2, "bold")
        for i, (label, what, amount) in enumerate((("Row 217", "Transfer recorded twice", "Rp2,640,000"),
                                                   ("Missing", "Bank fee, 30 November", "Rp15,000"))):
            ki, y = progress(t, 15.0 + i * 0.7, 0.5), 226 + i * 74
            if ki:
                draw.rounded_rectangle((72, y, 1048, y + 62), radius=9, fill=mix(INK_2, mix(ROW, TERRA, 0.25), ki))
                text(draw, (92, y + 31), label, 24, LIME, ki, INK_2, "bold")
                text(draw, (230, y + 31), what, 25, CREAM, ki, INK_2)
                text(draw, (1028, y + 31), amount, 26, CREAM, ki, INK_2, "bold", "rm")
        for i, line in enumerate(("Fix tested on a copy: difference Rp0", "Evidence sheet saved for your reviewer")):
            ki = progress(t, 17.0 + i * 0.6, 0.4)
            tick(draw, 94, 420 + i * 52, ki)
            text(draw, (124, 420 + i * 52), line, 26, CREAM, ki, INK_2)
        pill(draw, 1048, 500, "You decide what changes", LIME, progress(t, 18.8, 0.5), 23)
    fade_out(img, t, END)


if __name__ == "__main__":
    save(frame, END, "demo-start.gif")
