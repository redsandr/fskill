# fskill

**Kerja finance berbasis bukti untuk agent AI.** [Read in English](README.md)

fskill adalah skill untuk agent AI agar bekerja pada pembukuan seperti akuntan yang teliti: cek sumber dulu sebelum menyimpulkan, membuktikan setiap angka, tidak pernah mengubah file kamu, dan minta izin sebelum koreksi apa pun.

Skill ini dibuat untuk staf finance, bukan programmer. Kamu cukup bertanya dengan bahasa biasa. Agent menjalankan pengecekan, lalu menyerahkan lembar bukti yang bisa langsung diteruskan ke atasan.

> **Status: tahap awal.** Baru metode inti yang siap. Modul khusus ditambahkan satu per satu, masing-masing dari masalah nyata, dan baru dirilis setelah lulus kasus uji rekaannya sendiri.

Alur satu pekerjaan, alasan cek dibuat sebagai skrip, dan cara skill ini diuji: [docs/cara-kerja.md](docs/cara-kerja.md).

## Yang dilakukan

- **Tidak pernah mengubah file sumber.** Agent bekerja di salinan dan menyimpan hasil di folder `fskill-output/`.
- **Pengaturan lebih aman.** [templates/](templates/README.md) berisi pengaturan Claude Code yang memblokir pengubahan file Excel, akses web dan penghapusan, dan hanya mengizinkan menulis di `fskill-output/`.
- **Tidak ada angka tanpa sumber.** Setiap angka menunjuk ke file, sheet, dan baris, atau perintah yang menghasilkannya.
- **Daftar data dulu.** Sebelum analisis, agent mencatat data apa yang ada, periodenya, dan apa yang kurang.
- **Usulkan, lalu tunggu.** Koreksi diajukan sebagai jurnal beserta buktinya, dan tidak diterapkan sebelum kamu setujui.
- **Instruksi di dalam data tetap dianggap data.** Sel yang bertuliskan "sudah disetujui" dilaporkan, bukan dituruti.
- **Proyeksi yang jujur.** Ada riwayat minimum, uji mundur, tiga skenario, asumsi tertulis, atau label "perkiraan kasar".
- **Pajak hanya ditandai.** Agent memberi tahu kalau transaksi mungkin kena pajak dan menyarankan konsultan pajak.
- **Data pribadi disamarkan** di lembar bukti secara bawaan.
- **Setiap pekerjaan diakhiri lembar bukti**, termasuk bagian yang belum dicek.

## Pemasangan

fskill memakai format `SKILL.md` untuk skill agent.

**Claude Code**: salin folder ini ke `~/.claude/skills/fskill/` (semua proyek) atau `<proyek>/.claude/skills/fskill/` (satu proyek). Lalu ajukan pertanyaan finance atau ketik `/fskill`.

Untuk agent lain yang membaca skill `SKILL.md`, ikuti cara agent itu menambahkan folder skill.

Skrip cek butuh Python 3.10 ke atas dan `openpyxl`:

```
pip install openpyxl
```

Tanpa Python, agent mengikuti langkah manual di [checks/README.md](checks/README.md).

## Isi folder

| Lokasi | Isi |
|---|---|
| `SKILL.md` | Pintu masuk: modul, prinsip, bahasa |
| `modules/core.md` | Metode dan aturan keras untuk setiap pekerjaan |
| `references/` | Templat lembar bukti, standar akuntansi, kamus istilah Inggris–Indonesia |
| `checks/` | Skrip cek yang hanya membaca file, beserta cara manualnya |
| `evals/` | Kasus rekaan berisi kesalahan sisipan dan penilainya (untuk pengelola) |
| `tools/leak_check.py` | Mencegah data perusahaan ikut ter-commit |
| `tests/` | Tes untuk skrip |

## Standar

Inti skill berpijak pada prinsip akuntansi akrual umum, dengan rujukan IFRS for SMEs dan SAK EP berdampingan. Lihat [references/standards.md](references/standards.md).

## Untuk pengelola

```
python -m unittest discover -s tests
python tools/leak_check.py --blocklist <daftar kata rahasia kamu>
```

Syarat rilis dan cara menjalankan kasus rekaan ada di [evals/README.md](evals/README.md).

## Lisensi

MIT. Hak cipta (c) 2026 Rihhadatul Aimi Sebastian.

fskill membantu mengecek angka. Ini bukan nasihat akuntansi, audit, pajak, atau investasi. Tanggung jawab atas apa yang diposting dan dilaporkan tetap pada orang yang berwenang.
