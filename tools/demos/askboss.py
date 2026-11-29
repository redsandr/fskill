"""Askboss demo: the same request without and with Askboss. Fictional company and figures.

    python tools/demos/askboss.py [output.gif]
"""
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from motion import (CREAM, DIM, INK, INK_2, LIME, LINE, MUTED, OLIVE, PAPER, ROOT, TERRA, Chat,  # noqa: E402
                    ease_in_out, font, mix, progress, render)

W, H = 1120, 630
CHAT = (56, 104, 600, 548)
PANEL = (636, 96, 1072, 556)


def header(draw, t, label, start, bg, fg):
    k = progress(t, start, 0.6)
    draw.text((56, 44), label, font=font("bold", 15), fill=mix(bg, fg, k))
    draw.text((1064, 44), "CONTOH FIKTIF", font=font("bold", 13), fill=mix(bg, MUTED, k), anchor="ra")


# ---------------- act 1: without Askboss ----------------

ACT1_CHAT = (Chat(CHAT)
             .add(0.4, "user", "bantu persiapkan tutup buku november")
             .add(2.2, "ai", "Saya sarankan 9 sheet baru, pivot otomatis, dan makro rekonsiliasi.")
             .add(3.9, "user", "ok")
             .add(4.7, "ai", "Saya tambahkan dashboard KPI, kode warna 6 status, dan rumus dinamis.")
             .add(6.5, "user", "ok semua")
             .add(7.5, "ai", "File sudah saya ubah: 14 sheet, 2.300 rumus.")
             .add(9.6, "user", "kolom mana yang harus saya isi?", colour=TERRA, space=10))

GRID_COLS, GRID_ROWS = 12, 15
_rng = random.Random(7)
_CELLS = [(c, r) for r in range(GRID_ROWS) for c in range(GRID_COLS)]
_rng.shuffle(_CELLS)
CELL_TIMES = {cell: 2.4 + i * (6.4 / len(_CELLS)) for i, cell in enumerate(_CELLS)}
CELL_COLOURS = {cell: _rng.choice([TERRA, OLIVE, LIME, MUTED, TERRA, LIME]) for cell in _CELLS}


def sheet(draw, t, box, dense_from=None, simple=False):
    """A miniature workbook. Dense: cells fill with colour over time. Simple: original plus one checklist column."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=8, fill=PAPER)
    cw = (x1 - x0 - 28) / GRID_COLS
    ch = (y1 - y0 - 74) / GRID_ROWS
    for (c, r) in _CELLS:
        cx, cy = x0 + 14 + c * cw, y0 + 52 + r * ch
        base = "#ffffff" if c else "#ece9dc"
        colour = base
        if simple:
            colour = LIME if c == GRID_COLS - 1 else base
        elif dense_from is not None:
            colour = mix(base, CELL_COLOURS[(c, r)], progress(t, dense_from + CELL_TIMES[(c, r)] - 2.4, 0.4))
        draw.rectangle((cx + 1, cy + 1, cx + cw - 1, cy + ch - 1), fill=colour)
    draw.line((x0 + 14, y0 + 52, x1 - 14, y0 + 52), fill=LINE)


def act1(t, img, draw):
    header(draw, t, "01 / TANPA ASKBOSS", 0.0, INK, LIME)
    ACT1_CHAT.draw(t, draw, INK, "dark")
    box = (PANEL[0], PANEL[1] + 8, PANEL[2], PANEL[3] - 40)
    sheet(draw, t, box, dense_from=2.4)
    tabs = round(1 + 8 * progress(t, 2.2, 1.0, ease_in_out) + 5 * progress(t, 6.6, 1.4, ease_in_out))
    formulas = round(2300 * progress(t, 4.7, 3.4, ease_in_out) / 10) * 10
    draw.text((box[0] + 14, box[1] + 16), "tutup-buku-nov.xlsx", font=font("medium", 16), fill=INK)
    meta = f"{tabs} sheet · {formulas:,} rumus".replace(",", ".")
    draw.text((box[2] - 14, box[1] + 16), meta, font=font("sans", 15), fill=DIM, anchor="ra")
    k = progress(t, 11.0, 0.8)
    draw.text((56, 580), "Semua rekomendasi di-OK-kan. Sekarang pemiliknya tidak paham filenya sendiri.",
              font=font("sans", 19), fill=mix(INK, TERRA, k))


# ---------------- act 2: with Askboss ----------------

A = 15.8
ACT2_CHAT = (Chat(CHAT)
             .add(A + 0.2, "user", "fskill askboss: bantu persiapkan tutup buku november")
             .add(A + 2.4, "note", "Membaca file dulu, tanpa bertanya.")
             .add(A + 3.4, "ai", "Ketemu: November 2026 · 2 cabang · 4 rekening bank.")
             .add(A + 6.4, "q", "Q1  Batas dokumen masuk tanggal berapa?", space=8)
             .add(A + 7.2, "q", "Q2  Siapa yang mengunci periode?")
             .add(A + 8.0, "rec", "Rekomendasi: tetap di file Anda, cukup tambah 1 checklist.")
             .add(A + 8.9, "note", "Ambang akrual ditanya setelah Q1. Menunggu jawaban Anda.")
             .add(A + 10.4, "user", "batas 5 des, yang kunci kepala keuangan. pajak nanti tanya konsultan", space=8)
             .add(A + 13.6, "ai", "Tercatat. Satu pertanyaan lagi:", space=8)
             .add(A + 14.3, "q", "Q3  Ambang akrual berapa?")
             .add(A + 15.0, "rec", "Rekomendasi: Rp1.000.000, supaya checklist tetap pendek.")
             .add(A + 16.6, "user", "oke", space=8)
             .add(A + 17.8, "ai", "Ringkasan: batas 5 Des · kunci kepala keuangan · akrual Rp1.000.000 · "
                                  "pajak menunggu konsultan. Benar?", space=8)
             .add(A + 20.2, "user", "ya")
             .add(A + 21.0, "ok", "Rencana dibuat. Cek rencana lulus.", space=8))

STYLE = {
    "diusulkan": (INK_2, CREAM, CREAM),
    "menunggu Q1": (INK_2, DIM, MUTED),
    "terbukti": (LIME, LIME, INK),
    "dikonfirmasi": (LIME, LIME, INK),
    "menunggu konsultan": (TERRA, TERRA, INK),
}
NODES = [
    ("F1", "Periode November 2026", A + 3.6, [(0, "terbukti")]),
    ("F2", "2 cabang", A + 3.8, [(0, "terbukti")]),
    ("F3", "4 rekening bank", A + 4.0, [(0, "terbukti")]),
    ("D1", "Batas dokumen", A + 5.0, [(0, "diusulkan"), (A + 13.0, "dikonfirmasi")]),
    ("D2", "Pengunci periode", A + 5.2, [(0, "diusulkan"), (A + 13.2, "dikonfirmasi")]),
    ("D3", "Ambang akrual", A + 5.4, [(0, "diusulkan"), (A + 8.9, "menunggu Q1"), (A + 13.4, "diusulkan"),
                                      (A + 17.8, "dikonfirmasi")]),
    ("T1", "Pajak", A + 5.6, [(0, "diusulkan"), (A + 13.4, "menunggu konsultan")]),
]


def node(draw, t, y, nid, label, start, changes, panel_bg):
    appear = progress(t, start, 0.5)
    if appear <= 0:
        return
    past = [s for s in changes if t >= s[0]]
    cur_t, cur = past[-1]
    prev = past[-2][1] if len(past) > 1 else cur
    k = progress(t, cur_t, 0.7, ease_in_out) if len(past) > 1 else 1.0
    fill = mix(STYLE[prev][0], STYLE[cur][0], k)
    edge = mix(STYLE[prev][1], STYLE[cur][1], k)
    fg = STYLE[cur][2]
    x0 = PANEL[0] + 20 + (1 - appear) * 18
    box = (x0, y, PANEL[2] - 20, y + 42)
    draw.rounded_rectangle(box, radius=7, fill=mix(panel_bg, fill, appear), outline=mix(panel_bg, edge, appear),
                           width=2)
    text = mix(panel_bg, fg, appear)
    draw.text((x0 + 14, y + 21), nid, font=font("bold", 15), fill=text, anchor="lm")
    draw.text((x0 + 52, y + 21), label, font=font("sans", 16), fill=text, anchor="lm")
    if len(past) > 1 and k < 1:
        old_k, new_k = 1 - min(1, k / 0.45), max(0, (k - 0.55) / 0.45)
        draw.text((box[2] - 14, y + 21), prev, font=font("sans", 14), fill=mix(fill, STYLE[prev][2], old_k), anchor="rm")
        draw.text((box[2] - 14, y + 21), cur, font=font("sans", 14), fill=mix(fill, fg, new_k), anchor="rm")
    else:
        draw.text((box[2] - 14, y + 21), cur, font=font("sans", 14), fill=mix(mix(panel_bg, fill, appear), fg, appear),
                  anchor="rm")


def act2(t, img, draw):
    header(draw, t, "02 / DENGAN ASKBOSS", A, INK, LIME)
    ACT2_CHAT.draw(t, draw, INK, "dark")
    k = progress(t, A + 3.2, 0.6)
    panel_bg = INK_2
    draw.rounded_rectangle(PANEL, radius=12, fill=mix(INK, panel_bg, k))
    draw.text((PANEL[0] + 20, PANEL[1] + 20), "POHON KEPUTUSAN", font=font("bold", 13), fill=mix(INK, MUTED, k))
    for i, (nid, label, start, changes) in enumerate(NODES):
        node(draw, t, PANEL[1] + 52 + i * 52, nid, label, start, changes, panel_bg)
    kf = progress(t, A + 5.0, 0.6)
    fy = PANEL[3] - 30
    draw.ellipse((PANEL[0] + 22, fy - 5, PANEL[0] + 32, fy + 5), fill=mix(panel_bg, LIME, kf))
    draw.text((PANEL[0] + 42, fy), "File Excel: belum diubah", font=font("medium", 15), fill=mix(panel_bg, CREAM, kf),
              anchor="lm")
    ks = progress(t, A + 21.6, 0.8)
    draw.text((56, 580), "Rencana: draf  ·  Pajak: menunggu konsultan  ·  Koreksi: belum diminta",
              font=font("medium", 18), fill=mix(INK, LIME, ks))


# ---------------- act 3: side by side ----------------

B = A + 24.6


def act3(t, img, draw):
    k = progress(t, B, 0.7)
    for i, (title, kwargs) in enumerate((("Tanpa askboss", {"dense_from": -100}), ("Dengan askboss", {"simple": True}))):
        ki = progress(t, B + 0.2 + i * 0.35, 0.8)
        x0 = 120 + i * 460
        dy = (1 - ki) * 24
        box = (x0, 130 + dy, x0 + 420, 430 + dy)
        sheet(draw, t, box, **kwargs)
        draw.text((x0, 96 + dy), title, font=font("bold", 18), fill=mix(INK, (TERRA, LIME)[i], ki))
        meta = "14 sheet · 2.300 rumus" if i == 0 else "file asli + 1 checklist"
        draw.text((x0 + 14, box[1] + 16), meta, font=font("sans", 15), fill=mix(PAPER, DIM, ki))
    kt = progress(t, B + 1.6, 1.0)
    draw.text((W / 2, 500), "Askboss bertanya dulu. Anda tetap paham file Anda.", font=font("serif", 34),
              fill=mix(INK, CREAM, kt), anchor="mm")
    _ = k


END = B + 7.0


def frame(t, img, draw):
    if t < 14.2:
        act1(t, img, draw)
        return
    if t < A:
        act1(t, img, draw)
        f = progress(t, 14.2, 1.0, ease_in_out)
        img.paste(Image.blend(img, Image.new("RGB", img.size, INK), f))
        return
    if t < B:
        act2(t, img, draw)
        if t > B - 0.8:
            f = progress(t, B - 0.8, 0.8, ease_in_out)
            img.paste(Image.blend(img, Image.new("RGB", img.size, INK), f))
        return
    act3(t, img, draw)
    if t > END - 0.9:
        f = progress(t, END - 0.9, 0.9, ease_in_out)
        img.paste(Image.blend(img, Image.new("RGB", img.size, INK), f))


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / "demo-askboss.gif"
    path, n = render(frame, END, out, fps=20, size=(W, H))
    print(f"{path}: {n} frames, {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
