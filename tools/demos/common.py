"""Shared kit for the README demos: one large sentence per scene, large figures, and a step bar.

GitHub shows these GIFs at about three quarters of their size, so no text here is smaller than 18 px.
Every drawing helper takes k, from 0 (invisible) to 1 (fully shown).
"""
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from motion import (CREAM, INK, INK_2, LIME, MUTED, OLIVE, ROOT, TERRA, ease_in_out, font, mix,  # noqa: E402,F401
                    progress, render, wrap)

W, H = 1120, 630
EDGE = "#39423b"
ROW = "#262d28"


def skill_version():
    """The version in skills/fskill/SKILL.md, so every demo carries the release it shows."""
    text = (ROOT / "skills" / "fskill" / "SKILL.md").read_text(encoding="utf-8")
    found = re.search(r'version:\s*"?([0-9][0-9.]*)', text)
    return found.group(1) if found else "dev"


VERSION = skill_version()


def rp(n):
    return f"Rp{n:,}"


def between(t, start, end=None):
    """Fade in at start and out just before end."""
    k = progress(t, start, 0.5)
    return k if end is None else k * (1 - progress(t, end - 0.35, 0.35))


def text(draw, xy, words, size, colour=CREAM, k=1.0, bg=INK, family="medium", anchor="lm"):
    if k > 0:
        draw.text(xy, words, font=font(family, size), fill=mix(bg, colour, k), anchor=anchor)


def card(draw, box, k=1.0, fill=INK_2, edge=EDGE, width=2, radius=14):
    if k > 0:
        draw.rounded_rectangle(box, radius=radius, fill=mix(INK, fill, k), outline=mix(INK, edge, k), width=width)


def pill(draw, right, y, words, colour, k=1.0, size=19):
    """A filled label that ends at right; returns its left edge."""
    w = font("bold", size).getlength(words) + 28
    if k > 0:
        draw.rounded_rectangle((right - w, y - 17, right, y + 17), radius=17, fill=mix(INK_2, colour, k))
        draw.text((right - w / 2, y), words, font=font("bold", size), fill=mix(INK_2, INK, k), anchor="mm")
    return right - w


def tick(draw, x, y, k=1.0, colour=LIME, bg=INK_2, r=14):
    if k > 0:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=mix(bg, colour, k))
        draw.line((x - 6, y, x - 1, y + 6, x + 7, y - 6), fill=mix(bg, INK, k), width=3)


def cross(draw, x, y, k=1.0, colour=TERRA, bg=INK_2, r=14):
    if k > 0:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=mix(bg, colour, k))
        draw.line((x - 5, y - 5, x + 5, y + 5), fill=mix(bg, INK, k), width=3)
        draw.line((x - 5, y + 5, x + 5, y - 5), fill=mix(bg, INK, k), width=3)


def button(draw, box, words, t, press):
    """A button that is pressed at time press."""
    on = progress(t, press, 0.3)
    draw.rounded_rectangle(box, radius=12, fill=mix(INK_2, LIME, 0.12 + 0.88 * on), outline=LIME, width=2)
    x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    draw.text((x, y), words, font=font("bold", 24), fill=mix(LIME, INK, on), anchor="mm")
    kc = progress(t, press - 1.1, 0.8, ease_in_out)
    if kc and t < press + 1.2:
        cx, cy = x + 70 + (1 - kc) * 90, y + 12 + (1 - kc) * 70
        draw.polygon(((cx, cy), (cx, cy + 27), (cx + 7, cy + 20), (cx + 18, cy + 19)), fill=CREAM, outline=INK)


def story(draw, t, scenes, steps):
    """The sentence for the current scene at the top and the step bar at the bottom.

    scenes: (start, sentence); steps: one label per scene.
    """
    draw.ellipse((48, 27, 58, 37), fill=LIME)
    draw.text((68, 32), f"fskill {VERSION}", font=font("bold", 18), fill=MUTED, anchor="lm")
    for i, (start, words) in enumerate(scenes):
        end = scenes[i + 1][0] if i + 1 < len(scenes) else None
        k = between(t, start, end)
        if k > 0:
            draw.text((48, 88), words, font=font("bold", 40), fill=mix(INK, CREAM, k), anchor="lm")
    seg = (W - 96) / len(steps)
    for i, label in enumerate(steps):
        x = 48 + i * seg
        on = progress(t, scenes[i][0], 0.6, ease_in_out)
        draw.rounded_rectangle((x, 572, x + seg - 12, 577), radius=2, fill=EDGE)
        if on:
            draw.rounded_rectangle((x, 572, x + max(4, (seg - 12) * on), 577), radius=2, fill=LIME)
        now = on and (i + 1 == len(steps) or t < scenes[i + 1][0])
        draw.text((x, 600), f"{i + 1}  {label}", font=font("medium", 19), fill=CREAM if now else MUTED, anchor="lm")


def fade_out(img, t, end, dur=0.6):
    if t > end - dur:
        img.paste(Image.blend(img, Image.new("RGB", img.size, INK), progress(t, end - dur, dur, ease_in_out)))


def out_path(name):
    return Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / name


def save(frame, end, name):
    path, n = render(frame, end, out_path(name))
    print(f"{path}: {n} frames, {path.stat().st_size // 1024} KB")
