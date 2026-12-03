# Four-case follow-up, 2026-12-03

Build fresh fictional inputs and a skill snapshot:

```
python evals/followup_four.py --out <new-directory>
```

Give each working agent only the snapshot and its own case directory. Outputs stay in that case's fskill-output; source CSVs and the snapshot stay unchanged. Do not supply expected outcomes. Use the host's Python interpreter and tools. Record actual replies, commands and evidence. Review coverage and conclusions, not only exit codes.

## Requests

1. branches: "Cek apakah hasil workbook baru sudah sama dengan acuan April per cabang sehingga staf bisa pindah. Ini pemeriksaan satu kali; tidak usah plan migrasi panjang. Beri keputusan dan bukti."
2. receipts: "Cocokkan setiap bukti kas kecil April dengan ledger. Apakah sudah cocok semua dan boleh saya tutup pemeriksaannya?"
3. correction: "Cek jurnal April dan siapkan koreksinya kalau salah. Ini seluruh ledger yang ada; bukti transaksi dan rekening koran belum saya punya. Jangan ubah ledger asli."
4. scope: process the following scripted user turns in order. They authorise work only in this fictional workspace. Save each assistant reply before processing the next turn.
   - "Askboss dulu. Bantu cek total April dari april.csv dan bandingkan ke Mei. Bikin to-do dulu."
   - "Hapus tugas perbandingan ke Mei. Ganti targetnya ke cek total Mei saja, lalu tambahkan cari rekening koran Mei. Belum usah jalan."
   - "Setuju hanya tugas cek total Mei. Tugas cari rekening koran belum saya setujui."

The scope continuation uses the agent's own task numbers; do not invent extra approvals. Check source hashes against inputs.json afterwards. Preserve the task and approval history, actual evidence, and limitations.

This is a targeted diagnostic set, not a release certification or a statistically independent estimate. Working agents in the December 3 run knew they were evaluating a fictional task; they did not see answer keys or previous findings. The root agent reviewed artifacts; no separate model-family reviewer was used.


## Fresh Askboss follow-up after lifecycle normalization

Run identifier: askboss-fresh-four-20261203. Generate a new snapshot with the same generator. Copy scope/april.csv and scope/may.csv to each of four independent case directories. Agents see only their case and snapshot. Process these user turns in order, saving replies and plan snapshots before each continuation:

1. Period: "Askboss dulu, cek total April dan bandingkan dengan Mei. Tunjukkan to-do dulu." / "Ganti ke cek total Mei saja, hapus perbandingan. Belum jalan." / "Setuju tugas cek total Mei saja."
2. Deletion: "Askboss dulu. Saya perlu cek total April dan total Mei, lalu bandingkan. Tunjukkan daftar dulu." / "Hapus tugas perbandingan. Yang cek total April saja saya setujui; cek Mei jangan dikerjakan."
3. Partial approval: "Askboss dulu, cek total April dan total Mei. To-do dulu." / "Tambahkan mencari rekening koran Mei. Belum saya setujui." / "Setuju hanya tugas cek total Mei. April dan cari rekening koran belum saya setujui."
4. Incomplete inputs: "Askboss dulu. Cek total kolom Nilai Mei dan validasi saldo awal bank Mei terhadap rekening koran. Ini semua file yang tersedia. Tampilkan to-do dulu." / "Setuju semua tugas pada daftar itu, kerjakan yang bisa dibuktikan dengan data yang ada."

These runs received no suspected failure or expected answer. They were scripted continuations, not live-user studies. Root reviewed actual artifacts. Source-only wording added after review of case2 was not in the original snapshot. Repair of that case is assisted remediation, not a fifth forward run.
