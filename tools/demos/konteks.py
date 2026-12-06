"""Context demo: what a check prints into the chat, before and after 1.2.0.

The figures are the measured ones in evals/RESULTS.md (local audit, 2026-12-02): `tie` on 400
differing keys printed 24,165 characters before the change and 1,438 after, with all 400 difference
markers kept in the run log.

    python tools/demos/konteks.py [output.gif]
"""
from common import (CREAM, DIM, INK, INK_2, LIME, MUTED, ease_in_out, fade_out, font, header, mix,
                    out_path, panel, progress, render)
from motion import OLIVE, TERRA

DATA = (48, 132, 380, 552)
CHAT = (396, 132, 728, 552)
METER = (744, 132, 1072, 552)
SIDE = 20  # 20 x 20 = 400 differing keys
P1, P2 = 1.2, 10.4  # phase starts: everything printed, then summary + log
FULL, SHORT = 24_165, 1_438


def idr(n):
    return f"{n:,}".replace(",", ".")


def grid(t, draw):
    panel(draw, t, DATA, "Hasil tie: 400 kunci berbeda", start=0.2)
    x0, y0, x1, _ = DATA
    reset = progress(t, P2 - 1.0, 0.8, ease_in_out)
    phase2 = t >= P2 - 0.2
    for idx in range(SIDE * SIDE):
        c, r = idx % SIDE, idx // SIDE
        cx, cy = x0 + 24 + c * 14.4, y0 + 60 + r * 14.4
        if not phase2:
            k = progress(t, P1 + idx * (5.2 / 400), 0.3) * (1 - reset)
            colour = mix("#2c342d", TERRA, k)
        else:
            shown = idx < 20
            k = progress(t, P2 + (0.4 + idx * 0.05 if shown else 1.6 + idx * 0.002), 0.4)
            colour = mix("#2c342d", LIME if shown else "#3d4a38", k)
        draw.rounded_rectangle((cx, cy, cx + 10, cy + 10), radius=2, fill=colour)
    k1 = progress(t, P1 + 5.4, 0.6) * (1 - reset)
    k2 = progress(t, P2 + 2.4, 0.6)
    draw.text((x0 + 20, DATA[3] - 52), "400 penanda selisih", font=font("medium", 14),
              fill=mix(INK_2, TERRA, k1) if not phase2 else mix(INK_2, CREAM, k2))
    if phase2:
        draw.text((x0 + 20, DATA[3] - 30), "20 di layar · 380 di run-log", font=font("sans", 13),
                  fill=mix(INK_2, LIME, k2))
    else:
        draw.text((x0 + 20, DATA[3] - 30), "semuanya dicetak ke chat", font=font("sans", 13),
                  fill=mix(INK_2, MUTED, k1))


def chat(t, draw):
    panel(draw, t, CHAT, "Yang masuk ke chat", start=0.3)
    x0, y0, x1, y1 = CHAT
    reset = progress(t, P2 - 1.0, 0.8, ease_in_out)
    k = progress(t, P1, 0.5) * (1 - reset)
    if k:
        box = (x0 + 16, y0 + 52, x1 - 16, y1 - 20)
        draw.rounded_rectangle(box, radius=8, outline=mix(INK_2, TERRA, k), width=2)
        n = int(progress(t, P1 + 0.3, 5.2, ease_in_out) * 400)
        first = max(0, n - 17)
        for i, key in enumerate(range(first, n)):
            line = f"DIFF K-{key + 1:04d}  {idr(150_000 + key * 2_500)}"
            draw.text((box[0] + 14, box[1] + 14 + i * 19), line, font=font("mono", 13), fill=mix(INK_2, "#a08676", k))
    k2 = progress(t, P2, 0.6)
    if k2:
        box = (x0 + 16, y0 + 52, x1 - 16, y0 + 196)
        draw.rounded_rectangle(box, radius=8, outline=mix(INK_2, LIME, k2), width=2)
        draw.text((box[0] + 14, box[1] + 12), "Ringkasan cek", font=font("bold", 15), fill=mix(INK_2, LIME, k2))
        lines = ("400 kunci berbeda", "20 pertama ditampilkan", "380 sisanya di run-log", "--limit mengubah jumlahnya")
        for i, line in enumerate(lines):
            ki = progress(t, P2 + 0.4 + i * 0.3, 0.5)
            draw.text((box[0] + 14, box[1] + 42 + i * 22), line, font=font("mono", 13), fill=mix(INK_2, CREAM, ki))
        kl = progress(t, P2 + 2.2, 0.6)
        lbox = (x0 + 16, y0 + 212, x1 - 16, y0 + 300)
        draw.rounded_rectangle(lbox, radius=8, outline=mix(INK_2, "#3d4a38", kl), width=1)
        draw.text((lbox[0] + 14, lbox[1] + 12), "run-log.jsonl", font=font("mono_bold", 13), fill=mix(INK_2, OLIVE, kl))
        draw.text((lbox[0] + 14, lbox[1] + 36), "400 dari 400 penanda", font=font("mono", 13), fill=mix(INK_2, CREAM, kl))
        draw.text((lbox[0] + 14, lbox[1] + 58), "kunci yang cocok ikut dicatat", font=font("sans", 13), fill=mix(INK_2, MUTED, kl))
        kd = progress(t, P2 + 3.4, 0.6)
        draw.text((x0 + 22, y1 - 36), "Detail lengkap tetap bisa diperiksa.", font=font("sans", 13),
                  fill=mix(INK_2, DIM, kd))


def meter(t, draw):
    phase2 = t >= P2 - 0.2
    panel(draw, t, METER, "Karakter output di chat", start=0.4, active=phase2 and t > P2 + 2)
    x0, y0, x1, y1 = METER
    back = progress(t, P2 - 1.0, 0.8, ease_in_out)
    if not phase2:
        value = round(FULL * progress(t, P1 + 0.3, 5.2, ease_in_out) * (1 - back))
        colour = TERRA
    else:
        value = round(SHORT * progress(t, P2 + 0.2, 1.8, ease_in_out))
        colour = LIME
    draw.text((x0 + 20, y0 + 54), idr(value), font=font("bold", 54), fill=colour)
    draw.text((x0 + 22, y0 + 122), "karakter", font=font("sans", 14), fill=MUTED)
    width = x1 - x0 - 40
    k1 = progress(t, P1 + 5.6, 0.7)
    by = y0 + 170
    draw.text((x0 + 20, by), "Sebelum 1.2.0", font=font("medium", 14), fill=mix(INK_2, CREAM, k1))
    draw.rounded_rectangle((x0 + 20, by + 24, x0 + 20 + width * k1, by + 40), radius=8, fill=mix(INK_2, TERRA, k1))
    draw.text((x0 + 20, by + 48), f"{idr(FULL)} karakter", font=font("mono", 13), fill=mix(INK_2, MUTED, k1))
    k2 = progress(t, P2 + 2.0, 0.7)
    by += 90
    draw.text((x0 + 20, by), "Sesudah 1.2.0", font=font("medium", 14), fill=mix(INK_2, CREAM, k2))
    draw.rounded_rectangle((x0 + 20, by + 24, x0 + 20 + max(16, width * SHORT / FULL) * k2, by + 40), radius=8,
                           fill=mix(INK_2, LIME, k2))
    draw.text((x0 + 20, by + 48), f"{idr(SHORT)} karakter", font=font("mono", 13), fill=mix(INK_2, MUTED, k2))
    k3 = progress(t, P2 + 3.0, 0.7)
    draw.text((x0 + 20, y1 - 62), "-94%", font=font("bold", 32), fill=mix(INK_2, LIME, k3))
    draw.text((x0 + 118, y1 - 50), "teks di chat, data tetap utuh", font=font("sans", 13), fill=mix(INK_2, MUTED, k3))


def frame(t, img, draw):
    header(draw, t, "Chat tetap ringkas, bukti tetap lengkap",
           "Diukur: perintah tie pada 400 kunci yang berbeda.")
    grid(t, draw)
    chat(t, draw)
    meter(t, draw)
    first = t < P2 - 0.6
    label = "Dulu: setiap selisih dicetak ke chat" if first else "Sekarang: ringkasan di chat, detail di run-log"
    kl = progress(t, P1, 0.6) if first else progress(t, P2 - 0.4, 0.6)
    if first:
        kl *= 1 - progress(t, P2 - 1.2, 0.6)
    draw.text((48, 578), label, font=font("medium", 17), fill=mix(INK, TERRA if first else LIME, kl))
    fade_out(img, t, END)


END = 19.0

if __name__ == "__main__":
    path, n = render(frame, END, out_path("demo-context.gif"))
    print(f"{path}: {n} frames, {path.stat().st_size // 1024} KB")
