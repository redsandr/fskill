"""Release-history demo: every tag from 0.1.0 to the current version, grouped into milestones.

Dates and features follow CHANGELOG.md. Add a milestone here when a release changes what users get.

    python tools/demos/versi.py [output.gif]
"""
from common import (CREAM, DIM, EDGE, INK, INK_2, LIME, MUTED, VERSION, W, ease_in_out, fade_out, font, mix,
                    out_path, progress, render)
from motion import OLIVE, TERRA, ease_out, wrap

TAGS = ["0.1.0", "0.1.1", "0.1.2", "0.1.3", "0.2.0", "0.3.0", "0.4.0", "0.5.0", "0.6.0", "0.7.0", "0.8.0",
        "0.9.0", "1.0.0", "1.1.0", "1.1.1", "1.2.0", "1.3.0", "1.3.1", "1.3.2", "1.4.0", "2.0.0"]

# (first tag, last tag, label, date, title, bullets, capability chip)
MILESTONES = [
    ("0.1.0", "0.2.0", "0.1 – 0.2", "29 Nov 2026", "Metode inti",
     ["9 aturan keras dan 8 langkah untuk setiap pekerjaan", "13 cek baca-saja, dari preflight sampai integrity",
      "Run log: setiap angka bisa ditelusuri ke sumber"], "Bukti per angka"),
    ("0.3.0", "0.4.0", "0.3 – 0.4", "29 Nov 2026", "Pratinjau dulu, baru terapkan",
     ["Pratinjau .xlsx dengan saldo sebelum dan sesudah", "Kode persetujuan untuk tepat satu pratinjau",
      "Backup dibuat sebelum file sumber diganti"], "Pratinjau"),
    ("0.5.0", "0.7.0", "0.5 – 0.7", "29 Nov 2026", "Rencana dan hemat konteks",
     ["Step 0: target besar jadi rencana yang bisa diukur", "inventory --brief, find, dan tie yang ringkas",
      "Membaca VBA langsung dari file, tanpa Excel"], "Rencana"),
    ("0.8.0", "0.9.0", "0.8 – 0.9", "29 Nov 2026", "Askboss dan pemasangan satu baris",
     ["Askboss: tanya dulu sebelum mengerjakan", "Demo bergerak untuk setiap kasus",
      "npx skills add redsandr/fskill -g"], "Askboss"),
    ("1.0.0", "1.1.1", "1.0 – 1.1", "29 – 30 Nov 2026", "Daftar tugas disetujui dulu",
     ["Draf to-do list sebelum ada pekerjaan", "plan --edit: hapus, tambah, setujui",
      "Kode persetujuan terikat ke bukti simulasi"], "To-do list"),
    ("1.2.0", "1.2.0", "1.2", "2 Des 2026", "Catatan lengkap untuk cek besar",
     ["NOTHING TESTED bila tidak ada baris terbaca", "Output besar disimpan utuh di run-detail",
      "tie: 20 selisih di layar, sisanya di log"], "Catatan utuh"),
    ("1.3.0", "1.3.2", "1.3", "3 – 5 Des 2026", "Persetujuan yang terikat isi",
     ["Persetujuan terikat kata, pemilik, dan target tugas", "Balasan lebih singkat, satu pertanyaan",
      "Pemberitahuan rilis baru dalam satu baris"], "Persetujuan terikat"),
    ("1.4.0", "1.4.0", "1.4", "5 Des 2026", "Usulan wajib punya pratinjau",
     ["evidence --check menolak usulan tanpa kode", "--out: semua hasil ke satu folder",
      "Haiku: 10 dari 10 run lulus semua aturan"], "Satu folder hasil"),
    ("2.0.0", "2.0.0", "2.0", "5 Des 2026", "Operator yang menerapkan",
     ["Terminal operator, lock, backup, tanda terima", "Pilih satu sheet: 2,127 → 0,891 detik",
      "Mesin cek modular, perintah tetap fcheck.py"], "Operator terpisah"),
]

STEP = 2.6
T0 = 1.4
END = T0 + STEP * len(MILESTONES) + 5.2
TRACK = (88, 168, W - 88)
CARD = (48, 222, 700, 560)
STACK = (720, 222, 1072, 560)


def tag_x(tag):
    x0, _, x1 = TRACK
    return x0 + (x1 - x0) * TAGS.index(tag) / (len(TAGS) - 1)


def current(t):
    i = max(0, min(len(MILESTONES) - 1, int((t - T0) // STEP)))
    return i, (t - T0) - STEP * i


def track(t, draw):
    x0, y, x1 = TRACK
    k = progress(t, 0.2, 0.8)
    draw.line((x0, y, x1, y), fill=mix(INK, EDGE, k), width=3)
    idx, local = current(t)
    m = MILESTONES[idx]
    prev = MILESTONES[idx - 1] if idx else None
    move = progress(local, 0, 0.9, ease_in_out) if t >= T0 else 0
    head_from = tag_x(prev[1]) if prev else x0
    head = head_from + (tag_x(m[1]) - head_from) * move if t >= T0 else x0
    draw.line((x0, y, head, y), fill=LIME, width=3)
    for tag in TAGS:
        x = tag_x(tag)
        passed = x <= head + 0.5
        major = tag.endswith(".0.0") or tag == "0.1.0"
        r = 6 if major else 4
        draw.ellipse((x - r, y - r, x + r, y + r), fill=LIME if passed else mix(INK, "#3a423b", k))
        if major:
            draw.text((x, y + 16), f"v{tag[:-2]}", font=font("mono", 12), fill=CREAM if passed else MUTED, anchor="ma")
    n = sum(tag_x(tg) <= head + 0.5 for tg in TAGS)
    draw.text((W - 48, 132), f"{n} / {len(TAGS)} rilis", font=font("mono_bold", 14), fill=LIME, anchor="ra")


def card(t, draw):
    idx, local = current(t)
    m = MILESTONES[idx]
    k = progress(local, 0.15, 0.6) if t >= T0 else 0
    out = progress(local, STEP - 0.35, 0.35, ease_in_out) if idx < len(MILESTONES) - 1 else 0
    k *= 1 - out
    x0, y0, x1, y1 = CARD
    draw.rounded_rectangle(CARD, radius=14, fill=INK_2, outline=mix(INK_2, LIME if idx == len(MILESTONES) - 1 else EDGE,
                                                                   progress(t, 0.4, 0.6)))
    dy = (1 - ease_out(k)) * 14
    draw.text((x0 + 28, y0 + 26 + dy), f"v{m[2]}", font=font("bold", 64), fill=mix(INK_2, LIME, k))
    draw.text((x1 - 28, y0 + 40 + dy), m[3], font=font("mono", 14), fill=mix(INK_2, MUTED, k), anchor="ra")
    draw.text((x0 + 30, y0 + 116 + dy), m[4], font=font("serif", 30), fill=mix(INK_2, CREAM, k))
    for i, line in enumerate(m[5]):
        ki = progress(local, 0.45 + i * 0.22, 0.5) * (1 - out) if t >= T0 else 0
        y = y0 + 180 + i * 46 + (1 - ki) * 8
        draw.rounded_rectangle((x0 + 30, y + 6, x0 + 38, y + 14), radius=2, fill=mix(INK_2, OLIVE, ki))
        for j, part in enumerate(wrap(line, font("sans", 18), x1 - x0 - 90)[:1]):
            draw.text((x0 + 52, y), part, font=font("sans", 18), fill=mix(INK_2, CREAM, ki))


def stack(t, draw):
    x0, y0, x1, y1 = STACK
    k = progress(t, 0.4, 0.6)
    draw.rounded_rectangle(STACK, radius=14, fill=INK_2, outline=mix(INK_2, EDGE, k))
    draw.text((x0 + 22, y0 + 20), "Kemampuan yang terkumpul", font=font("bold", 16), fill=mix(INK_2, CREAM, k))
    idx, local = current(t)
    for i, m in enumerate(MILESTONES):
        start = T0 + STEP * i + 0.6
        ki = progress(t, start, 0.5)
        if not ki:
            continue
        row, col = i // 2, i % 2
        bx = x0 + 22 + col * 160
        by = y0 + 60 + row * 52 + (1 - ki) * 10
        latest = i == idx and t < END - 5.0
        fill = mix(INK_2, "#2b3324" if not latest else LIME, ki)
        fg = mix(INK_2, INK if latest else CREAM, ki)
        draw.rounded_rectangle((bx, by, bx + 150, by + 40), radius=8, fill=fill)
        draw.text((bx + 12, by + 8), f"v{m[2].split(' ')[0]}", font=font("mono", 11), fill=mix(fill, OLIVE if not latest else INK, ki))
        draw.text((bx + 12, by + 22), m[6], font=font("medium", 13), fill=fg)


def outro(t, draw):
    ka = progress(t, END - 4.6, 0.9, ease_in_out)
    if not ka:
        return
    y = 600 - (1 - ka) * 10
    draw.rounded_rectangle((48, y - 30, W - 48, y + 14), radius=10, fill=mix(INK, CREAM, ka))
    draw.text((70, y - 8), "Berikutnya: alur satu hasil, dari folder mentah ke satu workbook review.",
              font=font("serif", 19), fill=mix(CREAM, INK, ka), anchor="lm")
    draw.text((W - 70, y - 8), "kandidat", font=font("medium", 13), fill=mix(CREAM, TERRA, ka), anchor="rm")


def frame(t, img, draw):
    k = progress(t, 0.0, 0.8)
    draw.text((48, 30), "fskill", font=font("bold", 15), fill=mix(INK, CREAM, k))
    draw.ellipse((96, 40, 102, 46), fill=mix(INK, LIME, k))
    draw.text((112, 30), "/  riwayat versi", font=font("sans", 15), fill=mix(INK, MUTED, k))
    draw.text((W - 48, 30), f"FSKILL {VERSION}", font=font("bold", 13), fill=mix(INK, MUTED, k), anchor="ra")
    draw.text((48, 56), f"Dari 0.1 sampai {VERSION.rsplit('.', 1)[0]}", font=font("bold", 30), fill=mix(INK, CREAM, k))
    draw.text((48, 98), "21 rilis dalam tujuh hari, 29 November sampai 5 Desember 2026.", font=font("sans", 16),
              fill=mix(INK, MUTED, k))
    track(t, draw)
    card(t, draw)
    stack(t, draw)
    outro(t, draw)
    if t < END - 4.6:
        draw.text((48, 586), "Tanggal dan isi mengikuti CHANGELOG.md", font=font("sans", 13), fill=DIM)
    fade_out(img, t, END)


if __name__ == "__main__":
    path, n = render(frame, END, out_path("demo-versions.gif"))
    print(f"{path}: {n} frames, {path.stat().st_size // 1024} KB")
