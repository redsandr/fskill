"""Meeting demo: a sale recorded twice, found before the meeting. Fictional books.

    python tools/demos/rapat.py [output.gif]
"""
from common import (CREAM, DIM, EDGE, INK, INK_2, LIME, MUTED, ease_in_out, fade_out, font, header, mix,
                    out_path, panel, progress, render, stages)
from motion import TERRA, Chat

SHEET = (48, 132, 548, 352)
AI = (48, 366, 548, 552)
TERM = (568, 132, 1072, 552)

LOG = (Chat((TERM[0] + 22, TERM[1] + 54, TERM[2] - 20, TERM[3] - 16), size=16, line_gap=9)
       .add(0.6, "user", "Tolong beresin file Excel ini, sebentar lagi ada rapat.", prefix="staf â€º ")
       .add(10.0, "ok", "fskill â€º Buku besar dan rekap kasir sudah dicocokkan.", space=8)
       .add(11.2, "warn", "14 Mei Â· Cabang Selatan Â· Rp5.760.000 tercatat dua kali, jurnal JU-0302 dan JU-0303.")
       .add(12.8, "ai", "Ringkasan untuk rapat sudah siap.", space=8)
       .add(13.6, "note", "Usulan pembalikan JU-0303 menunggu persetujuan Anda."))

LEDGER = [("13 Mei", "Cabang Utara", "Rp4.185.500", "JU-0298"), ("14 Mei", "Cabang Selatan", "Rp5.760.000", "JU-0302"),
          ("14 Mei", "Cabang Selatan", "Rp5.760.000", "JU-0303"), ("15 Mei", "Cabang Utara", "Rp3.980.000", "JU-0305")]
KASIR = [("13 Mei", "Cabang Utara", "Rp4.185.500", ""), ("14 Mei", "Cabang Selatan", "Rp5.760.000", ""),
         ("15 Mei", "Cabang Utara", "Rp3.980.000", "")]
GENERIC = ["Cek akun penjualan terlebih dulu.", "Mungkin ada transaksi tercatat ganda.", "Bisa kirim rekap per cabang?"]


def sheet(t, draw):
    panel(draw, t, SHEET, "Spreadsheet", start=0.3)
    x0, y0, x1, y1 = SHEET
    # tab: ledger, then cashier recap, then back to the ledger when fskill reports
    to_kasir = progress(t, 4.4, 0.6, ease_in_out)
    back = progress(t, 11.2, 0.6, ease_in_out)
    show_kasir = to_kasir > 0.5 and back < 0.5
    swap = abs(to_kasir - 0.5) * 2 if back == 0 else abs(back - 0.5) * 2
    rows = KASIR if show_kasir else LEDGER
    for i, name in enumerate(("Buku besar", "Rekap kasir")):
        active = (i == 1) == show_kasir
        tx = x0 + 20 + i * 118
        draw.rounded_rectangle((tx, y1 - 38, tx + 108, y1 - 12), radius=5,
                               fill=mix(INK_2, "#2a332b" if active else INK_2, 1), outline=EDGE)
        draw.text((tx + 54, y1 - 25), name, font=font("medium", 13), fill=LIME if active else MUTED, anchor="mm")
    draw.text((x0 + 20, y0 + 50), "Tanggal", font=font("bold", 13), fill=MUTED)
    draw.text((x0 + 100, y0 + 50), "Cabang", font=font("bold", 13), fill=MUTED)
    draw.text((x1 - 200, y0 + 50), "Penjualan", font=font("bold", 13), fill=MUTED)
    draw.text((x1 - 22, y0 + 50), "Jurnal", font=font("bold", 13), fill=MUTED, anchor="ra")
    for i, (d, c, a, j) in enumerate(rows):
        y = y0 + 74 + i * 26
        dup = not show_kasir and j in ("JU-0302", "JU-0303")
        hl = progress(t, 11.4, 0.8) if dup else 0
        if hl:
            draw.rounded_rectangle((x0 + 12, y - 3, x1 - 12, y + 21), radius=4, fill=mix(INK_2, TERRA, hl * 0.85))
        fg = mix(INK_2, mix(CREAM, INK, hl), swap)
        draw.text((x0 + 20, y), d, font=font("sans", 14), fill=fg)
        draw.text((x0 + 100, y), c, font=font("sans", 14), fill=fg)
        draw.text((x1 - 200, y), a, font=font("sans", 14), fill=fg)
        if j:
            draw.text((x1 - 22, y), j, font=font("mono", 12), fill=mix(INK_2, mix(MUTED, INK, hl), swap), anchor="ra")
    k = progress(t, 6.0, 0.6) * (1 - back)
    if k and show_kasir:
        draw.rounded_rectangle((x1 - 208, y0 + 97, x1 - 96, y0 + 121), radius=4, outline=mix(INK_2, LIME, k), width=2)


def generic(t, draw):
    panel(draw, t, AI, "Chat AI biasa", start=0.5, right_note="contoh jawaban simulasi")
    x0, y0, x1, _ = AI
    for i, text in enumerate(GENERIC):
        k = progress(t, 7.0 + i * 0.8, 0.6)
        y = y0 + 52 + i * 40 + (1 - k) * 8
        draw.rounded_rectangle((x0 + 16, y, x1 - 16, y + 32), radius=6, fill=mix(INK_2, "#20261f", k),
                               outline=mix(INK_2, EDGE, k))
        draw.text((x0 + 30, y + 16), str(i + 1), font=font("bold", 13), fill=mix(INK_2, MUTED, k), anchor="lm")
        draw.text((x0 + 52, y + 16), text, font=font("sans", 14), fill=mix(INK_2, CREAM, k), anchor="lm")


def frame(t, img, draw):
    header(draw, t, "Sebentar lagi ada rapat", "Dari membuka file sampai temuan yang bisa dibawa ke rapat.")
    sheet(t, draw)
    generic(t, draw)
    panel(draw, t, TERM, "Terminal fskill", start=0.2, right_note="2 file", active=t > 10)
    LOG.draw(t, draw, INK_2, "dark")
    ka = progress(t, 15.2, 0.9, ease_in_out)
    if ka < 1:
        stages(draw, t, ["Buka file", "Tanya AI biasa", "fskill mencocokkan", "Ringkasan rapat"], [1.0, 7.0, 10.0, 12.8])
    if ka > 0:
        y = 618 + (1 - ka) * 12
        draw.rounded_rectangle((48, y - 54, 1072, y), radius=10, fill=mix(INK, CREAM, ka))
        draw.text((72, y - 27), "Lebih sedikit klik. Keputusan tetap di tangan Anda.", font=font("serif", 23),
                  fill=mix(CREAM, INK, ka), anchor="lm")
    fade_out(img, t, END)


END = 21.0

if __name__ == "__main__":
    path, n = render(frame, END, out_path("demo-meeting.gif"))
    print(f"{path}: {n} frames, {path.stat().st_size // 1024} KB")
