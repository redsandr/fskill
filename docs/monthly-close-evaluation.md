# Uji alur closing bulanan lintas sumber

Pengukuran awal: 6 Desember 2026, sebelum daftar pekerjaan closing ditambahkan. Ini mengukur mesin pemeriksaan lokal pada data **buatan tes**, bukan ketepatan keputusan agent atau akuntan. Kedua kasus dijalankan berurutan dalam satu proses Python yang sudah memuat modul; waktu pembuatan fixture tidak dihitung. `tracemalloc` mencatat puncak alokasi Python selama perintah berjalan, bukan seluruh konsumsi memori sistem, SQLite atau Excel. Waktu dipengaruhi beban komputer; angka di bawah berasal dari satu run, bukan rata-rata populasi. Script saat ini sudah memuat daftar pekerjaan; hasil terbarunya dicatat sesudah tabel awal.

| Metrik | Bank CSV + jurnal Excel + PDF | Payroll Excel + transfer CSV + Word |
|---|---:|---:|
| Waktu mesin pemeriksaan | 1,416 detik | 1,466 detik |
| Puncak alokasi Python terpantau | 2,25 MiB | 1,87 MiB |
| Panggilan CLI | 10 | 10 |
| Semua teks keluaran CLI | 1.788 karakter | 1.792 karakter |
| Keluaran terpanjang satu panggilan | 442 karakter | 443 karakter |
| Pasangan pasti yang sesuai kunci jawaban | 2 dari 2 | 2 dari 2 |
| Fakta dokumen host tetap terbuka | 1 dari 1 | 1 dari 1 |
| Kontrol numerik sumber ke hasil | 2 dari 2 | 2 dari 2 |
| Hasil dan cadangan sumber | 1 workbook, 3 sumber | 1 workbook, 3 sumber |

## Pengukuran setelah daftar pekerjaan closing

Pada 7 Desember 2026, `python evals/monthly_close_benchmark.py` dijalankan sekali dengan dua pekerjaan per kasus: satu pekerjaan rekonsiliasi berstatus `ready` dan satu review dokumen PDF/Word berstatus `open`. Kedua kasus menghasilkan satu workbook dan tiga cadangan sumber. Script memeriksa versi sumber, kontrol angka, sel hasil, audit dan ketergantungan pekerjaan pada gerbang serah terima.

| Metrik | Bank + jurnal + PDF | Payroll + transfer + Word |
|---|---:|---:|
| Waktu mesin pemeriksaan | 1,401 detik | 1,774 detik |
| Puncak alokasi Python terpantau | 2,17 MiB | 1,85 MiB |
| Panggilan CLI | 10 | 10 |
| Seluruh teks keluaran CLI | 1.880 karakter | 1.884 karakter |
| Keluaran terpanjang satu panggilan | 459 karakter | 460 karakter |
| Pekerjaan closing yang dipertanggungjawabkan | 2 | 2 |

Angka ini menunjukkan pemeriksaan baru dapat berjalan pada dua kasus kecil tanpa menambah panggilan CLI. Selisih waktu terhadap tabel awal tidak dapat dipakai sebagai estimasi overhead yang stabil karena masing-masing hanya satu run dan beban mesin dapat berubah. Token model, harga, keputusan akuntansi dan menit review manusia tetap belum diukur oleh benchmark mekanik ini.

Script menegaskan pasangan faktanya, status pembacaan PDF/Word yang belum diverifikasi, kontrol per sumber numerik, satu workbook, tiga sumber yang dicadangkan, dan tidak adanya file kerja privat setelah penyerahan. Uji unit tambahan menolak sumber wajib yang hilang, versi sumber yang berubah, sumber numerik tanpa kontrol, baris lokasi dokumen yang ganda, serta pasangan dengan kunci yang ambigu.

Uji pencocokan skala terpisah memakai **10.000 baris per sumber**, 20.000 fakta dan 10.000 pasangan tepat. Jalankan dengan `python evals/monthly_close_benchmark.py --stress-rows 10000`. Pada pengukuran awal, bagian pencocokan saja memerlukan **4,845 detik**, puncak alokasi Python **4,06 MiB**, keluaran CLI **251 karakter**, dan jejak hubungan di disk **1.860.194 byte**. Indeks SQLite sementara dibersihkan sesudah pencocokan. Angka ini menunjukkan pencocokan tidak perlu memuat seluruh pasangan ke konteks atau ke struktur Python, tetapi belum membuktikan kinerja pada jutaan baris dan belum menghitung memori native SQLite.

**Perbandingan terhadap v2.0.0:** rute instruksi inti tetap 23.167 karakter. Rute bulanan dengan daftar pekerjaan ini memuat 28.750 karakter, sekitar 5.583 karakter lebih banyak dari inti karena pembacaannya bersyarat. Sebelum penambahan daftar pekerjaan, rute bulanan memuat 28.939 karakter. Angka karakter dibagi empat hanyalah perkiraan ukuran konteks, bukan token yang ditagih. Versi 2.0.0 belum mempunyai register bulanan, penggabungan sumber bertahap, atau hubungan fakta PDF/Word dengan baris Excel/CSV. Karena itu belum ada pengukuran baseline yang sepadan untuk biaya per hasil bulanan.

Yang **belum diukur**: token masukan dan keluaran model, harga per run, waktu agent menafsirkan format, kesalahan COA/cabang/periode pada data lapangan, transaksi yang luput, menit review akuntan, memori proses penuh pada workbook besar, dan keandalan ketika host atau Excel terputus. Dua contoh kecil tidak membuktikan skalabilitas pada jutaan baris. PDF/Word pada uji ini adalah dokumen tiruan; JSONL pembacaan host diberi lokasi, tetapi isi dokumen belum diverifikasi independen.

## Gerbang berikutnya

1. Jalankan dua bulan contoh yang strukturnya berbeda dengan **agent** pada model dan batas konteks yang sama; rekam panggilan, input/output token, waktu, pertanyaan, temuan palsu, baris terlewat, dan hasil yang dapat diterima.
2. Jalankan baseline v2.0.0 pada fixture yang sama. Jika baseline tidak mampu memenuhi kontrak bulanan, catat kegagalan kemampuan itu alih-alih mengarang biaya per hasil. Bandingkan langkah yang sama ketika keduanya mampu.
3. Gunakan salinan lapangan yang disetujui untuk review akuntan independen. Cocokkan transaksi, PT, cabang, COA, periode dan nominal, bukan hanya total akhir. Catat menit review dan rupiah yang terdampak pada setiap selisih material.
4. Uji workbook besar, formula, makro, PDF hasil scan, versi sumber yang berubah pada tengah pekerjaan, serta pemulihan setelah proses terputus. Tutup temuan material dengan kasus regresi.
5. Promosikan hanya setelah hasil berulang menunjukkan tidak ada kesalahan material dan biaya **per hasil yang diterima** layak. Sampai itu tercapai, statusnya adalah kandidat salinan untuk review.

Satu hasil yang seimbang dan folder yang rapi membuktikan mekanisme penyerahan bekerja pada fixture. Keduanya tidak membuktikan bahwa seluruh kebijakan akuntansi atau bukti yang datang dari divisi lain sudah ditafsirkan benar.
