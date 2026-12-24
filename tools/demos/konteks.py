"""Context demo: what a check prints into the chat, before and after 1.2.0.

The figures are the measured ones in evals/RESULTS.md (local audit, 2 December 2026): comparing 400
differing keys printed 24,165 characters before the change and 1,438 after, with all 400 kept in the log.

    python tools/demos/konteks.py [output.gif]
"""
from common import (CREAM, INK_2, LIME, MUTED, TERRA, card, ease_in_out, fade_out, mix, progress, save, story, text,
                    tick)

S = [(0.0, "400 differences used to flood the chat."), (5.0, "Now the chat gets a short summary."),
     (9.6, "The full list is still there to check.")]
END = 14.5
FULL, SHORT = 24_165, 1_438


def dots(draw, x0, y0, n, colour, k, cols=40):
    for i in range(int(n)):
        x, y = x0 + (i % cols) * 11.2, y0 + (i // cols) * 12
        draw.rectangle((x, y, x + 8, y + 8), fill=mix(INK_2, colour, k))


def frame(t, img, draw):
    story(draw, t, S, ["Before", "Now", "Nothing lost"])
    for x, name, start, value, colour in ((48, "Before", 0.4, FULL, TERRA), (572, "Now", 5.0, SHORT, LIME)):
        k = progress(t, start, 0.5)
        card(draw, (x, 140, x + 500, 420), k, edge=colour)
        text(draw, (x + 28, 176), f"{name}, in the chat", 23, MUTED, k, INK_2)
        grow = progress(t, start + 0.4, 3.2 if value == FULL else 1.0, ease_in_out)
        text(draw, (x + 28, 232), f"{round(value * grow):,}", 54, colour, k, INK_2, "bold")
        text(draw, (x + 472, 240), "characters", 22, MUTED, k, INK_2, anchor="rm")
        dots(draw, x + 28, 284, (400 if value == FULL else 20) * grow, colour, k)
    text(draw, (600, 330), "First 20 shown", 23, CREAM, progress(t, 6.6, 0.5), INK_2)
    text(draw, (1044, 386), "94% less text", 32, LIME, progress(t, 7.4, 0.5), INK_2, "bold", "rm")
    k = progress(t, 9.8, 0.5)
    card(draw, (48, 440, 1072, 548), k)
    tick(draw, 88, 494, progress(t, 10.4, 0.4))
    text(draw, (120, 494), "All 400 differences are saved in the log next to your data.", 27, CREAM, k, INK_2)
    fade_out(img, t, END)


if __name__ == "__main__":
    save(frame, END, "demo-context.gif")
