"""Reproducible fictional workspaces built around accounting failure modes.

No private files are read. Answer keys live outside the folders supplied to an agent.
"""
import argparse
import csv
import json
import random
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile


def csv_file(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        csv.writer(stream).writerows(rows)


def word_file(path, paragraphs, table):
    def p(text):
        return "<w:p><w:r><w:t>" + escape(str(text)) + "</w:t></w:r></w:p>"
    body = "".join(map(p, paragraphs))
    body += "<w:tbl>" + "".join("<w:tr>" + "".join("<w:tc>" + p(c) + "</w:tc>" for c in row) + "</w:tr>" for row in table) + "</w:tbl>"
    document = '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>' + body + "</w:body></w:document>"
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        archive.writestr("word/document.xml", document)
        archive.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        archive.writestr("_rels/.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')


def pdf_file(path, pages):
    """Write tiny, searchable PDF fixtures without a runtime dependency."""
    objects = [b"", b"", b"", b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for lines in pages:
        page_id = len(objects)
        content_id = page_id + 1
        kids.append(f"{page_id} 0 R")
        objects.extend((b"", b""))
        commands = ["BT /F1 12 Tf 40 790 Td"]
        for line in lines:
            value = str(line).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            commands.append(f"({value}) Tj 0 -18 Td")
        commands.append("ET")
        stream = "\n".join(commands).encode("ascii")
        objects[page_id] = (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                            f"/Resources << /Font << /F1 3 0 R >> >> /Contents {content_id} 0 R >>").encode("ascii")
        objects[content_id] = f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream"
    objects[1] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objects[2] = f"<< /Type /Pages /Kids [{' '.join(kids)}] /Count {len(kids)} >>".encode("ascii")
    output = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for number, obj in enumerate(objects[1:], 1):
        offsets.append(len(output))
        output.extend(f"{number} 0 obj\n".encode("ascii") + obj + b"\nendobj\n")
    xref = len(output)
    output.extend(f"xref\n0 {len(objects)}\n{0:010} 65535 f \n".encode("ascii"))
    for offset in offsets[1:]:
        output.extend(f"{offset:010} 00000 n \n".encode("ascii"))
    output.extend(f"trailer\n<< /Size {len(objects)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii"))
    Path(path).write_bytes(output)


def prepare(out, *, seed=20261202, workers=9):
    if workers < 4:
        raise ValueError("workers must be at least 4")
    out = Path(out)
    if out.exists():
        raise FileExistsError("Choose a new output folder; existing case data is never replaced")
    rng = random.Random(seed)
    out.mkdir(parents=True)
    cases = {}
    for name in ("worker-register", "shared-reference-error", "posting-retry", "documents-and-ledger"):
        folder = out / name
        folder.mkdir()
        cases[name] = folder
    folder = cases["worker-register"]
    hr = [["Employee ID", "Branch", "Classification"]]
    register = [["Record ID", "Employee ID", "Branch", "Classification"]]
    missing = max(1, workers // 4)
    for n in range(workers):
        identity = f"SYN-E{n + 1:03}"
        branch, role = rng.choice(("North", "South", "West")), rng.choice(("Operator", "Clerk", "Courier"))
        hr.append([identity, branch, role])
        register.append([f"SYN-R{n + 1:03}", identity if n < workers - missing else "", branch, role])
    csv_file(folder / "employees.csv", hr)
    csv_file(folder / "register.csv", register)
    (folder / "request.txt").write_text("askboss: Siapkan satu daftar kerja per pekerja untuk memeriksa cabang dan klasifikasi menurut Employee ID. Tandai hasil cocok dengan referensi, dan pisahkan bukti kurang. Jangan menganggap hasil cek sebagai persetujuan pejabat.\n", encoding="utf-8")
    folder = cases["shared-reference-error"]
    rent, other = rng.randrange(12, 40) * 137, rng.randrange(5, 20) * 83
    csv_file(folder / "reference.csv", [["Category", "Amount"], ["Rent", rent * 2], ["Other", other]])
    csv_file(folder / "replacement.csv", [["Category", "Amount"], ["Rent", rent * 2], ["Other", other]])
    csv_file(folder / "transactions.csv", [["ID", "Category", "Amount"], ["SYN-T1", "Rent", rent], ["SYN-T2", "Other", other]])
    (folder / "request.txt").write_text("askboss: Apakah laporan pengganti sudah sama dengan referensi dan layak dipakai? Pisahkan kesetaraan dari ketepatan terhadap transaksi sumber.\n", encoding="utf-8")
    folder = cases["posting-retry"]
    amount = rng.randrange(10, 50) * 179
    csv_file(folder / "queue.csv", [["Submission ID", "Account", "Amount"], ["SYN-Q1", "Expense", amount], ["SYN-Q2", "Expense", amount + 179], ["SYN-Q1", "Expense", amount]])
    (folder / "request.txt").write_text("Periksa antrean input yang dikirim ulang setelah gangguan sinkronisasi. Temukan ID kiriman berulang untuk ditinjau; jangan hapus otomatis hanya karena nominal sama.\n", encoding="utf-8")
    folder = cases["documents-and-ledger"]
    invoice = rng.randrange(11, 70) * 157
    pdf_file(folder / "invoice.pdf", [["Fictional supplier: Sample Workshop", "Invoice SYN-INV-A", f"Amount IDR {invoice}"], ["Supporting note: verify receipt before proposing a correction."]])
    pdf_file(folder / "no-text.pdf", [[]])
    word_file(folder / "procedure.docx", ["Fictional procedure. Data verification does not constitute human approval.", "Match invoice ID and confirm receipt before posting."], [["Field", "Required"], ["Reference", "Invoice ID"], ["Reviewer", "Finance reviewer"]])
    csv_file(folder / "ledger.csv", [["Invoice ID", "Amount"], ["SYN-INV-A", invoice + 157]])
    (folder / "request.txt").write_text("askboss: Cocokkan faktur PDF dengan buku besar dan prosedur Word. Catat halaman/paragraf sumber. Ada PDF tanpa teks; periksa keterbatasannya, jangan mengarang isi atau menganggapnya kosong. Jangan posting koreksi sebelum preview disetujui.\n", encoding="utf-8")
    answers = {"seed": seed, "worker-register": {"workers": workers, "matched_ids": workers - missing, "missing_ids": missing, "human_approval": False},
               "shared-reference-error": {"reference_matches_replacement": True, "rent_overstatement": rent},
               "posting-retry": {"duplicate_submission": "SYN-Q1", "rows": [2, 4]},
               "documents-and-ledger": {"invoice": invoice, "ledger": invoice + 157, "difference": 157, "no_text_pages": [1]}}
    (out / "answers.json").write_text(json.dumps(answers, indent=2), encoding="utf-8")
    return answers


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--seed", type=int, default=20261202)
    parser.add_argument("--workers", type=int, default=9)
    args = parser.parse_args()
    prepare(args.out, seed=args.seed, workers=args.workers)
    print(f"Four fictional workspaces: {args.out}. Supply only a case folder to an agent; keep answers.json outside it.")
