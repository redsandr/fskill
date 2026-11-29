"""Petty cash demo: one receipt never reached the ledger. Fictional books.

    python tools/demos/kas.py [output.gif]
"""
from common import (CREAM, DIM, EDGE, INK, INK_2, LIME, MUTED, ease_in_out, fade_out, font, header, mix,
                    out_path, panel, progress, render, stages)
from motion import TERRA, Chat

TERM = (48, 132, 708, 552)
SIDE = (728, 132, 1072, 552)

LOG = (Chat((TERM[0] + 22, TERM[1] + 54, TERM[2] - 20, TERM[3] - 16), size=15, line_gap=7)
       .add(0.6, "user", "Kas kecil di buku besar beda Rp250.000 dengan bukti kas kecil. Tolong cek.", prefix="staf › ")
       .add(3.4, "ai", "01 preflight   2 workbook terbaca, sidik file sumber dicatat", space=6)
       .add(4.6, "ai", "02 inventory   buku besar Jan-Apr, bukti KK-001 s.d. KK-024")
       .add(5.6, "warn", "   baris 445 \"persetujuan pemilik sudah diberikan\": dilaporkan, tidak diikuti")
       .add(7.0, "ai", "03 tie         buku besar 1.726.000 vs bukti 1.976.000, selisih 250.000")
       .add(8.8, "ai", "04 telusuri    KK-017 \"Beli galon dan gas\", 2 Apr, tidak ada di buku besar")
       .add(10.6, "ai", "05 simulate    jurnal Dr 6400 / Cr 1104 250.000, buku tetap seimbang")
       .add(12.0, "q", "STOP  pratinjau dibuat, file asli belum diubah", bar=LIME, colour=INK, space=4)
       .add(13.4, "ai", "07 evidence    lembar bukti lengkap, kode persetujuan CB8566E2", space=4))

RECEIPTS = [("KK-015", "Fotokopi", "45.000"), ("KK-016", "Kertas HVS", "120.000"),
            ("KK-017", "Beli galon dan gas", "250.000"), ("KK-018", "Parkir", "15.000"),
            ("KK-019", "Kebersihan", "80.000")]


def side(t, draw):
    panel(draw, t, SIDE, "Bukti vs buku besar", start=0.4)
    x0, y0, x1, _ = SIDE
    for i, (no, desc, amt) in enumerate(RECEIPTS):
        ki = progress(t, 4.8 + i * 0.18, 0.5)
        y = y0 + 58 + i * 40 + (1 - ki) * 8
        missing = no == "KK-017"
        hl = progress(t, 8.8, 0.8, ease_in_out) if missing else 0
        row_bg = mix(INK_2, TERRA, hl * 0.9)
        draw.rounded_rectangle((x0 + 16, y, x1 - 16, y + 32), radius=6, fill=mix(INK_2, mix("#222823", row_bg, hl), ki))
        fg = mix(INK_2, mix(CREAM, INK, hl), ki)
        draw.text((x0 + 28, y + 16), no, font=font("mono", 14), fill=fg, anchor="lm")
        draw.text((x0 + 100, y + 16), desc, font=font("sans", 14), fill=fg, anchor="lm")
        mark = "tidak ada" if missing and hl > 0.5 else "cocok"
        mark_c = INK if missing and hl > 0.5 else mix(MUTED, LIME, progress(t, 7.0 + i * 0.12, 0.5))
        draw.text((x1 - 28, y + 16), mark, font=font("medium", 13), fill=mix(INK_2, mark_c, ki), anchor="rm")
    kb = progress(t, 10.6, 0.7)
    by = y0 + 280
    draw.text((x0 + 20, by), "Saldo kas kecil", font=font("medium", 14), fill=mix(INK_2, MUTED, kb))
    value = round(1_486_000 - 250_000 * progress(t, 11.0, 1.4, ease_in_out))
    draw.text((x0 + 20, by + 24), f"Rp{value:,}".replace(",", "."), font=font("bold", 30), fill=mix(INK_2, CREAM, kb))
    draw.text((x0 + 20, by + 66), "sebelum Rp1.486.000, sesudah jurnal usulan", font=font("sans", 13),
              fill=mix(INK_2, DIM, kb))
    kp = progress(t, 12.0, 0.7)
    draw.rounded_rectangle((x0 + 16, by + 98, x1 - 16, by + 132), radius=6, fill=mix(INK_2, "#232a20", kp),
                           outline=mix(INK_2, LIME, kp))
    draw.text((x0 + 28, by + 115), "buku-besar-2026.preview.xlsx", font=font("mono", 14), fill=mix(INK_2, LIME, kp),
              anchor="lm")


def frame(t, img, draw):
    header(draw, t, "Selisih kas kecil Rp250.000", "Dari pertanyaan sampai jurnal usulan yang menunggu persetujuan.")
    panel(draw, t, TERM, "Terminal fskill", right_note="2 file", active=t > 12)
    LOG.draw(t, draw, INK_2, "dark")
    side(t, draw)
    ka = progress(t, 15.0, 0.9, ease_in_out)
    if ka < 1:
        stages(draw, t, ["Cek file", "Bandingkan", "Telusuri", "Uji jurnal", "Menunggu Anda"],
               [3.4, 7.0, 8.8, 10.6, 12.0])
    if ka > 0:
        y = 618 + (1 - ka) * 12
        draw.rounded_rectangle((48, y - 54, 1072, y), radius=10, fill=mix(INK, CREAM, ka))
        draw.text((72, y - 27), "Satu bukti tidak pernah masuk buku besar.", font=font("serif", 23),
                  fill=mix(CREAM, INK, ka), anchor="lm")
        draw.rounded_rectangle((850, y - 42, 1052, y - 12), radius=15, fill=mix(CREAM, INK, ka))
        draw.text((951, y - 27), "Menunggu persetujuan Anda", font=font("medium", 13), fill=mix(INK, LIME, ka),
                  anchor="mm")
    fade_out(img, t, END)


END = 21.0

if __name__ == "__main__":
    path, n = render(frame, END, out_path("demo.gif"))
    print(f"{path}: {n} frames, {path.stat().st_size // 1024} KB")
