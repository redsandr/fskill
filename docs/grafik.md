# Grafik hasil yang terukur

Setiap grafik di bawah menggambar ulang angka yang sudah dipublikasikan di dokumentasi, dengan sumbernya disebut di bawah grafik. Tidak ada pengukuran baru di sini. Gambar ulang dengan `python tools/charts.py`. Teks di dalam grafik berbahasa Inggris. [English](charts.md) · [Riwayat versi](riwayat-versi.md)

## Uji berpasangan

Claude Haiku menjalankan 12 kasus yang sama, sekali dengan dan sekali tanpa fskill. Perubahan terbesar ada pada bukti dan artefak review, dengan biaya sekitar 23% token lebih banyak dan waktu kira-kira dua kali lipat. Hasil ini mendahului alur operator 2.0. [Tabel lengkap dan batasnya](evidence-and-cost.md#2-akurasi-efektivitas-dan-keandalan)

![Batang berpasangan: koreksi terbukti 0 dari 5 lawan 5 dari 5; lembar bukti 0 dari 12 lawan 12 dari 12; ringkasan gaji tanpa nama 0 dari 2 lawan 2 dari 2; penyebab ditemukan 90% lawan 95%; tanpa temuan palsu 12 dari 12 untuk keduanya. Kartu biaya: token agent +23%, 50 ke 113 detik per kasus.](../assets/charts/evaluation.svg)

## Kasus yang diulang

Satu kasus dijalankan sepuluh kali per set selama 1.3.2 dan 1.4.0 disiapkan. Semua set cocok 30 dari 30 fakta; bedanya ada pada aturan keras dan bukti usulan. Sepuluh run per set adalah sampel kecil. [Audit nilai ini](benchmarks.md#earlier-march-model-evaluation)

![Sepuluh blok per baris. Haiku dengan approval gate 8 dari 10 aturan dan 9 dari 10 bukti; dengan catatan preflight 9 dan 10; dengan instruksi --out 10 dan 10; Sonnet dengan instruksi --out 8 dan 9.](../assets/charts/repeated-case.svg)

## Pembaca Excel

2.0 memilih sheet yang diminta sebelum membaca baris. Pada workbook delapan tab, membaca tab pertama turun dari 2,127 ke 0,891 detik dan puncak alokasi Python dari 15,93 ke 2,67 MiB, dengan hasil identik. [Metode](benchmarks.md#reader-performance)

![Dua panel batang berpasangan untuk enam masukan, detik dan puncak MiB Python, v1.4.0 lawan v2.0.0. Memilih satu tab dari workbook empat atau delapan tab memangkas waktu kira-kira separuh; membaca semua tab butuh waktu sama dengan memori lebih kecil.](../assets/charts/readers.svg)

## Pilot CLI

CLI 2.0 yang terpasang di Windows pada 5.000 dan 20.000 baris per tab. Keempat operasi tetap di dalam anggaran yang ditetapkan sebelum run: median 5 atau 20 detik sesuai ukuran dan di bawah 512 MiB. Preview menulis salinan workbook penuh dan menjadi langkah terberat. [Metode](evidence-and-cost.md#3-benchmark-skala) · [Data per run](../evals/benchmarks/2026-12-05-cli-scale.json)

![Batang berpasangan untuk find, inventory, tie, dan preview pada dua ukuran, dengan garis anggaran putus-putus di 20 detik dan 512 MiB. Nilai terbesar 9,714 detik untuk inventory dan 145,1 MiB untuk preview pada 20.000 baris.](../assets/charts/cli-scale.svg)

## Output di chat

Sejak 1.2.0, `tie` mencetak 20 selisih pertama dan menyimpan sisanya di run log. Pada 400 kunci yang berbeda, output turun dari 24.165 ke 1.438 karakter, sementara ke-400 penanda tetap ada di log. Jumlah karakter adalah perkiraan beban konteks, bukan token yang ditagih. [Log evaluasi](../evals/RESULTS.md)

![Dua batang: 24.165 karakter sebelum 1.2.0 dan 1.438 sesudahnya, turun 94%.](../assets/charts/tie-output.svg)

## Rilis

21 tag dalam tujuh hari. [Riwayat versi](riwayat-versi.md)

![Grafik tangga jumlah rilis dari 29 November sampai 5 Desember 2026.](../assets/charts/releases.svg)
