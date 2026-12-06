"""Hero demo for 2.0: the agent traces a bank difference and proves the fix; the operator applies it.

    python tools/demos/hero.py [output.gif]
"""
from common import (CREAM, DIM, INK, INK_2, LIME, MUTED, W, ease_in_out, fade_out, font, header, mix, out_path,
                    panel, progress, render, stages)
from motion import OLIVE, TERRA, Chat

TERM = (48, 132, 640, 552)
BAL = (656, 132, 1072, 312)
OPS = (656, 328, 1072, 552)

LOG = (Chat((TERM[0] + 22, TERM[1] + 54, TERM[2] - 20, TERM[3] - 16), size=15, line_gap=6)
       .add(0.6, "user", "Saldo bank November di buku besar beda dengan rekening koran. Tolong cek.", prefix="staf › ")
       .add(3.6, "ai", "01 preflight   3 file, sidik sumber dicatat", space=6)
       .add(4.5, "ai", "02 inventory   8 sheet, hanya sheet Nov yang dibaca")
       .add(5.6, "ai", "03 tie         rekening koran vs buku besar: 410 cocok, 2 selisih")
       .add(7.0, "warn", "04 telusuri    JU-1188 dan JU-1191: transfer 28 Nov tercatat 2x")
       .add(8.0, "warn", " " * 15 + "biaya admin 30 Nov Rp15.000 belum dijurnal")
       .add(9.4, "ai", "05 simulate    2 jurnal usulan, saldo sama dengan bank")
       .add(10.6, "ai", "06 preview     buku-besar.preview.xlsx, kode 7F3A21C9")
       .add(11.8, "q", "STOP  usulan siap. Penerapan oleh operator.", bar=LIME, colour=INK, space=4)
       .add(13.0, "note", "07 evidence    lembar bukti: file, cek, temuan, pertanyaan terbuka", space=4))

OPS_LOG = (Chat((OPS[0] + 20, OPS[1] + 50, OPS[2] - 16, OPS[3] - 12), size=14, line_gap=5)
           .add(14.2, "user", "apply --ledger buku-besar.xlsx", prefix="operator $ ", cps=32)
           .add(15.8, "note", "bukti dan preview dibuat ulang secara privat")
           .add(16.5, "ai", "kode 7F3A21C9 cocok · ketik APPLY <kode>")
           .add(17.6, "user", "APPLY 7F3A21C9", prefix="> ", cps=26)
           .add(18.6, "ai", "lock · backup terverifikasi · tanda terima")
           .add(19.4, "ok", "diterapkan · integritas lulus"))


def idr(n):
    return f"Rp{n:,}".replace(",", ".")


def balance(t, draw):
    panel(draw, t, BAL, "Bank vs buku besar", start=0.4, active=t > 19.4)
    x0, y0, x1, _ = BAL
    k = progress(t, 5.6, 0.7)
    gap = 2_655_000
    after = progress(t, 9.6, 1.6, ease_in_out)
    applied = t >= 19.4
    value = round(gap * (1 - after))
    colour = mix(TERRA, LIME, after)
    draw.text((x0 + 20, y0 + 52), "Selisih saldo 30 Nov", font=font("medium", 14), fill=mix(INK_2, MUTED, k))
    draw.text((x0 + 20, y0 + 74), idr(value), font=font("bold", 38), fill=mix(INK_2, colour, k))
    note = "di buku besar, setelah operator" if applied else ("di pratinjau, buku asli belum berubah" if after > 0.5
                                                             else "buku besar lebih besar")
    draw.text((x0 + 20, y0 + 124), note, font=font("sans", 13), fill=mix(INK_2, LIME if applied else DIM, k))
    for i, (label, amt, start) in enumerate((("Balik JU-1191", "-2.640.000", 9.4), ("Biaya admin bank", "-15.000", 9.7))):
        ki = progress(t, start, 0.5)
        y = y0 + 148 + i * 0  # one line, two chips side by side
        cx = x0 + 20 + i * 200
        draw.text((cx, y), f"{label}  {amt}", font=font("mono", 12), fill=mix(INK_2, OLIVE if not applied else LIME, ki))


def operator(t, draw):
    on = t >= 13.6
    panel(draw, t, OPS, "Terminal operator", start=13.6 if on else 99, right_note="akun terpisah",
          active=13.6 < t < 19.4)
    if not on:
        x0, y0, x1, y1 = OPS
        k = progress(t, 0.6, 0.7)
        draw.rounded_rectangle(OPS, radius=12, outline=mix(INK, "#2c332e", k), width=1)
        draw.text(((x0 + x1) / 2, (y0 + y1) / 2 - 10), "Agent tidak bisa mengubah buku sumber.",
                  font=font("sans", 14), fill=mix(INK, DIM, k), anchor="mm")
        draw.text(((x0 + x1) / 2, (y0 + y1) / 2 + 14), "Penerapan menunggu operator.", font=font("sans", 14),
                  fill=mix(INK, DIM, k), anchor="mm")
        return
    OPS_LOG.draw(t, draw, INK_2, "dark")


def frame(t, img, draw):
    header(draw, t, "Dari pertanyaan ke koreksi yang terbukti", "Agent menelusuri dan menguji. Operator yang menerapkan.")
    panel(draw, t, TERM, "Agent · fskill", right_note="baca saja", active=11.8 < t < 13.6)
    LOG.draw(t, draw, INK_2, "dark")
    balance(t, draw)
    operator(t, draw)
    ka = progress(t, 21.0, 0.9, ease_in_out)
    if ka < 1:
        stages(draw, t, ["Tanya", "Telusuri", "Uji jurnal", "Pratinjau", "Operator"], [0.6, 5.6, 9.4, 10.6, 14.2])
    if ka > 0:
        y = 618 + (1 - ka) * 12
        draw.rounded_rectangle((48, y - 54, W - 48, y), radius=10, fill=mix(INK, CREAM, ka))
        draw.text((72, y - 27), "Setiap angka ada sumbernya.", font=font("serif", 24), fill=mix(CREAM, INK, ka),
                  anchor="lm")
        draw.rounded_rectangle((812, y - 42, W - 68, y - 12), radius=15, fill=mix(CREAM, INK, ka))
        draw.text(((812 + W - 68) / 2, y - 27), "Koreksi diuji sebelum diterapkan", font=font("medium", 13),
                  fill=mix(INK, LIME, ka), anchor="mm")
    fade_out(img, t, END)


END = 26.0

if __name__ == "__main__":
    path, n = render(frame, END, out_path("demo-hero.gif"))
    print(f"{path}: {n} frames, {path.stat().st_size // 1024} KB")
