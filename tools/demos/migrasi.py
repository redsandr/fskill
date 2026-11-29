"""Migration demo: a plan from approval to the staff's decision to switch. Fictional books.

    python tools/demos/migrasi.py [output.gif]
"""
from common import (CREAM, DIM, EDGE, INK, INK_2, LIME, MUTED, W, ease_in_out, fade_out, font, header, mix,
                    out_path, panel, progress, render, stages)
from motion import TERRA, Chat

TERM = (48, 132, 760, 552)
PLAN = (776, 132, 1072, 552)

LOG = (Chat((TERM[0] + 22, TERM[1] + 54, TERM[2] - 20, TERM[3] - 16), size=16, line_gap=6)
       .add(0.5, "user", "File Excel lama berat banget. Bisa bantu tim pindah ke file baru tanpa bikin angka laporan "
                         "berubah?", prefix="staf › ")
       .add(4.0, "ok", "fskill › Saya susun rencana migrasi.", space=6)
       .add(4.8, "ai", "Target   0 selisih per bulan dan cabang, Jan-Mar.")
       .add(5.4, "ai", "Tugas    petakan, bandingkan, telusuri, lalu uji ulang.")
       .add(6.0, "note", "Keputusan pindah tetap di tangan staf.")
       .add(6.8, "warn", "Menunggu persetujuan rencana ...")
       .add(8.6, "user", "Rencananya oke. Mulai cek.", prefix="staf › ", space=6)
       .add(9.8, "note", "Memetakan 3 file dan 6 total bulan/cabang ...")
       .add(11.0, "ai", "Perbandingan selesai. 5 cocok, 1 selisih.")
       .add(12.2, "ai", "Februari / Cabang Selatan: lama Rp131.374.000, baru Rp127.043.500")
       .add(13.2, "warn", "Selisih Rp4.330.500 ditemukan di Harian, baris 90.")
       .add(14.0, "ai", "Penjualan 14 Februari belum masuk rekap baru.")
       .add(15.2, "ok", "fskill › Saya buat salinan pratinjau dan uji ulang.", space=6)
       .add(16.2, "note", "Sebelum  5 cocok · 1 selisih")
       .add(17.0, "ok", "Sesudah  6 cocok · 0 selisih")
       .add(17.6, "note", "Pratinjau: rekap-baru-pratinjau.xlsx")
       .add(19.0, "user", "Sudah saya cek. Tim bisa pindah.", prefix="staf › ", space=6)
       .add(20.6, "ok", "fskill › Keputusan pindah dicatat di rencana.")
       .add(21.4, "note", "Bukti: file pratinjau dan hasil cek ulang."))

TASKS = [("Petakan file", 9.8, 10.6), ("Bandingkan rekap", 10.6, 11.4), ("Telusuri selisih", 11.4, 13.6),
         ("Perbaiki dan uji ulang", 14.4, 17.4), ("Putuskan pindah", 17.8, 21.0)]


def plan(t, draw):
    panel(draw, t, PLAN, "Rencana migrasi", start=0.3)
    x0, y0, x1, y1 = PLAN
    k0 = 1 - progress(t, 3.8, 0.5)
    if k0 > 0:
        draw.text((x0 + 20, y0 + 56), "Belum disusun" if t < 2.0 else "Sedang disusun", font=font("sans", 14),
                  fill=mix(INK_2, MUTED, k0))
    done = 0
    for i, (name, doing, finish) in enumerate(TASKS):
        ki = progress(t, 4.2 + i * 0.2, 0.5)
        if not ki:
            continue
        y = y0 + 58 + i * 44 + (1 - ki) * 8
        kd = progress(t, doing, 0.5)
        kf = progress(t, finish, 0.6, ease_in_out)
        done += t >= finish
        cx, cy = x0 + 30, y + 12
        ring = mix(mix(DIM, TERRA, kd), LIME, kf)
        draw.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), outline=mix(INK_2, ring, ki), width=2,
                     fill=mix(INK_2, ring, ki * max(kd * 0.6, kf)))
        if kf > 0.5:
            draw.line((cx - 4, cy, cx - 1, cy + 4, cx + 5, cy - 4), fill=INK, width=2)
        draw.text((x0 + 48, cy), name, font=font("medium", 15), fill=mix(INK_2, mix(MUTED, CREAM, max(kd, kf)), ki),
                  anchor="lm")
    kt = progress(t, 4.8, 0.6)
    draw.line((x0 + 20, y1 - 74, x1 - 20, y1 - 74), fill=mix(INK_2, EDGE, kt))
    draw.text((x0 + 20, y1 - 60), "Target pemeriksaan", font=font("bold", 13), fill=mix(INK_2, MUTED, kt))
    draw.text((x0 + 20, y1 - 38), "0 selisih per bulan dan cabang", font=font("mono", 14), fill=mix(INK_2, CREAM, kt))
    return done


def frame(t, img, draw):
    header(draw, t, "Pindah ke workbook baru", "Dari permintaan sampai keputusan pindah yang dicatat.",
           tag="SIMULASI · DATA FIKTIF")
    panel(draw, t, TERM, "~/lembah-hijau/migrasi", start=0.2)
    LOG.draw(t, draw, INK_2, "dark")
    done = plan(t, draw)
    stages(draw, t, ["Permintaan", "Rencana", "Pemeriksaan", "Keputusan"], [0.5, 4.0, 8.6, 19.0])
    draw.text((W - 48, 592), f"{done} dari 5 tugas selesai", font=font("medium", 13), fill=LIME if done else MUTED,
              anchor="ra")
    fade_out(img, t, END)


END = 26.0

if __name__ == "__main__":
    path, n = render(frame, END, out_path("demo-terminal-migration.gif"))
    print(f"{path}: {n} frames, {path.stat().st_size // 1024} KB")
