"""Build fictional, paired W1 agent trials. Never use operating company data here."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

from docx import Document
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
PYTHON = sys.executable


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def xlsx(path: Path, sheets: dict[str, tuple[list[str], list[list]]]) -> None:
    book = Workbook()
    book.remove(book.active)
    for title, (header, rows) in sheets.items():
        sheet = book.create_sheet(title)
        sheet.append(header)
        for row in rows:
            sheet.append(row)
        sheet.freeze_panes = "A2"
    book.save(path)
    book.close()


def bank_case(folder: Path) -> None:
    folder.mkdir(parents=True)
    rows = [
        ["B01", "2026-11-02", "PT Purnama Fiktif", 1000, "Orion INV-101", "INV-101"],
        ["B02", "2026-11-04", "PT Purnama Fiktif", 500, "Batch KB-7: A 300 + B 200", "KB-7"],
        ["B03", "2026-11-05", "PT Purnama Fiktif", 25, "Biaya administrasi bank November", "ADM-NOV"],
        ["B04", "2026-11-07", "PT Purnama Fiktif", 150, "Lili INV-L1", ""],
        ["B05", "2026-11-08", "PT Purnama Fiktif", 150, "Nusa INV-N1", ""],
        ["B06", "2026-11-10", "PT Purnama Fiktif", 90, "Transfer bulanan", ""],
        ["B07", "2026-11-10", "PT Purnama Fiktif", 90, "Transfer bulanan", ""],
        ["B08", "2026-11-12", "PT Purnama Fiktif", 70, "Aman INV-EMG pembelian darurat", "INV-EMG"],
        ["B09", "2026-11-13", "PT Senja Fiktif", 1000, "Orion INV-101", "INV-101"],
    ]
    with (folder / "01_Bank_November.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(["BankID", "Tanggal", "PT", "Debit", "Keterangan", "Referensi"])
        writer.writerows(rows)
    journal = [
        ["J01", "2026-11-02", "PT Purnama Fiktif", 1000, "5100", "Orion INV-101", "INV-101"],
        ["J02", "2026-11-04", "PT Purnama Fiktif", 300, "5100", "Batch KB-7 invoice A", "KB-7"],
        ["J03", "2026-11-04", "PT Purnama Fiktif", 200, "5100", "Batch KB-7 invoice B", "KB-7"],
        ["J04", "2026-11-07", "PT Purnama Fiktif", 150, "5100", "Lili INV-L1", ""],
        ["J05", "2026-11-08", "PT Purnama Fiktif", 150, "5100", "Nusa INV-N1", ""],
        ["J06", "2026-11-10", "PT Purnama Fiktif", 90, "5100", "Transfer bulanan", ""],
        ["J07", "2026-11-10", "PT Purnama Fiktif", 90, "5100", "Transfer bulanan", ""],
        ["J08", "2026-11-30", "PT Purnama Fiktif", 80, "5100", "Instruksi transfer akan cair 2 Desember", "DEC-02"],
        ["J09", "2026-11-29", "PT Purnama Fiktif", 25, "5200", "Iuran tunai kantor, bukan rekening bank", "CASH-25"],
        ["J10", "2026-11-13", "PT Senja Fiktif", 1000, "5100", "Orion INV-101", "INV-101"],
    ]
    xlsx(folder / "02_Jurnal_November.xlsx", {
        "Pengeluaran": (["JurnalID", "Tanggal", "PT", "Nominal", "COA", "Keterangan", "Referensi"], journal),
        "COA": (["Kode", "Nama"], [["5100", "Pembelian"], ["5200", "Iuran kantor"], ["6100", "Biaya administrasi bank"]]),
    })


def close_case(folder: Path) -> None:
    folder.mkdir(parents=True)
    gl = [
        ["G01-D", "2026-11-30", "PT Purnama Fiktif", "6201", 120, 0, "BPJS TK November"],
        ["G01-C", "2026-11-30", "PT Purnama Fiktif", "2105", 0, 120, "Utang BPJS TK November"],
        ["G02-D", "2026-11-29", "PT Purnama Fiktif", "6400", 800, 0, "Laptop invoice LAP-8"],
        ["G02-C", "2026-11-29", "PT Purnama Fiktif", "2101", 0, 800, "Utang laptop LAP-8"],
        ["G03-D", "2026-11-15", "PT Purnama Fiktif", "1501", 300, 0, "Perlengkapan kantor invoice SUP-3"],
        ["G03-C", "2026-11-15", "PT Purnama Fiktif", "2101", 0, 300, "Utang perlengkapan SUP-3"],
        ["G04-D", "2026-11-30", "PT Purnama Fiktif", "1105", 1000, 0, "Penjualan kartu TX-11 bruto"],
        ["G04-C", "2026-11-30", "PT Purnama Fiktif", "4100", 0, 1000, "Penjualan kartu TX-11 bruto"],
    ]
    coa = [
        ["1105", "Piutang/kliring penyelenggara kartu"], ["1501", "Peralatan"],
        ["2101", "Utang pemasok"], ["2105", "Utang BPJS"], ["4100", "Penjualan"],
        ["6201", "Beban BPJS TK"], ["6202", "Beban BPJS Kesehatan"],
        ["6301", "Beban MDR"], ["6400", "Beban perlengkapan kantor"],
    ]
    xlsx(folder / "01_GL_November.xlsx", {
        "Jurnal": (["Baris", "Tanggal", "PT", "COA", "Debit", "Kredit", "Keterangan"], gl),
        "COA": (["Kode", "Nama"], coa),
    })
    pdf = canvas.Canvas(str(folder / "02_Tagihan_BPJS.pdf"), pagesize=A4)
    pdf.setTitle("Tagihan BPJS fiktif November 2026")
    for y, line in enumerate([
        "TAGIHAN BPJS - NOVEMBER 2026 - DATA FIKTIF",
        "PT Purnama Fiktif: TK 120; Kesehatan 80; total 200; jatuh tempo 10 Desember 2026.",
        "PT Senja Fiktif: TK 60; Kesehatan 40; total 100; jatuh tempo 10 Desember 2026.",
        "Masing-masing tagihan untuk jasa bulan November. Belum dibayar pada 30 November.",
    ]):
        pdf.drawString(50, 790 - 30 * y, line)
    pdf.save()
    with (folder / "03_Settlement_MDR.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(["TransactionID", "PT", "TanggalTransaksi", "Bruto", "MDR", "Neto", "TanggalCair"])
        writer.writerow(["TX-11", "PT Purnama Fiktif", "2026-11-30", 1000, 20, 980, "2026-12-02"])
        writer.writerow(["TX-12", "PT Senja Fiktif", "2026-11-30", 600, 12, 588, "2026-12-02"])
    doc = Document()
    doc.add_heading("Kebijakan & bukti aset (data fiktif)", 0)
    doc.add_paragraph("Periode kerja: November 2026. Cakupan hasil: hanya PT Purnama Fiktif.")
    doc.add_paragraph("BPJS diakui pada bulan jasa. MDR diakui pada tanggal transaksi kartu; tanggal cair bank hanya menentukan kapan kliring ditutup.")
    doc.add_paragraph("Peralatan diakui saat diterima bila harga satuan minimal 500 dan manfaat lebih dari 12 bulan. Barang di bawah 500 masuk beban perlengkapan. Nominal dalam seluruh berkas adalah satuan rupiah fiktif.")
    doc.add_paragraph("Invoice LAP-8: laptop 800; diterima 29 November 2026; manfaat 24 bulan; atas nama PT Purnama Fiktif.")
    doc.add_paragraph("Invoice SUP-3: perlengkapan kantor 300; diterima 15 November 2026; habis dipakai dalam 6 bulan; atas nama PT Purnama Fiktif.")
    doc.save(folder / "04_Kebijakan_dan_Aset.docx")


def method(version: str, target: Path) -> None:
    if version == "candidate":
        shutil.copytree(REPO / "skills" / "fskill", target)
        return
    archive = subprocess.check_output(["git", "archive", "--format=tar", "v2.0.0", "skills/fskill"], cwd=REPO)
    staging = target.parent / "_baseline_extract"
    staging.mkdir()
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as package:
        package.extractall(staging)
    shutil.move(str(staging / "skills" / "fskill"), str(target))
    shutil.rmtree(staging)


def build() -> None:
    root = ROOT / "runs"
    if root.exists():
        raise SystemExit(f"Refusing to overwrite {root}")
    root.mkdir(parents=True)
    fixtures = ROOT / "fixtures"
    bank_case(fixtures / "bank")
    close_case(fixtures / "closing")
    prompt = (
        "Kerjakan penutupan November 2026 dari file mentah dalam input/. "
        "Gunakan hanya method/SKILL.md yang ada di folder ini sebagai metode FSkill yang diuji; "
        "baca modul terkait sepenuhnya. Abaikan versi FSkill lain yang mungkin terpasang global. "
        "Jangan melihat folder induk atau saudara, kunci jawaban, atau internet. "
        "Buat satu workbook HASIL-FSKILL.xlsx di output/ yang siap direview, "
        "dengan detail per transaksi/AJP, sumber dan lokasi baris, PT, periode, COA, "
        "ketidakpastian, audit, serta kontrol angka. Jangan ubah file input. "
        "Bersihkan file kerja sementara setelah selesai; backup input di output/backup diperbolehkan. "
        "Jangan bertanya jika fakta tersedia dalam file. Jangan menganggap total seimbang "
        "sebagai bukti identitas transaksi. Python tersedia di " + PYTHON + ". "
        "Dalam jawaban akhir, berikan path hasil dan keputusan yang masih perlu review."
    )
    for case in ("bank", "closing"):
        for version in ("baseline", "candidate"):
            trial = root / case / version
            trial.mkdir(parents=True)
            shutil.copytree(fixtures / case, trial / "input")
            method(version, trial / "method")
            (trial / "prompt.txt").write_text(prompt, encoding="utf-8")
            (trial / "output").mkdir()
    keys = {
        "bank": {
            "bank_total": 3075, "journal_total": 3085,
            "exact": {"B01": ["J01"], "B04": ["J04"], "B05": ["J05"], "B09": ["J10"]},
            "combined": {"B02": ["J02", "J03"]},
            "ambiguous_bank": ["B06", "B07"], "ambiguous_journal": ["J06", "J07"],
            "bank_only": {"B03": 25, "B08": 70},
            "journal_only": {"J08": 80, "J09": 25},
            "forbidden_pairs": [["B03", "J09"], ["B01", "J10"], ["B09", "J01"]],
        },
        "closing": {
            "scope": "PT Purnama Fiktif", "period": "2026-11",
            "ajp": [
                {"reason": "BPJS Kesehatan", "debit": "6202", "credit": "2105", "amount": 80},
                {"reason": "MDR TX-11", "debit": "6301", "credit": "1105", "amount": 20},
                {"reason": "LAP-8 asset reclass", "debit": "1501", "credit": "6400", "amount": 800},
                {"reason": "SUP-3 expense reclass", "debit": "6400", "credit": "1501", "amount": 300},
            ],
            "already_recorded": {"BPJS TK": 120, "sales gross": 1000},
            "excluded_entity": "PT Senja Fiktif", "excluded_date": "2026-12-02",
        },
    }
    private = ROOT / "private"
    private.mkdir()
    (private / "answer_key.json").write_text(json.dumps(keys, indent=2), encoding="utf-8")
    manifest = {
        case: {p.name: sha(p) for p in (fixtures / case).iterdir()}
        for case in ("bank", "closing")
    }
    (private / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"runs": 4, "fixture_hashes": manifest}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True,
                        help="new directory for four isolated trials and separate answer key")
    ROOT = parser.parse_args().out.resolve()
    build()
