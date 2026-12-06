"""Shared frame for the dark README demos: header, panels and a stage bar at the foot."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from motion import (CREAM, DIM, INK, INK_2, LIME, MUTED, ROOT, ease_in_out, font, mix, progress,  # noqa: E402,F401
                    render)

W, H = 1120, 630
EDGE = "#2c332e"


def skill_version():
    """The version in skills/fskill/SKILL.md, so every demo carries the release it shows."""
    text = (ROOT / "skills" / "fskill" / "SKILL.md").read_text(encoding="utf-8")
    found = re.search(r'version:\s*"?([0-9][0-9.]*)', text)
    return found.group(1) if found else "dev"


VERSION = skill_version()
TAG = f"fskill {VERSION}"


def header(draw, t, title, subtitle, tag=None):
    tag = tag or TAG.upper()
    k = progress(t, 0.0, 0.8)
    draw.text((48, 30), "fskill", font=font("bold", 15), fill=mix(INK, CREAM, k))
    draw.ellipse((96, 40, 102, 46), fill=mix(INK, LIME, k))
    draw.text((112, 30), "/  demo", font=font("sans", 15), fill=mix(INK, MUTED, k))
    draw.text((W - 48, 30), tag, font=font("bold", 13), fill=mix(INK, MUTED, k), anchor="ra")
    draw.text((48, 54), title, font=font("bold", 30), fill=mix(INK, CREAM, k))
    if subtitle:
        draw.text((48, 96), subtitle, font=font("sans", 16), fill=mix(INK, MUTED, k))


def panel(draw, t, box, title, start=0.2, right_note="", active=False):
    k = progress(t, start, 0.7)
    edge = LIME if active else EDGE
    draw.rounded_rectangle(box, radius=12, fill=mix(INK, INK_2, k), outline=mix(INK, edge, k), width=1)
    x0, y0, x1, _ = box
    draw.text((x0 + 20, y0 + 16), title, font=font("bold", 16), fill=mix(INK, CREAM, k))
    if right_note:
        draw.text((x1 - 20, y0 + 18), right_note, font=font("sans", 13), fill=mix(INK, MUTED, k), anchor="ra")


def stages(draw, t, labels, times, y=592):
    """A thin bar with stage labels; the bar fills smoothly to each stage when its time comes."""
    x0, x1 = 48, W - 48
    seg = (x1 - x0) / len(labels)
    filled = 0.0
    for i, st in enumerate(times):
        filled = max(filled, i + progress(t, st, 0.9, ease_in_out))
    draw.rectangle((x0, y - 14, x1, y - 11), fill=EDGE)
    draw.rectangle((x0, y - 14, x0 + seg * min(filled, len(labels)), y - 11), fill=LIME)
    for i, label in enumerate(labels):
        on = progress(t, times[i], 0.6) if i < len(times) else 0
        draw.text((x0 + i * seg, y), label, font=font("medium", 13), fill=mix(MUTED, CREAM, on))


def fade_out(img, t, end, dur=0.9):
    from PIL import Image
    if t > end - dur:
        f = progress(t, end - dur, dur, ease_in_out)
        img.paste(Image.blend(img, Image.new("RGB", img.size, INK), f))


def out_path(name):
    return Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / name
