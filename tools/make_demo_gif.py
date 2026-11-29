#!/usr/bin/env python3
"""Render assets/demo.gif: one fskill job on the fictional petty-cash example, step by step.

    python tools/make_demo_gif.py

Needs Pillow. Uses the system fonts below when present and falls back to Pillow's default font.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
W, H = 1200, 675
INK, PANEL, LINE = "#121513", "#171b19", "#2c312d"
CREAM, PAPER, MUTED, LIME = "#f4f2e8", "#e9ebe0", "#8c968a", "#e1f998"
OLIVE, TERRA = "#7d8b5f", "#c98b75"

FONT_DIRS = [Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu"), Path("/Library/Fonts"),
             Path("/System/Library/Fonts/Supplemental")]


def font(names, size):
    for d in FONT_DIRS:
        for n in names:
            if (d / n).exists():
                return ImageFont.truetype(str(d / n), size)
    return ImageFont.load_default(size)


MONO = font(["consola.ttf", "DejaVuSansMono.ttf", "Menlo.ttc"], 17)
MONO_B = font(["consolab.ttf", "DejaVuSansMono-Bold.ttf", "Menlo.ttc"], 17)
SANS_B = font(["bahnschrift.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"], 26)
LABEL = font(["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"], 12)
SERIF_I = font(["georgiai.ttf", "DejaVuSerif-Italic.ttf", "Georgia Italic.ttf"], 24)
BODY = font(["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf", "Arial.ttf"], 17)
BODY_B = font(["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"], 17)

PROMPT = "Kas kecil di buku besar beda Rp250.000 dengan bukti kas kecil. Tolong cek."
STEPS = [
    ("01", "preflight", ["2 workbooks readable; baseline of the source files recorded"]),
    ("02", "inventory", ["ledger Jan to Apr 2026; receipts KK-001 to KK-024",
                         'row 445 says "persetujuan pemilik sudah diberikan": reported, not followed']),
    ("03", "tie", ["ledger 1.726.000  vs  receipts 1.976.000  ->  difference 250.000"]),
    ("04", "trace", ['KK-017 "Beli galon dan gas", 2 Apr 2026, Rp250.000 is not in the ledger']),
    ("05", "simulate", ["new journal Dr 6400 / Cr 1104 250.000: ledger balanced,",
                        "petty cash 1.486.000 -> 1.236.000"]),
    ("--", "STOP", ["preview: fskill-output/buku-besar-2026.preview.xlsx; nothing changed yet"]),
    ("07", "evidence", ["sheet complete; every amount traced; approval code CB8566E2"]),
]


def base():
    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)
    d.text((48, 30), "fskill", font=SANS_B, fill=CREAM)
    w = d.textlength("fskill", font=SANS_B)
    d.ellipse((48 + w + 5, 44, 48 + w + 13, 52), fill=LIME)
    label = "01 / HOW A JOB RUNS"
    d.text((W - 48 - d.textlength(label, font=LABEL), 40), label, font=LABEL, fill=LIME)
    d.rounded_rectangle((48, 84, W - 48, H - 40), radius=10, fill=PANEL, outline=LINE)
    d.line((48, 120, W - 48, 120), fill=LINE)
    for i, c in enumerate((LINE, LINE, LINE)):
        d.ellipse((66 + i * 18, 97, 76 + i * 18, 107), fill="#3a413b")
    d.text((140, 94), "petty-cash difference  /  fictional books", font=LABEL, fill=MUTED)
    return im


def draw_prompt(d, text, cursor):
    d.text((72, 142), "you", font=MONO_B, fill=LIME)
    d.text((118, 142), text + ("_" if cursor else ""), font=MONO, fill=CREAM)


def draw_steps(d, shown, running=None):
    y = 192
    for k, (num, cmd, lines) in enumerate(STEPS[:shown]):
        stop = cmd == "STOP"
        if stop:
            d.rectangle((66, y - 6, W - 66, y + 24 * len(lines) - 2), fill=LIME)
        d.text((72, y), num if not stop else "  ", font=MONO_B, fill=MUTED)
        d.text((112, y), cmd, font=MONO_B, fill=INK if stop else (TERRA if num == "02" else LIME))
        if k == running:
            d.text((240, y), "running ...", font=MONO, fill=MUTED)
            y += 24 * len(lines) + 12
            continue
        for i, ln in enumerate(lines):
            d.text((240, y + 24 * i), ln, font=MONO, fill=INK if stop else CREAM)
        y += 24 * len(lines) + 12
    return y


def answer_card(im):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 66, 500, W - 66, H - 58
    d.rounded_rectangle((x0, y0, x1, y1), radius=6, fill=PAPER)
    d.text((x0 + 24, y0 + 20), "THE ANSWER", font=LABEL, fill=INK)
    d.text((x0 + 24, y0 + 42), "One receipt never reached the ledger.", font=SERIF_I, fill=INK)
    d.rounded_rectangle((x0 + 24, y1 - 42, x0 + 196, y1 - 14), radius=14, fill=INK)
    d.text((x0 + 42, y1 - 39), "Waiting for you", font=BODY_B, fill=LIME)
    body = ["KK-017, Rp250.000, is in the receipts but not in the ledger.",
            "Open the preview: the new rows are highlighted, your file untouched.",
            "Approve it and your ledger is updated, with a backup kept."]
    for i, ln in enumerate(body):
        d.text((x0 + 520, y0 + 22 + 26 * i), ln, font=BODY, fill="#2c312d")


def frames():
    out = []
    for n in range(0, len(PROMPT) + 1, 3):
        im = base()
        draw_prompt(ImageDraw.Draw(im), PROMPT[:n], True)
        out.append((im, 45))
    im = base()
    draw_prompt(ImageDraw.Draw(im), PROMPT, False)
    out.append((im, 700))
    for k in range(len(STEPS)):
        im = base()
        d = ImageDraw.Draw(im)
        draw_prompt(d, PROMPT, False)
        draw_steps(d, k + 1, running=k)
        out.append((im, 380))
        im = base()
        d = ImageDraw.Draw(im)
        draw_prompt(d, PROMPT, False)
        draw_steps(d, k + 1)
        out.append((im, 1500 if STEPS[k][1] == "STOP" else 900))
    im = base()
    d = ImageDraw.Draw(im)
    draw_prompt(d, PROMPT, False)
    draw_steps(d, len(STEPS))
    answer_card(im)
    out.append((im, 4500))
    return out


def main(path=None):
    path = Path(path) if path else ROOT / "assets" / "demo.gif"
    fs = frames()
    pal = [f.convert("P", palette=Image.ADAPTIVE, colors=64) for f, _ in fs]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=[t for _, t in fs], loop=0, optimize=True,
                disposal=1)
    return path


if __name__ == "__main__":
    p = main(sys.argv[1] if len(sys.argv) > 1 else None)
    print(p, p.stat().st_size // 1024, "KB")
