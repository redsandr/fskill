#!/usr/bin/env python3
"""Render the English and Indonesian migration demos. Requires Pillow.

    python tools/make_migration_gif.py
"""

from PIL import Image, ImageDraw

from make_demo_gif import CREAM, INK, LIME, LINE, PAPER, ROOT, TERRA, font


SIZE = (1100, 520)
MUTED = "#b4bdb2"
PANEL = "#1e2420"
SERIF = font(["georgiai.ttf", "DejaVuSerif-Italic.ttf", "Georgia Italic.ttf"], 50)
SANS = ["segoeui.ttf", "DejaVuSans.ttf", "Arial.ttf"]
BOLD = ["segoeuib.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"]
SMALL = font(BOLD, 20)
BODY = font(SANS, 25)
CARD_TITLE = font(BOLD, 31)
AMOUNT = font(BOLD, 38)

# Figures from the February, Cabang Selatan rows in the fictional migrasi example.
REFERENCE, NEW, MISSING = 131_374_000, 127_043_500, 4_330_500

COPY = {
    "en": {
        "example": "FICTIONAL EXAMPLE",
        "title": "Ready to switch Excel files?",
        "period": "February 2026  /  South branch",
        "old": "Old report",
        "new": "New report",
        "steps": ("Compare the reports", "Find the missing sale", "Review before switching"),
        "notes": (
            ("Start with the two reports", "Compare sales totals for the same month and branch."),
            ("Rp4,330,500 lower in the new report", "The 14 February sale appears in the daily sales file."),
            ("Keep using the old file for now", "Fix the new report and check every branch and month before switching."),
        ),
    },
    "id": {
        "example": "CONTOH FIKTIF",
        "title": "Sudah siap pindah file Excel?",
        "period": "Februari 2026  /  Cabang Selatan",
        "old": "Rekap lama",
        "new": "Rekap baru",
        "steps": ("Bandingkan rekap", "Telusuri selisih", "Periksa sebelum pindah"),
        "notes": (
            ("Mulai dari dua rekap", "Bandingkan total penjualan pada bulan dan cabang yang sama."),
            ("Rekap baru kurang Rp4.330.500", "Penjualan 14 Februari tercatat di file penjualan harian."),
            ("Pakai file lama untuk sementara", "Perbaiki rekap baru, lalu cek semua cabang dan bulan sebelum pindah."),
        ),
    },
}


def rupiah(amount, lang):
    value = f"{amount:,}"
    return "Rp" + (value.replace(",", ".") if lang == "id" else value)


def draw_report(draw, x, name, amount, highlighted=False):
    edge = TERRA if highlighted else LINE
    draw.rounded_rectangle((x, 165, x + 496, 286), radius=13, fill=PANEL, outline=edge, width=2)
    draw.text((x + 24, 187), name, font=SMALL, fill=MUTED)
    draw.text((x + 24, 219), amount, font=AMOUNT, fill=CREAM)


def frame(lang, step):
    copy = COPY[lang]
    image = Image.new("RGB", SIZE, INK)
    draw = ImageDraw.Draw(image)
    draw.text((44, 34), "fskill", font=SMALL, fill=CREAM)
    draw.ellipse((102, 43, 110, 51), fill=LIME)
    draw.text((1056, 45), copy["example"], anchor="rm", font=SMALL, fill=MUTED)
    draw.text((42, 67), copy["title"], font=SERIF, fill=CREAM)
    draw.text((44, 127), copy["period"], font=BODY, fill=MUTED)

    draw_report(draw, 44, copy["old"], rupiah(REFERENCE, lang))
    draw_report(draw, 560, copy["new"], rupiah(NEW, lang), highlighted=step > 0)

    title, detail = copy["notes"][step]
    fill = (PAPER, TERRA, LIME)[step]
    draw.rounded_rectangle((44, 309, 1056, 425), radius=13, fill=fill)
    draw.text((68, 329), title, font=CARD_TITLE, fill=INK)
    draw.text((68, 377), detail, font=BODY, fill=INK)

    for index, label in enumerate(copy["steps"]):
        x = 44 + index * 344
        active = index == step
        draw.rectangle((x, 452, x + 323, 455), fill=LIME if active else LINE)
        draw.text((x, 468), label, font=SMALL, fill=CREAM if active else MUTED)
    return image.convert("P", palette=Image.Palette.ADAPTIVE, colors=64)


def main():
    assert REFERENCE - NEW == MISSING
    for lang in COPY:
        frames = [frame(lang, step) for step in range(3)]
        path = ROOT / "assets" / f"migration-{lang}.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=[3200, 4400, 5000], loop=0)
        print(f"{path}: {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
