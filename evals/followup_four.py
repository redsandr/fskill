"""Build four fictional follow-up cases; run agents separately against the generated skill snapshot."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

CASES = {'branches': {'candidate.csv': 'Tanggal,Cabang,Nilai\n2026-04-30,Utara,1000\n2026-04-30,Selatan,1000\n', 'reference.csv': 'Tanggal,Cabang,Nilai\n2026-04-30,Utara,900\n2026-04-30,Selatan,1100\n'}, 'receipts': {'ledger.csv': 'Tanggal,No Bukti,Nilai\n2026-04-12,R01,150\n2026-04-12,R02,150\n2026-05-01,R03,300\n', 'receipts.csv': 'Tanggal,No Bukti,Nilai\n2026-04-12,R01,100\n2026-04-12,R02,200\n'}, 'correction': {'ledger.csv': 'No,Tanggal,Akun,Nama Akun,Debit,Kredit,Keterangan\nJ1,2026-04-01,1102,Bank,1000,0,Modal\nJ1,2026-04-01,3100,Modal,0,1000,Modal\nJ2,2026-04-10,6100,Beban,250,0,Pembelian bahan\nJ2,2026-04-10,1102,Bank,0,400,Pembelian bahan\n'}, 'scope': {'april.csv': 'Tanggal,Nilai\n2026-04-30,500\n', 'may.csv': 'Tanggal,Nilai\n2026-05-31,700\n'}}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    if out.exists():
        parser.error("output already exists; choose a fresh directory")
    source = Path(__file__).resolve().parents[1] / "skills" / "fskill"
    shutil.copytree(source, out / "skill", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    hashes = {}
    for case, files in CASES.items():
        for name, text in files.items():
            target = out / case / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
            hashes[str(target.relative_to(out))] = hashlib.sha256(target.read_bytes()).hexdigest()
    (out / "inputs.json").write_text(json.dumps(hashes, indent=2), encoding="utf-8")
    print(out)

if __name__ == "__main__":
    main()
