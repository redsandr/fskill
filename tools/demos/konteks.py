"""Context demo: reading every row versus reading in layers. Token figures are illustrative.

    python tools/demos/konteks.py [output.gif]
"""
from common import (CREAM, DIM, EDGE, INK, INK_2, LIME, MUTED, ease_in_out, fade_out, font, header, mix,
                    out_path, panel, progress, render)
from motion import TERRA

DATA = (48, 132, 380, 552)
CHAT = (396, 132, 728, 552)
METER = (744, 132, 1072, 552)
COLS, ROWS = 12, 15  # 180 daily rows
P1, P2 = 1.2, 9.6  # phase starts: all rows, then layers


def dots(t, draw):
    panel(draw, t, DATA, "Data di workbook", start=0.2)
    x0, y0, x1, _ = DATA
    for i, (name, n) in enumerate((("Rekap lama", "6 baris"), ("Rekap baru", "6 baris"), ("Penjualan harian", "180 baris"))):
        draw.text((x0 + 20, y0 + 52 + i * 24), name, font=font("sans", 14), fill=MUTED)
        draw.text((x1 - 20, y0 + 52 + i * 24), n, font=font("mono", 14), fill=CREAM, anchor="ra")
    reset = progress(t, P2 - 1.0, 0.8, ease_in_out)
    for idx in range(COLS * ROWS):
        c, r = idx % COLS, idx // COLS
        cx, cy = x0 + 24 + c * 24, y0 + 134 + r * 16
        k1 = progress(t, P1 + idx * (4.6 / 180), 0.35) * (1 - reset)
        colour = mix("#2c342d", TERRA, k1)
        if idx == 89:
            colour = mix(colour, LIME, progress(t, P2 + 3.6, 0.6))
        draw.rounded_rectangle((cx, cy, cx + 14, cy + 9), radius=2, fill=colour)
    k = progress(t, P2 + 3.8, 0.6)
    draw.text((x0 + 20, DATA[3] - 30), "Satu baris sumber ditandai", font=font("sans", 13), fill=mix(INK_2, LIME, k))


def chat(t, draw):
    panel(draw, t, CHAT, "Yang masuk ke chat", start=0.3)
    x0, y0, x1, y1 = CHAT
    reset = progress(t, P2 - 1.0, 0.8, ease_in_out)
    k = progress(t, P1, 0.5) * (1 - reset)
    if k:
        box = (x0 + 16, y0 + 52, x1 - 16, y1 - 20)
        draw.rounded_rectangle(box, radius=8, outline=mix(INK_2, TERRA, k), width=2)
        draw.text((box[0] + 14, box[1] + 12), "Semua baris", font=font("bold", 15), fill=mix(INK_2, TERRA, k))
        n = int(progress(t, P1 + 0.3, 4.6, ease_in_out) * 15)
        for i in range(n):
            w = (0.9, 0.7, 0.8, 0.6, 0.85)[i % 5] * (box[2] - box[0] - 28)
            draw.rounded_rectangle((box[0] + 14, box[1] + 46 + i * 18, box[0] + 14 + w, box[1] + 52 + i * 18), radius=3,
                                   fill=mix(INK_2, "#6b5a50", k))
    k2 = progress(t, P2, 0.6)
    if k2:
        box = (x0 + 16, y0 + 52, x1 - 16, y0 + 150)
        draw.rounded_rectangle(box, radius=8, outline=mix(INK_2, LIME, k2), width=2)
        draw.text((box[0] + 14, box[1] + 12), "Ringkasan per sheet", font=font("bold", 15), fill=mix(INK_2, LIME, k2))
        for i, line in enumerate(("Rekap lama · 6 baris", "Rekap baru · 6 baris", "Harian · 180 baris")):
            ki = progress(t, P2 + 0.4 + i * 0.25, 0.5)
            draw.text((box[0] + 14, box[1] + 40 + i * 18), line, font=font("mono", 13), fill=mix(INK_2, CREAM, ki))
        steps = [(P2 + 2.0, "5 cocok · 1 selisih", "mono_bold", 16, CREAM),
                 (P2 + 3.6, "Harian / baris 90", "mono_bold", 15, CREAM),
                 (P2 + 3.9, "14 Februari · Cabang Selatan", "sans", 14, MUTED),
                 (P2 + 4.1, "Rp4.330.500", "bold", 18, LIME)]
        y = y0 + 172
        for st, text, fam, size, colour in steps:
            ki = progress(t, st, 0.6)
            draw.text((x0 + 22, y + (1 - ki) * 8), text, font=font(fam, size), fill=mix(INK_2, colour, ki))
            y += size + 14
        kd = progress(t, P2 + 5.0, 0.6)
        draw.text((x0 + 22, y1 - 36), "Detail lengkap ada di catatan cek.", font=font("sans", 13),
                  fill=mix(INK_2, DIM, kd))


def meter(t, draw):
    phase2 = t >= P2 - 0.2
    panel(draw, t, METER, "Sisa ruang konteks", start=0.4, active=phase2 and t > P2 + 2)
    x0, y0, x1, y1 = METER
    if not phase2:
        pct = 32 - 16 * progress(t, P1 + 0.3, 4.6, ease_in_out)
        colour = mix(CREAM, TERRA, progress(t, P1, 1.0))
    else:
        pct = 32 - 12 * progress(t, P2 + 0.2, 2.4, ease_in_out)
        colour = mix(CREAM, LIME, progress(t, P2, 1.0))
    back = progress(t, P2 - 1.0, 0.8, ease_in_out) if not phase2 else 0
    if back:
        pct = pct + (32 - pct) * back
    draw.text((x0 + 20, y0 + 56), f"{round(pct)}%", font=font("bold", 58), fill=colour)
    bar = (x0 + 20, y0 + 150, x1 - 20, y0 + 166)
    draw.rounded_rectangle(bar, radius=8, fill="#2c342d")
    used = (bar[2] - bar[0]) * (1 - pct / 100)
    draw.rounded_rectangle((bar[0], bar[1], bar[0] + used, bar[3]), radius=8, fill="#55624d")
    draw.text((bar[0], bar[3] + 10), "Terpakai", font=font("sans", 12), fill=MUTED)
    draw.text((bar[2], bar[3] + 10), "Tersisa", font=font("sans", 12), fill=MUTED, anchor="ra")
    k1 = progress(t, P1 + 5.0, 0.6)
    draw.text((x0 + 20, y0 + 230), "Semua baris: 16% tersisa", font=font("medium", 15), fill=mix(INK_2, TERRA, k1))
    k2 = progress(t, P2 + 2.8, 0.6)
    draw.text((x0 + 20, y0 + 258), "Ringkasan: 20% tersisa", font=font("medium", 15), fill=mix(INK_2, LIME, k2))
    draw.text((x0 + 20, y1 - 36), "Angka token di layar adalah ilustrasi.", font=font("sans", 13), fill=DIM)


def frame(t, img, draw):
    header(draw, t, "Ruang konteks saat memeriksa workbook",
           "Ilustrasi dengan kapasitas 100.000 token dan konteks awal 68.000 token.")
    dots(t, draw)
    chat(t, draw)
    meter(t, draw)
    label = "Cara biasa: semua baris masuk ke chat" if t < P2 - 0.6 else "fskill: ringkasan dulu, lalu baris yang penting"
    kl = progress(t, P1, 0.6) if t < P2 - 0.6 else progress(t, P2 - 0.4, 0.6)
    if t < P2 - 0.6:
        kl *= 1 - progress(t, P2 - 1.2, 0.6)
    draw.text((48, 578), label, font=font("medium", 17), fill=mix(INK, TERRA if t < P2 - 0.6 else LIME, kl))
    fade_out(img, t, END)


END = 20.0

if __name__ == "__main__":
    path, n = render(frame, END, out_path("demo-context.gif"))
    print(f"{path}: {n} frames, {path.stat().st_size // 1024} KB")
