"""Combination demos: fskill working alongside other finance and spreadsheet tools.

Each GIF follows one job through two tools and ends with what the team keeps. The other tools are drawn as
plain panels labelled by name, never as copies of their interfaces, and only with capabilities their own
documentation describes (December 2026). The cases and amounts are the ones used by the other demos.

    python tools/demos/alternatif.py [id|en] [output folder]
"""
import sys
from pathlib import Path

from common import (CREAM, EDGE, INK, INK_2, LIME, MUTED, ROOT, W, ease_in_out, fade_out, font, header, mix,
                    progress, render, stages)
from motion import OLIVE, TERRA, wrap

TOP, BOTTOM = 132, 540
COLUMNS = ((48, 392), (408, 752), (768, 1072))
END = 17.0
STARTS = (0.4, 5.4, 11.0)  # when each panel becomes active

# kind: q question, a answer, hit traced fact, warn open point, cmd fskill command, file artefact
SCENES = {
    "claude-excel": {
        "file": "demo-alt-claude-excel",
        "widgets": ((0, "grid", 2.6), (2, "zero", 14.4)),
        "title": {"id": "Claude for Excel + fskill", "en": "Claude for Excel + fskill"},
        "sub": {"id": "Claude for Excel menjelaskan isi workbook. fskill mengecek angkanya ke file lain.",
                "en": "Claude for Excel explains the workbook. fskill checks the numbers against other files."},
        "panels": ("Claude for Excel", "fskill", {"id": "Hasilnya", "en": "The result"}),
        "items": (
            ((0.8, "q", "Kenapa total Selatan Februari turun?", "Why did South's February total drop?"),
             (2.0, "a", "Angkanya diambil dari sheet Harian.", "The number comes from the Daily sheet."),
             (2.9, "hit", "Rekap sel C5: Rp127.043.500", "Recap cell C5: Rp127,043,500"),
             (3.7, "a", "Rumusnya benar. Datanya yang kurang.", "The formula is fine. Some data is missing."),
             (4.6, "warn", "Perlu dibandingkan dengan workbook lama.", "Needs comparing with the old workbook.")),
            ((5.8, "cmd", "Bandingkan workbook lama dan baru", "Compare old and new workbooks"),
             (6.7, "a", "5 total cocok, 1 kurang Rp4.330.500", "5 totals match, 1 is Rp4,330,500 short"),
             (7.6, "cmd", "Cari Rp4.330.500", "Find Rp4,330,500"),
             (8.5, "hit", "Harian baris 90: penjualan 14 Feb belum masuk", "Daily row 90: the 14 Feb sale is missing"),
             (9.5, "cmd", "Siapkan perbaikan", "Prepare the fix"),
             (10.3, "a", "Setelah diperbaiki: semua cocok", "After the fix: everything matches")),
            ((11.4, "file", "Laporan singkat: baris dan hasil cek", "Short report: rows and checks"),
             (12.0, "file", "Salinan workbook yang sudah diperbaiki", "Fixed copy of the workbook"),
             (12.6, "file", "Kode untuk menyetujui", "Code to approve the fix"),
             (13.6, "a", "Lanjut kerja di Excel dengan angka yang sudah pasti.", "Keep working in Excel, on numbers you can trust.")),
        ),
        "stages": {"id": ("Tanya di Excel", "Cek ke file lain", "Simpan buktinya"),
                   "en": ("Ask in Excel", "Check other files", "Keep the proof")},
    },
    "copilot": {
        "file": "demo-alt-copilot",
        "widgets": ((0, "bars", 2.2), (2, "zero", 14.4)),
        "title": {"id": "Copilot in Excel + fskill", "en": "Copilot in Excel + fskill"},
        "sub": {"id": "Copilot membuat ringkasan di Excel. fskill mengecek angkanya sebelum dikirim.",
                "en": "Copilot builds the summary in Excel. fskill checks the numbers before it goes out."},
        "panels": ("Copilot in Excel", "fskill", {"id": "Hasilnya", "en": "The result"}),
        "items": (
            ((0.8, "q", "Buat ringkasan penjualan per cabang, Jan sampai Mar.", "Summarise sales by branch, Jan to Mar."),
             (2.1, "a", "Tabel dan grafik dibuat di sheet baru.", "A table and a chart are added on a new sheet."),
             (3.0, "hit", "Selatan · Feb: Rp127.043.500", "South · Feb: Rp127,043,500"),
             (4.2, "warn", "Sebelum dikirim: angka ini dari mana?", "Before sending: where is this from?")),
            ((5.8, "cmd", "Cocokkan ringkasan dengan data harian", "Match the summary with daily data"),
             (6.7, "a", "Utara dan Timur cocok. Selatan kurang Rp4.330.500.", "North and East match. South is Rp4,330,500 short."),
             (7.6, "cmd", "Cari Rp4.330.500", "Find Rp4,330,500"),
             (8.5, "hit", "Baris 90 tidak ikut masuk ringkasan", "Row 90 was left out of the summary"),
             (9.5, "cmd", "Cek ulang", "Check again"),
             (10.3, "a", "Semua angka ada sumbernya.", "Every number has a source.")),
            ((11.4, "file", "Laporan: sumber tiap angka", "Report: the source of each number"),
             (12.0, "file", "Ringkasan diperbaiki di Copilot", "Summary fixed with Copilot"),
             (12.6, "file", "Cek ulang: 0 selisih", "Checked again: 0 differences"),
             (13.6, "a", "Grafik yang dikirim kini bisa dibuktikan.", "The chart you send now comes with proof.")),
        ),
        "stages": {"id": ("Buat ringkasan", "Cek angkanya", "Kirim dengan bukti"),
                   "en": ("Build the summary", "Check the numbers", "Send with proof")},
    },
    "finance-plugin": {
        "file": "demo-alt-finance-plugin",
        "widgets": ((1, "workpaper", 7.0), (2, "zero", 14.4)),
        "title": {"id": "fskill + Finance & Accounting plugin", "en": "fskill + Finance & Accounting plugin"},
        "sub": {"id": "fskill menemukan dan membuktikan selisihnya. Plugin menyiapkan dokumen kerjanya.",
                "en": "fskill finds and proves the difference. The plugin prepares the paperwork."},
        "panels": ("fskill", "Finance & Accounting plugin", {"id": "Hasilnya", "en": "The result"}),
        "items": (
            ((0.8, "q", "Saldo bank November beda dengan buku besar.", "November's bank balance doesn't match the ledger."),
             (1.8, "cmd", "Cocokkan bank dengan buku besar", "Match bank and ledger"),
             (2.7, "hit", "Transfer 28 Nov tercatat 2 kali", "The 28 Nov transfer is recorded twice"),
             (3.6, "hit", "Biaya bank Rp15.000 belum dicatat", "A Rp15,000 bank fee is not recorded"),
             (4.5, "a", "Bukti: file, cek, dan temuan.", "Proof: files, checks, findings.")),
            ((5.8, "q", "Buat rekonsiliasi November.", "Do the November reconciliation."),
             (6.8, "a", "Dokumen rekonsiliasi bank siap.", "The bank reconciliation is ready."),
             (7.8, "q", "Buat jurnal perbaikannya.", "Draft the fixing entries."),
             (8.8, "a", "Draf: batalkan transfer ganda, catat biaya bank.", "Draft: undo the double transfer, record the fee."),
             (9.9, "warn", "Dicek orang sebelum dicatat.", "Checked by a person before posting.")),
            ((11.4, "file", "Dokumen kerja + bukti fskill", "Paperwork + fskill proof"),
             (12.0, "file", "Jurnal sudah diuji fskill", "Entries tested by fskill"),
             (12.6, "file", "Disetujui, lalu diterapkan", "Approved, then applied"),
             (13.6, "a", "Plugin mengurus dokumen. fskill memastikan angkanya benar.",
              "The plugin does the paperwork. fskill makes sure the numbers are right.")),
        ),
        "stages": {"id": ("Buktikan selisih", "Siapkan dokumen", "Cek dan terapkan"),
                   "en": ("Prove the difference", "Prepare paperwork", "Check and apply")},
    },
    "power-query": {
        "file": "demo-alt-power-query",
        "widgets": ((0, "merge", 2.2), (2, "zero", 14.4)),
        "title": {"id": "Power Query + fskill", "en": "Power Query + fskill"},
        "sub": {"id": "Power Query merapikan data tiap bulan. fskill mencari selisihnya sampai ke file asli.",
                "en": "Power Query tidies the monthly exports. fskill finds each difference in the original file."},
        "panels": ("Power Query", "fskill", {"id": "Hasilnya", "en": "The result"}),
        "items": (
            ((0.8, "q", "Gabungkan kas kecil April dari tiap cabang.", "Combine April's petty cash from each branch."),
             (2.0, "a", "Digabung dan dirapikan jadi satu tabel.", "Combined and tidied into one table."),
             (3.0, "hit", "Nama file dan baris asli tetap dicatat.", "The original file and row are kept."),
             (4.1, "a", "Bulan depan tinggal refresh.", "Next month, just refresh.")),
            ((5.8, "cmd", "Cocokkan kas kecil dengan buku besar", "Match petty cash with the ledger"),
             (6.7, "a", "1 bukti kas belum dicatat, Rp250.000", "1 receipt not recorded, Rp250,000"),
             (7.6, "cmd", "Cari KK-017", "Find KK-017"),
             (8.5, "hit", "KK-017 \"Beli galon dan gas\", baris 18 file asli", "KK-017 \"water jugs and gas\", row 18 of the original"),
             (9.5, "cmd", "Uji perbaikannya", "Test the fix"),
             (10.3, "a", "Jurnal Rp250.000 diuji, buku tetap seimbang.", "The Rp250,000 entry is tested. The books still balance.")),
            ((11.4, "file", "Laporan menunjuk file asli", "Report points to the original file"),
             (12.0, "file", "Perbaikan + kode persetujuan", "Fix + approval code"),
             (12.6, "file", "Kueri yang sama untuk Mei", "Same query for May"),
             (13.6, "a", "Bulan depan: refresh, lalu cek lagi.", "Next month: refresh, then check again.")),
        ),
        "stages": {"id": ("Rapikan data", "Cari selisih", "Ulangi tiap bulan"),
                   "en": ("Tidy the data", "Find the difference", "Repeat monthly")},
    },
}

STYLE = {"q": ("sans", 15, CREAM), "a": ("sans", 15, "#c7cdc2"), "hit": ("medium", 15, LIME),
         "warn": ("medium", 15, TERRA), "cmd": ("medium", 14, CREAM), "file": ("medium", 14, CREAM)}


# Small visuals at the foot of a panel. Each starts at its own time and sits between WIDGET_TOP and BOTTOM - 18.
WIDGET_TOP = BOTTOM - 118


def w_grid(t, draw, x0, x1, start, lang, cell=(2, 2)):
    """A plain sheet grid with one cell picked out, the cell the answer links to."""
    k = progress(t, start, 0.6)
    if k <= 0:
        return
    cols, rows = 4, 4
    gx0, gy0 = x0 + 20, WIDGET_TOP + 6
    cw, ch = (x1 - x0 - 40) / cols, 22
    for c in range(cols):
        draw.text((gx0 + c * cw + cw / 2, gy0), "ABCD"[c], font=font("mono", 11), fill=mix(INK_2, MUTED, k), anchor="ma")
    for r in range(rows):
        y = gy0 + 16 + r * ch
        for c in range(cols):
            box = (gx0 + c * cw + 1, y, gx0 + (c + 1) * cw - 1, y + ch - 2)
            hit = (c, r) == cell
            on = progress(t, start + 0.8, 0.5) if hit else 0
            draw.rectangle(box, fill=mix(INK_2, mix("#232a24", "#2c3a25", on), k), outline=mix(INK_2, mix("#2c332e", LIME, on), k))
            if hit and on:
                draw.text(((box[0] + box[2]) / 2, y + 4), "127.043.500" if lang == "id" else "127,043,500",
                          font=font("mono", 10), fill=mix(INK_2, LIME, on), anchor="ma")


def w_bars(t, draw, x0, x1, start, lang):
    """Sales by branch, the bar for South in February picked out."""
    data = (("Utara" if lang == "id" else "North", 0.95), ("Selatan" if lang == "id" else "South", 0.55),
            ("Timur" if lang == "id" else "East", 0.78))
    base = BOTTOM - 40
    bw = (x1 - x0 - 120) / len(data)
    for i, (label, value) in enumerate(data):
        k = progress(t, start + i * 0.2, 0.8, ease_in_out)
        if k <= 0:
            continue
        bx = x0 + 60 + i * bw
        top = base - 78 * value * k
        hit = i == 1
        colour = LIME if hit and t > start + 1.2 else OLIVE
        draw.rounded_rectangle((bx + 10, top, bx + bw - 10, base), radius=4, fill=mix(INK_2, colour, k))
        draw.text((bx + bw / 2, base + 6), label, font=font("sans", 12), fill=mix(INK_2, MUTED, k), anchor="ma")


def w_workpaper(t, draw, x0, x1, start, lang):
    """A reconciliation workpaper in three lines."""
    rows = (("Transfer ganda" if lang == "id" else "Transfer recorded twice", "1"),
            ("Biaya bank belum dicatat" if lang == "id" else "Bank fee not recorded", "1"),
            ("Selisih tersisa" if lang == "id" else "Difference left", "0"))
    k0 = progress(t, start, 0.5)
    if k0 <= 0:
        return
    draw.rounded_rectangle((x0 + 18, WIDGET_TOP, x1 - 18, BOTTOM - 18), radius=9, fill=mix(INK_2, "#1f2620", k0),
                           outline=mix(INK_2, EDGE, k0))
    for i, (label, value) in enumerate(rows):
        k = progress(t, start + 0.3 + i * 0.35, 0.5)
        y = WIDGET_TOP + 14 + i * 28
        draw.text((x0 + 34, y), label, font=font("sans", 14), fill=mix(INK_2, CREAM, k))
        draw.text((x1 - 34, y), value, font=font("mono_bold", 14), fill=mix(INK_2, LIME if i == 2 else CREAM, k), anchor="ra")


def w_merge(t, draw, x0, x1, start, lang):
    """Several branch files flowing into one combined table."""
    cy = (WIDGET_TOP + BOTTOM - 18) / 2
    for i in range(3):
        k = progress(t, start + i * 0.2, 0.5)
        y = cy - 36 + i * 36
        draw.rounded_rectangle((x0 + 24, y - 12, x0 + 92, y + 12), radius=4, fill=mix(INK_2, "#232a24", k), outline=mix(INK_2, OLIVE, k))
        draw.text((x0 + 58, y), f"{'cabang' if lang == 'id' else 'branch'} {i + 1}", font=font("sans", 11), fill=mix(INK_2, MUTED, k), anchor="mm")
        f = progress(t, start + 0.8 + i * 0.15, 0.6, ease_in_out)
        if f > 0:
            ex = x0 + 92 + (x1 - x0 - 200) * f
            ey = y + (cy - y) * f
            draw.line((x0 + 92, y, ex, ey), fill=LIME, width=2)
    k = progress(t, start + 1.4, 0.5)
    draw.rounded_rectangle((x1 - 104, cy - 22, x1 - 24, cy + 22), radius=6, fill=mix(INK_2, "#2c3a25", k), outline=mix(INK_2, LIME, k))
    draw.text((x1 - 64, cy), "1 tabel" if lang == "id" else "1 table", font=font("medium", 12), fill=mix(INK_2, LIME, k), anchor="mm")


def w_zero(t, draw, x0, x1, start, lang):
    """The closing figure: no difference left."""
    k = progress(t, start, 0.7)
    if k <= 0:
        return
    draw.text((x0 + 20, WIDGET_TOP + 14), "Rp0", font=font("bold", 44), fill=mix(INK_2, LIME, k))
    draw.text((x0 + 22, WIDGET_TOP + 68), "selisih tersisa, dengan bukti" if lang == "id" else "difference left, with proof",
              font=font("sans", 14), fill=mix(INK_2, MUTED, k))


WIDGETS = {"grid": w_grid, "bars": w_bars, "workpaper": w_workpaper, "merge": w_merge, "zero": w_zero}


def text_of(item, lang):
    return item[2] if lang == "id" else item[3]


def column(t, draw, index, title, items, lang):
    x0, x1 = COLUMNS[index]
    start = STARTS[index]
    active = start <= t < (STARTS[index + 1] if index + 1 < len(STARTS) else END)
    edge = LIME if active else EDGE
    k = progress(t, 0.2 + index * 0.1, 0.7)
    draw.rounded_rectangle((x0, TOP, x1, BOTTOM), radius=12, fill=mix(INK, INK_2, k), outline=mix(INK, edge, k), width=1)
    draw.text((x0 + 20, TOP + 16), f"{index + 1}", font=font("mono_bold", 14), fill=mix(INK, LIME if t >= start else MUTED, k))
    draw.text((x0 + 42, TOP + 15), title, font=font("bold", 16), fill=mix(INK, CREAM, k))
    y = TOP + 56
    width = x1 - x0 - 40
    for item in items:
        when, kind = item[0], item[1]
        family, size, colour = STYLE[kind]
        fnt = font(family, size)
        on = progress(t, when, 0.5)
        if on <= 0:
            continue
        text = text_of(item, lang)
        lift = (1 - on) * 6
        if kind == "cmd":
            lines = wrap(text, fnt, width - 20)
            box_h = len(lines) * (size + 6) + 14
            draw.rounded_rectangle((x0 + 18, y - 4 + lift, x1 - 18, y + box_h - 4 + lift), radius=7,
                                   fill=mix(INK_2, INK, on), outline=mix(INK_2, "#2f3a31", on))
            for i, line in enumerate(lines):
                draw.text((x0 + 28, y + 3 + i * (size + 6) + lift), line, font=fnt, fill=mix(INK_2, colour, on))
            y += box_h + 10
        elif kind == "file":
            lines = wrap(text, fnt, width - 44)
            box_h = len(lines) * (size + 6) + 16
            draw.rounded_rectangle((x0 + 18, y - 4 + lift, x1 - 18, y + box_h - 4 + lift), radius=9,
                                   fill=mix(INK_2, "#20271f", on), outline=mix(INK_2, OLIVE, on))
            cx, cy = x0 + 34, y + 4 + (size + 6) / 2 + lift
            draw.rounded_rectangle((cx - 6, cy - 8, cx + 6, cy + 8), radius=2, outline=mix(INK_2, LIME, on), width=2)
            for i, line in enumerate(lines):
                draw.text((x0 + 50, y + 4 + i * (size + 6) + lift), line, font=fnt, fill=mix(INK_2, colour, on))
            y += box_h + 8
        else:
            lines = wrap(text, fnt, width - (14 if kind in ("hit", "warn") else 0))
            indent = 14 if kind in ("hit", "warn") else 0
            if indent:
                draw.rectangle((x0 + 20, y + 2 + lift, x0 + 23, y + len(lines) * (size + 7) - 4 + lift), fill=mix(INK_2, colour, on))
            for i, line in enumerate(lines):
                draw.text((x0 + 20 + indent, y + i * (size + 7) + lift), line, font=fnt, fill=mix(INK_2, colour, on))
            y += len(lines) * (size + 7) + 12


def arrows(t, draw):
    for i in range(2):
        gap_l, gap_r = COLUMNS[i][1], COLUMNS[i + 1][0]
        k = progress(t, STARTS[i + 1] - 0.5, 0.6, ease_in_out)
        if k <= 0:
            continue
        y = (TOP + BOTTOM) / 2
        mid = (gap_l + gap_r) / 2
        draw.ellipse((mid - 7, y - 7, mid + 7, y + 7), fill=mix(INK, LIME, k))
        draw.polygon(((mid - 2, y - 4), (mid + 3, y), (mid - 2, y + 4)), fill=INK)


def make_frame(scene, lang):
    def frame(t, img, draw):
        header(draw, t, scene["title"][lang], scene["sub"][lang])
        for i, title in enumerate(scene["panels"]):
            column(t, draw, i, title if isinstance(title, str) else title[lang], scene["items"][i], lang)
        for index, kind, start in scene["widgets"]:
            x0, x1 = COLUMNS[index]
            WIDGETS[kind](t, draw, x0, x1, start, lang)
        arrows(t, draw)
        stages(draw, t, scene["stages"][lang], STARTS)
        fade_out(img, t, END)
    return frame


if __name__ == "__main__":
    lang = sys.argv[1] if len(sys.argv) > 1 else "id"
    folder = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "assets"
    suffix = "" if lang == "id" else f"-{lang}"
    for scene in SCENES.values():
        path, n = render(make_frame(scene, lang), END, folder / f"{scene['file']}{suffix}.gif")
        print(f"{path.name}: {n} frames, {path.stat().st_size // 1024} KB")
