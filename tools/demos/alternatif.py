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
        "sub": {"id": "Claude for Excel menjelaskan workbook yang terbuka. fskill menelusuri angkanya ke file lain.",
                "en": "Claude for Excel explains the open workbook. fskill traces its figures to the other files."},
        "panels": ("Claude for Excel", "fskill", {"id": "Yang tim simpan", "en": "What the team keeps"}),
        "items": (
            ((0.8, "q", "Kenapa total Selatan Februari turun?", "Why did South's February total drop?"),
             (2.0, "a", "Rekap!C5 menjumlah kolom penjualan di sheet Harian.", "Recap!C5 sums the sales column on the Daily sheet."),
             (2.9, "hit", "Rekap!C5  Rp127.043.500", "Recap!C5  Rp127,043,500"),
             (3.7, "a", "Rumusnya utuh. Masukannya yang berkurang.", "The formula is intact. Its inputs are lower."),
             (4.6, "warn", "Perlu dicocokkan dengan workbook lama.", "Needs matching against the old workbook.")),
            ((5.8, "cmd", "fskill tie lama.xlsx baru.xlsx", "fskill tie old.xlsx new.xlsx"),
             (6.7, "a", "5 total cocok, 1 selisih Rp4.330.500", "5 totals match, 1 differs by Rp4,330,500"),
             (7.6, "cmd", "fskill find 4330500", "fskill find 4330500"),
             (8.5, "hit", "Harian baris 90: penjualan 14 Feb belum masuk rekap", "Daily row 90: the 14 Feb sale is missing from the recap"),
             (9.5, "cmd", "fskill preview", "fskill preview"),
             (10.3, "a", "Pratinjau: 6 cocok, 0 selisih", "Preview: 6 match, 0 differences")),
            ((11.4, "file", "bukti.md · baris, cek, temuan", "evidence.md · rows, checks, findings"),
             (12.0, "file", "rekap-baru.preview.xlsx", "new-recap.preview.xlsx"),
             (12.6, "file", "kode persetujuan untuk operator", "approval code for the operator"),
             (13.6, "a", "Model tetap dikerjakan di Excel dengan Claude, di atas angka yang sudah tertelusur.",
              "The model stays in Excel with Claude, built on figures that are now traced.")),
        ),
        "stages": {"id": ("Jelaskan di workbook", "Telusuri lintas file", "Simpan buktinya"),
                   "en": ("Explain in the workbook", "Trace across files", "Keep the proof")},
    },
    "copilot": {
        "file": "demo-alt-copilot",
        "widgets": ((0, "bars", 2.2), (2, "zero", 14.4)),
        "title": {"id": "Copilot in Excel + fskill", "en": "Copilot in Excel + fskill"},
        "sub": {"id": "Copilot membangun ringkasan dengan fitur Excel. fskill memeriksa angkanya sebelum dikirim.",
                "en": "Copilot builds the summary with Excel's own features. fskill checks its figures before it goes out."},
        "panels": ("Copilot in Excel", "fskill", {"id": "Yang tim simpan", "en": "What the team keeps"}),
        "items": (
            ((0.8, "q", "Buat PivotTable penjualan per cabang, Jan sampai Mar.", "Build a PivotTable of sales by branch, Jan to Mar."),
             (2.1, "a", "PivotTable dan grafik dibuat di sheet baru.", "A PivotTable and a chart are added on a new sheet."),
             (3.0, "hit", "Selatan · Feb  Rp127.043.500", "South · Feb  Rp127,043,500"),
             (4.2, "warn", "Sebelum dikirim ke atasan: dari baris mana angka ini?", "Before it goes to the manager: which rows is this from?")),
            ((5.8, "cmd", "fskill tie pivot.xlsx Harian.xlsx", "fskill tie pivot.xlsx daily.xlsx"),
             (6.7, "a", "Utara dan Timur cocok. Selatan Feb selisih Rp4.330.500.", "North and East match. South Feb differs by Rp4,330,500."),
             (7.6, "cmd", "fskill find 4330500", "fskill find 4330500"),
             (8.5, "hit", "Harian baris 90 berada di luar rentang data pivot", "Daily row 90 sits outside the pivot's data range"),
             (9.5, "cmd", "fskill evidence --check", "fskill evidence --check"),
             (10.3, "a", "Lembar bukti lulus cek.", "The evidence sheet passes its check.")),
            ((11.4, "file", "bukti.md · sumber tiap angka", "evidence.md · the source of each figure"),
             (12.0, "file", "rentang pivot diperbaiki di Copilot", "pivot range fixed with Copilot"),
             (12.6, "file", "fskill tie ulang: 0 selisih", "fskill tie again: 0 differences"),
             (13.6, "a", "Grafik yang dikirim kini punya jejak ke baris sumbernya.",
              "The chart that goes out now has a trail to its source rows.")),
        ),
        "stages": {"id": ("Bangun ringkasan", "Periksa angkanya", "Kirim dengan bukti"),
                   "en": ("Build the summary", "Check the figures", "Send it with proof")},
    },
    "finance-plugin": {
        "file": "demo-alt-finance-plugin",
        "widgets": ((1, "workpaper", 7.0), (2, "zero", 14.4)),
        "title": {"id": "fskill + Finance & Accounting plugin", "en": "fskill + Finance & Accounting plugin"},
        "sub": {"id": "fskill menemukan dan membuktikan selisihnya. Plugin menyusun kertas kerja untuk direview.",
                "en": "fskill finds and proves the difference. The plugin prepares the workpapers for review."},
        "panels": ("fskill", "Finance & Accounting plugin", {"id": "Yang tim simpan", "en": "What the team keeps"}),
        "items": (
            ((0.8, "q", "Saldo bank November beda dengan buku besar.", "November's bank balance differs from the ledger."),
             (1.8, "cmd", "fskill tie rekening.csv buku-besar.xlsx", "fskill tie statement.csv ledger.xlsx"),
             (2.7, "hit", "JU-1188 dan JU-1191: transfer 28 Nov tercatat 2x", "JU-1188 and JU-1191: the 28 Nov transfer is booked twice"),
             (3.6, "hit", "Biaya admin 30 Nov Rp15.000 belum dijurnal", "The 30 Nov bank fee of Rp15,000 is not booked"),
             (4.5, "a", "Lembar bukti: file, cek, temuan.", "Evidence sheet: files, checks, findings.")),
            ((5.8, "q", "/reconciliation November", "/reconciliation November"),
             (6.8, "a", "Kertas kerja rekonsiliasi bank ke buku besar.", "A bank-to-ledger reconciliation workpaper."),
             (7.8, "q", "/journal-entry", "/journal-entry"),
             (8.8, "a", "Jurnal balik JU-1191 dan biaya admin, dengan detail pendukung.", "Journals to reverse JU-1191 and book the fee, with support."),
             (9.9, "warn", "Ditinjau profesional sebelum diposting.", "Reviewed by a professional before posting.")),
            ((11.4, "file", "kertas kerja + bukti fskill", "workpaper + fskill evidence"),
             (12.0, "file", "jurnal diuji: fskill simulate", "journals tested: fskill simulate"),
             (12.6, "file", "operator menerapkan pratinjau", "the operator applies the preview"),
             (13.6, "a", "Plugin menyusun berkas close. fskill menjaga setiap angka tertelusur dan koreksi teruji.",
              "The plugin prepares the close files. fskill keeps every figure traced and every correction tested.")),
        ),
        "stages": {"id": ("Buktikan selisih", "Susun kertas kerja", "Review dan terapkan"),
                   "en": ("Prove the difference", "Prepare workpapers", "Review and apply")},
    },
    "power-query": {
        "file": "demo-alt-power-query",
        "widgets": ((0, "merge", 2.2), (2, "zero", 14.4)),
        "title": {"id": "Power Query + fskill", "en": "Power Query + fskill"},
        "sub": {"id": "Power Query merapikan ekspor rutin. fskill menelusuri selisihnya sampai ke file asli.",
                "en": "Power Query tidies the recurring exports. fskill traces each difference back to the original file."},
        "panels": ("Power Query", "fskill", {"id": "Yang tim simpan", "en": "What the team keeps"}),
        "items": (
            ((0.8, "q", "Gabungkan bukti kas kecil April dari tiap cabang.", "Combine April's petty cash logs from each branch."),
             (2.0, "a", "Langkah: gabung, ubah tipe, rapikan kolom.", "Steps: combine, change types, tidy columns."),
             (3.0, "hit", "Nama file dan nomor baris asli ikut jadi kolom.", "Source file and original row kept as columns."),
             (4.1, "a", "Kueri bisa di-refresh bulan depan.", "The query refreshes next month.")),
            ((5.8, "cmd", "fskill tie kas-gabungan.csv buku-besar.xlsx", "fskill tie cash-combined.csv ledger.xlsx"),
             (6.7, "a", "1 bukti kas tanpa entri buku besar, Rp250.000", "1 receipt with no ledger entry, Rp250,000"),
             (7.6, "cmd", "fskill find KK-017", "fskill find KK-017"),
             (8.5, "hit", "KK-017 \"Beli galon dan gas\", 2 Apr, baris 18 file asli", "KK-017 \"water jugs and gas\", 2 Apr, row 18 of the original"),
             (9.5, "cmd", "fskill simulate", "fskill simulate"),
             (10.3, "a", "Jurnal 250.000 diuji, buku tetap seimbang.", "The 250,000 journal is tested; the books still balance.")),
            ((11.4, "file", "bukti.md menunjuk file asli", "evidence.md points at the original file"),
             (12.0, "file", "pratinjau jurnal + kode", "journal preview + code"),
             (12.6, "file", "kueri yang sama untuk Mei", "the same query for May"),
             (13.6, "a", "Bulan depan: refresh kueri, jalankan cek yang sama.",
              "Next month: refresh the query, run the same checks.")),
        ),
        "stages": {"id": ("Rapikan ekspor", "Telusuri selisih", "Ulangi tiap bulan"),
                   "en": ("Tidy the exports", "Trace the difference", "Repeat every month")},
    },
}

STYLE = {"q": ("sans", 15, CREAM), "a": ("sans", 15, "#c7cdc2"), "hit": ("medium", 15, LIME),
         "warn": ("medium", 15, TERRA), "cmd": ("mono", 14, CREAM), "file": ("medium", 14, CREAM)}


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
    rows = (("Transfer ganda · JU-1191" if lang == "id" else "Double transfer · JU-1191", "1"),
            ("Biaya admin belum dijurnal" if lang == "id" else "Bank fee not booked", "1"),
            ("Selisih tak terjelaskan" if lang == "id" else "Unexplained difference", "0"))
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
            lines = wrap("$ " + text, fnt, width - 20)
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
