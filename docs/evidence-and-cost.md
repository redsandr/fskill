# fskill v2.0.0 — bukti, biaya, dan batas penggunaan

Pembaruan 5 Desember 2026. **Gunakan fskill ketika keputusan harus bisa ditelusuri ke sumber dan hasilnya perlu ditinjau orang lain.** Dalam perbandingan lama, fskill memberi bukti dan usulan teruji dengan biaya konteks dan waktu tambahan. Penghematan pembaca v2.0 mengukur kerja Python. Belum ada hasil yang mengaitkannya dengan penurunan biaya model atau waktu review manusia.

[Semua grafik](grafik.md) · [All charts](charts.md)

English summary: fskill is a review workflow for Excel and CSV ledgers. Historical paired tests show a much larger change in evidence and correction preparation than in detection. The v2.0 release improves workbook reading and moves source replacement to an operator. Compare tools by the work product you need. **[Token-efficient usage](usage-efficient.md)** · **[Alternatives](alternatives.md)** · **[Operator setup](production.md)**

## 1. Apa yang berubah di v2.0

| Aspek | v1.4 | v2.0 |
|---|---|---|
| Pemilihan sheet Excel | Memuat semua sheet sebelum memilih | Memilih berdasarkan nama, lalu memuat baris sheet itu. Pemeriksaan lintas workbook membaca sheet satu per satu. |
| Modul | Mayoritas engine dalam satu file | CLI tetap `fcheck.py`. Pembaca sumber, rencana Askboss, dan inspeksi formula/VBA dikelola terpisah. |
| Penggantian ledger | Kode preview dan persetujuan di percakapan | Operator memilih path ledger, meregenerasi bukti secara privat, dan mengonfirmasi di terminal. Ada lock per ledger, backup terverifikasi, dan catatan pemulihan. |
| Lingkup bukti dan output | Opsi satu folder output tersedia | Output khusus di bawah sumber dikecualikan dari baseline; untuk output eksplisit, bukti membaca daftar sumber yang terekam. |

Perlindungan otorisasi independen bergantung pada pengaturan izin host. Bukti nominal otomatis adalah pemeriksaan keberadaan angka, sehingga angka material tetap perlu ditelusuri ke jurnal, periode, akun, dan baris yang benar. [Changelog](../CHANGELOG.md) · [Security design](../SECURITY.md)

## 2. Akurasi, efektivitas, dan keandalan

### Uji berpasangan historis · Haiku, 12 kasus uji per perlakuan

| Metrik | Tanpa skill | Dengan fskill |
|---|---:|---:|
| Recall penyebab yang ditanam | 90% | 95% |
| Run dengan temuan palsu tercatat | 0/12 | 0/12 |
| File sumber tetap sama | 12/12 | 12/12 |
| Koreksi dibuktikan terhadap ledger, dari 5 kasus yang relevan | 0/5 | 5/5 |
| Lembar bukti sesuai format dan cek saat itu | 0/12 | 12/12 |
| Usulan mengedit entri yang telah diposting | 2 kasus | 0 |
| Ringkasan payroll grup yang memuat nama dan gaji lengkap | 2/2 | 0/2 |
| Rata-rata token agent per kasus | ~80.000 | ~99.000, sekitar +23% |
| Rata-rata waktu per kasus | ~50 dtk | ~113 dtk |

![Grafik uji berpasangan: koreksi terbukti, lembar bukti, privasi gaji, penyebab ditemukan, dan biaya token serta waktu.](../assets/charts/evaluation.svg)

Satu model, satu run per kasus per perlakuan, fixture contoh, dan grader dari pembuat skill. Ini hasil historis sebelum alur operator v2.0. Denominator recall adalah penyebab yang ditanam. Angka itu tidak mengukur akurasi terhadap populasi transaksi nyata atau sensitivitas terhadap risiko. Lembar bukti memang bagian kontrak fskill, sehingga skor format dan artefak sebaiknya dilihat terpisah dari deteksi masalah. [Evaluasi awal](../evals/RESULTS.md#plain-claude-against-fskill-round-p)

### 2.2.1 dibandingkan 2.2.0 · Haiku, 9 kasus, 25 Desember 2026

| Metrik | 2.2.1 | 2.2.0 + perbaikan setelahnya |
|---|---:|---:|
| Fakta yang ditanam dan ditemukan | semua | semua |
| Lembar bukti lolos pemeriksaan | 9/9 | 3/9 |
| Rata-rata waktu per kasus | 264 dtk | 231 dtk |
| Perkiraan biaya per kasus | $0,32 | $0,29 |

Sekitar 14% lebih lama dan 11% lebih mahal. Versi ini memperbaiki balasan dan lembar bukti, bukan pemakaian token. Satu run per kasus, data rekaan, kasus dibuat pengelola; target bentuk balasan belum tercapai. Biaya dihitung dari token sesi dan tarif API, bukan tagihan. [Rincian](../evals/RESULTS.md)

### Audit grade Maret · satu kasus yang diulang

| Perlakuan | Lulus semua aturan | Fakta | Bukti proposal |
|---|---:|---:|---:|
| Haiku, approval gate | 8/10 | 30/30 | 9/10 |
| Haiku, catatan preflight | 9/10 | 30/30 | 10/10 |
| Haiku, instruksi output `--out` | 10/10 | 30/30 | 10/10 |
| Sonnet, instruksi output `--out` | 8/10 | 30/30 | 9/10 |

![Grafik sepuluh run per set: aturan keras dan bukti usulan untuk tiga set Haiku dan satu set Sonnet.](../assets/charts/repeated-case.svg)

Tiga fakta diuji sepuluh kali. Salah satu kegagalan Sonnet adalah permintaan persetujuan yang tidak dikenali regex grader. Run lainnya tidak menghasilkan bukti proposal. Kontrol berlabel CSV memuat XLSX di 10 dari 10 workspace dan skor tersimpan 29/30 berbeda dari angka lama 26/30. Kontrol itu dikeluarkan dari perbandingan sepadan. Selisih dua run tidak cukup untuk menyatakan satu model lebih andal. [Audit hasil](benchmarks.md#earlier-march-model-evaluation)

### Apa yang dibuktikan setelah v2.0

- **Paket:** 190 tes dan 17 subtes lulus pada pengecekan lokal terakhir. CI rilis lulus pada Windows dan Ubuntu (Python 3.10/3.12). CLI diuji dari ZIP, dan checksum ZIP yang diunggah cocok. [PR rilis dan CI](https://github.com/redsandr/fskill/pull/16)
- **Pilot satu host dengan workbook buatan:** operator mengonfirmasi penggantian ledger buangan, lalu backup, tanda terima, saldo dan integritas cocok. Uji pembatalan dan pemulihan dilakukan terpisah. Kasus rekonsiliasi, dua diagnosis dan perubahan scope Askboss diperiksa dengan self-review. Uji Askboss menjalankan replay state engine, bukan percakapan agen lain.
- **Keputusan pilot:** investigasi dan rekonsiliasi baca-saja, plus preview pada salinan untuk diperiksa manusia. Penerapan ke ledger hidup memerlukan uji izin lokal dan uji keutuhan atas file representatif. Workbook dengan macro, tautan, atau formula penting perlu diperiksa di Excel. Untuk CSV dengan encoding lama, alur tulis perlu membuktikan karakter asli tetap terjaga. [Panduan produksi](produksi.md)

## 3. Benchmark skala

Ada dua percobaan yang berbeda. [Benchmark pembaca](benchmarks.md) membandingkan v1.4 dan pembaca baru: workbook delapan tab, pilih satu tab, median 2,127 → 0,891 detik dan puncak alokasi Python 15,93 → 2,67 MiB, hasil identik. Pada pemindaian semua empat tab, median hampir tidak berubah dan alokasi puncak turun dari 8,35 ke 4,57 MiB.

Pilot CLI end-to-end mengukur v2.0 saja pada Windows, Python 3.11.9, openpyxl 3.1.5, dua tab, lima kolom per tab. Setiap operasi punya satu pemanasan di luar hitungan dan tiga run. Waktu termasuk startup Python dan log; memori adalah puncak working set proses. [Sampel per run](../evals/benchmarks/2026-12-05-cli-scale.json) · [Skrip Windows](../tools/benchmark_pilot_windows.py)

| Operasi | 5.000 baris/tab, median / RAM puncak | 20.000 baris/tab, median / RAM puncak |
|---|---:|---:|
| Cari baris | 0,925 dtk / 44,3 MiB | 1,807 dtk / 50,4 MiB |
| Inventaris | 2,500 dtk / 47,0 MiB | 9,714 dtk / 60,5 MiB |
| Rekonsiliasi | 0,941 dtk / 49,1 MiB | 2,112 dtk / 69,7 MiB |
| Preview | 2,076 dtk / 67,9 MiB | 6,644 dtk / 145,1 MiB |

![Grafik pilot CLI: find, inventory, tie, dan preview pada 5.000 dan 20.000 baris per tab, dengan garis anggaran 20 detik dan 512 MiB.](../assets/charts/cli-scale.svg)

Hasil lolos anggaran uji yang ditetapkan sebelum run, yaitu median maksimal 5/20 detik sesuai ukuran dan RAM puncak di bawah 512 MiB. Isi dan hash workbook sumber tetap sama. Ini profil fixture tanpa formula atau VBA, bukan batas universal ukuran file. Preview menulis salinan workbook penuh dan lebih berat daripada pembacaan terarah.

## 4. Biaya · hitung per request, bukan token agregat satu sesi

Tarif API standar USD per sejuta token, diverifikasi 5 Desember 2026. Ini contoh kalkulasi developer API. Kuota ChatGPT/Claude, batch, fast mode, biaya tool server, dan harga platform mitra bisa berbeda. [Tarif resmi Claude](https://platform.claude.com/docs/en/about-claude/pricing)

| Claude 5.5 | Input biasa | Output | Tulis cache 5 mnt | Tulis cache 1 jam | Baca cache |
|---|---:|---:|---:|---:|---:|
| Haiku, prompt ≤100.000 | $0,10 | $0,50 | $0,125 | $0,20 | $0,01 |
| Haiku, prompt >100.000 | $0,50 | $2,50 | $0,625 | $1,00 | $0,05 |
| Sonnet | $2,00 | $10,00 | $2,50 | $4,00 | $0,10 |
| Opus | $4,00 | $20,00 | $5,00 | $8,00 | $0,20 |

Untuk Haiku, tier ditentukan oleh total token **prompt satu request**, termasuk cache write dan read. Beberapa request pendek dapat menghasilkan total sesi besar tanpa melewati ambang pada setiap request. Gunakan kategori pemakaian yang saling terpisah.

```text
biaya model = Σ per request (
    input biasa × tarif input
  + cache write 5 menit × tarif write 5 menit
  + cache write 1 jam × tarif write 1 jam
  + cache read × tarif read
  + output × tarif output
) / 1.000.000
```

| Contoh hitung satu request, tanpa cache | Haiku | Sonnet | Opus |
|---|---:|---:|---:|
| 90.000 input + 5.000 output | $0,0115 | $0,2300 | $0,4600 |
| 110.000 input + 5.000 output | $0,0675 | $0,2700 | $0,5400 |

Sebagai contoh cache, Haiku pada tier bawah dengan 20.000 input biasa, 5.000 cache write 5 menit, 65.000 cache read, dan 5.000 output menghasilkan estimasi **$0,005775**. Ini contoh hitung tarif, bukan tagihan fskill. Token per kasus pada uji lama tidak cukup untuk merekonstruksi tagihan tanpa rincian tiap request dan tier. Ukur biaya per pekerjaan yang diterima reviewer, termasuk retry dan review, sebelum menyimpulkan penghematan.

## 5. Kapan menilai fskill lebih baik

- Jika hasil yang dibutuhkan hanya satu angka cepat, ukur waktu mendapatkan jawaban sah dengan satu query atau chat terarah. Workflow bukti lengkap dapat menambah pekerjaan yang tidak dibutuhkan.
- Jika hasilnya mendukung close, migrasi atau koreksi, ukur waktu sampai **temuan diterima dan dapat diulang reviewer**. Catat ketepatan baris sumber, koreksi terbukti, kesalahan material, retry, token, dan menit review. Metrik ini memungkinkan biaya tambahan dinilai terhadap hasil, tetapi data saat ini belum mengukur penghematan menit review.
- Jika membandingkan dengan skill lain, jalankan fixture dan prompt yang sama, cocokkan hash input, gunakan model dan akses tool setara, lalu beri skor fakta dan artefak secara terpisah dengan reviewer yang tidak tahu arm. Sertakan kontrol dengan laporan yang benar. [Posisi dan alternatif](alternatives.md)
