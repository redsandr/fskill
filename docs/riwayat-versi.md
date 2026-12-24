# Riwayat versi

fskill berkembang dari versi pertama untuk penguji sampai 2.0.0 dalam tujuh hari: 21 rilis bertag antara 29 November dan 5 Desember 2026. Halaman ini mengelompokkannya per tonggak. Detail lengkap ada di [catatan perubahan](../CHANGELOG.md); [English](release-history.md).

![Animasi riwayat rilis: 21 rilis dari v0.1.0 sampai v2.0.0, kartu untuk setiap tonggak dan daftar kemampuan yang terus bertambah.](../assets/demo-versions.gif)

![Grafik tangga jumlah rilis. Lima belas tag pada 29 dan 30 November membangun metode, Askboss, dan daftar tugas; 1.2.0 sampai 2.0.0 menyusul antara 2 dan 5 Desember.](../assets/charts/releases.svg)

## Tonggak

| Versi | Tanggal | Yang berubah bagi pengguna | Demo atau grafik |
|---|---|---|---|
| **0.1 – 0.2** | 29 Nov | Metode inti dengan sembilan aturan keras dan delapan langkah; 13 cek baca-saja; run log yang mengikat setiap angka ke sel sumber atau cek yang tercatat; installer untuk banyak agent. | — |
| **0.3 – 0.4** | 29 Nov | Pratinjau dulu: salinan `.preview.xlsx` lengkap dengan saldo sebelum dan sesudah serta kode persetujuan; backup sebelum file sumber diubah. | [Demo kas kecil](../assets/demo.gif) |
| **0.5 – 0.7** | 29 Nov | Step 0 mengubah target menjadi rencana dengan ukuran selesai; `inventory --brief`, `find`, dan `tie` yang ringkas menjaga isi file tetap di luar chat; VBA dibaca langsung dari file. | [Demo migrasi](../assets/demo-terminal-migration.gif) |
| **0.8 – 0.9** | 29 Nov | Askboss, hanya dimulai atas permintaan pengguna; demo bergerak; `npx skills add redsandr/fskill -g`. | [Demo Askboss](../assets/demo-askboss.gif) |
| **1.0 – 1.1** | 29 – 30 Nov | Setiap pratinjau punya kode persetujuan sendiri yang terikat ke bukti simulasi; Askboss menyerahkan daftar tugas untuk diubah dan disetujui; `plan --edit`. | [Cara kerja Askboss](cara-kerja.md#askboss-daftar-tugas-disetujui-dulu) |
| **1.2** | 2 Des | `NOTHING TESTED` bila tidak ada baris terbaca; hasil besar disimpan utuh; `tie` menampilkan 20 selisih dan mencatat sisanya. | [Demo konteks](../assets/demo-context.gif) · [grafik](grafik.md#output-di-chat) |
| **1.3** | 3 – 5 Des | Persetujuan terikat ke kata, pemilik, dan target tiap tugas; balasan lebih singkat dengan satu pertanyaan; pemberitahuan rilis baru dalam satu baris. | [Grafik](grafik.md#kasus-yang-diulang) |
| **1.4** | 5 Des | `evidence --check` menolak usulan tanpa pratinjau dan kodenya; `--out` mengirim semua hasil ke satu folder. Haiku: 10 dari 10 run lulus semua aturan keras. | [Kasus yang diulang](grafik.md#kasus-yang-diulang) |
| **2.0** | 5 Des | Operator menerapkan koreksi dari terminal terpisah dengan lock, backup terverifikasi, dan tanda terima; cek Excel hanya membaca sheet yang diminta; mesin cek modular. | [Demo utama](../assets/demo-hero.gif) · [Pembaca](grafik.md#pembaca-excel) |
| **2.1** | 19 Des | Setiap pekerjaan, termasuk pertanyaan biasa, diakhiri lembar bukti, dan fakta yang belum pasti menjadi pertanyaan di balasan yang sama dengan pratinjau sudah siap; `integrity` memberi catatan bila cek berjalan tanpa lembar bukti. Menambah alur satu hasil (file mentah ke satu workbook tinjauan) dan alur closing sepanjang bulan, keduanya masih perlu diuji dengan agent dan akuntan. | [Panduan](alur-satu-hasil.md) · [Status](workflow-rollout.md) |
| **2.2** | 20 Des | Membaca file besar lebih cepat (filter tanggal, pencarian CSV bertahap, beberapa rentang baris sekali jalan), `inventory --fields`, cek baca-saja berkelompok, serta persetujuan dan pesan selesai rencana yang lebih ketat. | [Catatan perubahan](../CHANGELOG.md) |
| **2.2.1** | 25 Des | Balasan dengan urutan tetap yang bisa dibaca sekilas, tidak mencurigai transaksi dobel hanya dari tanggal dan nominal yang sama, dan lembar bukti tidak lagi gagal karena hitungan percobaan yang tidak dipakai. Biaya sekitar 11% lebih tinggi daripada 2.2.0 pada sembilan kasus fiksi. | [Hasil](../evals/RESULTS.md) |

## Bagaimana demo mengikuti versi

Setiap demo digambar oleh skrip di [`tools/demos/`](../tools/demos) dan menampilkan versi skill dari `skills/fskill/SKILL.md` di pojok atas, sehingga setiap GIF selalu menunjukkan rilis yang digambarkannya. Setelah rilis, jalankan:

```text
python tools/demos/render_all.py
python tools/charts.py
```

Perintah pertama merender semua GIF di `assets/`; perintah kedua menggambar ulang grafik di `assets/charts/` dari angka di dokumentasi. Untuk menambah tonggak di animasi rilis, tambahkan satu entri di `MILESTONES` pada [`tools/demos/versi.py`](../tools/demos/versi.py) dan satu baris di tabel di atas.
