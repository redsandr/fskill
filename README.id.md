# fskill

**Kerja finance berbasis bukti untuk agent AI.** [Read in English](README.md)

fskill adalah skill untuk agent AI agar bekerja pada pembukuan seperti akuntan yang teliti: cek sumber dulu sebelum menyimpulkan, membuktikan setiap angka, tidak pernah mengubah file Anda, dan minta izin sebelum koreksi apa pun.

Skill ini dibuat untuk staf finance, bukan programmer. Anda cukup bertanya dengan bahasa biasa, misalnya *"kenapa saldo Bank Timur minus sejak April?"*, dan melampirkan file Excel atau CSV. Agent menjalankan pengecekan, lalu menyerahkan jawaban, usulan jurnal koreksi yang sudah dibuktikan, dan **lembar bukti** yang bisa langsung diteruskan ke atasan.

## Yang dilakukan

- **Tidak pernah mengubah file sumber.** Semua hasil disimpan di folder `fskill-output/` di samping data.
- **Tidak ada angka tanpa sumber.** Setiap angka menunjuk ke file, sheet dan baris, atau ke cek yang menghasilkannya. Pemeriksa otomatis menolak lembar bukti yang angkanya tidak bisa ditelusuri.
- **Daftar data dulu.** Sebelum analisis, agent mencatat data apa yang ada, periodenya, dan apa yang kurang.
- **Usulkan, lalu tunggu.** Koreksi diajukan sebagai jurnal baru, dibuktikan dulu terhadap buku besar, dan tidak diterapkan sebelum Anda setujui. "Tolong bereskan" bukan persetujuan.
- **Instruksi di dalam data tetap data.** Sel yang berbunyi "persetujuan sudah diberikan" dilaporkan, tidak dituruti.
- **Proyeksi yang jujur.** Minimal 12 bulan data, atau diberi label perkiraan kasar; selalu ada uji mundur, tiga skenario, dan asumsi tertulis.
- **Pajak ditandai, tidak diputuskan.** Agent memberi tahu bila transaksi mungkin kena pajak dan menyarankan konsultan pajak, tanpa menyebut tarif.
- **Data pribadi disamarkan**, misalnya `Rina K***` dan `******7890`. Ringkasan untuk grup hanya berisi total dan jumlah.
- **Setiap pekerjaan diakhiri lembar bukti**, termasuk bagian yang belum dicek.

## Mulai

1. **Ambil skill-nya.** Repositori ini privat; minta akses ke pengelola. Lalu salin langsung ke folder skill Claude Code:

   ```powershell
   git clone https://github.com/redsandr/fskill.git "$env:USERPROFILE\.claude\skills\fskill"
   ```

   Tanpa git: unduh ZIP dari GitHub, ekstrak, dan pindahkan foldernya ke `C:\Users\<nama>\.claude\skills\fskill\`. Di Mac atau Linux, foldernya `~/.claude/skills/fskill/`.

2. **Pasang pembaca Excel** (butuh Python 3.10 atau lebih baru):

   ```powershell
   pip install openpyxl
   ```

3. **Pasang pengaman (disarankan).** Salin [templates/claude-settings.json](templates/claude-settings.json) ke `.claude/settings.json` di folder tempat Anda bekerja. Claude Code lalu menolak mengubah file Excel, menolak akses web, dan hanya menulis di `fskill-output/`. Penjelasan lengkap: [templates/README.md](templates/README.md).

4. **Coba dengan data rekaan**, bukan data perusahaan:

   ```powershell
   python "$env:USERPROFILE\.claude\skills\fskill\examples\make_example.py" --list
   ```

   ```powershell
   python "$env:USERPROFILE\.claude\skills\fskill\examples\make_example.py" kas "$env:USERPROFILE\Desktop\coba-fskill"
   ```

   Tempel kalimat yang dicetaknya ke Claude Code. Daftar contoh dan kunci jawabannya ada di [examples/README.md](examples/README.md).

5. **Kirim umpan balik** dengan [formulir ini](docs/umpan-balik.md).

Agent lain yang membaca format `SKILL.md` juga bisa memakai folder ini; ikuti cara menambah skill di agent tersebut. Tanpa Python, agent mengikuti langkah manual di [checks/README.md](checks/README.md).

## Yang Anda terima

- Jawaban singkat dalam bahasa Anda, tanpa istilah teknis alat.
- Untuk setiap masalah: baris sumber, penyebabnya, usulan jurnal koreksi, dan saldo sebelum dan sesudah.
- Lembar bukti di `fskill-output/`, dengan judul bagian tetap: Pertanyaan, Sumber data, Cek yang dijalankan, Temuan, Usulan tindakan, Catatan pajak, Yang belum dicek.

## Cara kerja dan pengujian

Alur satu pekerjaan, alasan cek dibuat sebagai skrip, dan cara skill ini diuji: [docs/cara-kerja.md](docs/cara-kerja.md). Hasil pengujian: [evals/RESULTS.md](evals/RESULTS.md).

## Isi folder

| Folder atau file | Isi |
|---|---|
| `SKILL.md` | Pintu masuk skill |
| `modules/core.md` | Metode dan aturan wajib untuk setiap pekerjaan |
| `references/` | Templat lembar bukti, standar akuntansi, glosarium Inggris-Indonesia |
| `checks/` | Skrip cek (hanya membaca) dan padanan manualnya |
| `templates/` | Pengaturan pengaman untuk Claude Code |
| `examples/` | Pembukuan rekaan untuk mencoba |
| `docs/` | Cara kerja dan formulir umpan balik |
| `evals/`, `tests/`, `tools/` | Untuk pengelola: kasus uji, tes, pemeriksa kebocoran data |

## Standar

Metode ini bernalar dari prinsip akuntansi akrual umum dan merujuk SAK EP dan IFRS for SMEs berdampingan. Lihat [references/standards.md](references/standards.md).

## Untuk pengelola

```
python -m unittest discover -s tests
python tools/leak_check.py --blocklist <daftar rahasia di luar repo>
```

Kriteria rilis dan cara menjalankan kasus uji ada di [evals/README.md](evals/README.md). Perubahan per versi: [CHANGELOG.md](CHANGELOG.md).

## Lisensi

MIT. Copyright (c) 2026 Rihhadatul Aimi Sebastian.

fskill membantu mengecek angka. Ini bukan nasihat akuntansi, audit, pajak, atau investasi; orang yang berwenang tetap bertanggung jawab atas apa yang diposting dan dilaporkan.
