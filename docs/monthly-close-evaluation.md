# Uji alur closing bulanan lintas sumber

Tanggal pengukuran: 6 Desember 2026. Perintah reproduksi: `python evals/monthly_close_benchmark.py --stress-rows 10000`. Ini mengukur mesin pemeriksaan lokal pada data **fiktif**, bukan ketepatan keputusan agent atau akuntan. Kedua kasus dijalankan berurutan dalam satu proses Python yang sudah memuat modul; waktu pembuatan fixture tidak dihitung. `tracemalloc` mencatat puncak alokasi Python selama perintah berjalan, bukan seluruh konsumsi memori sistem, SQLite atau Excel. Waktu dipengaruhi beban komputer; angka di bawah berasal dari satu run yang dapat diulang, bukan rata-rata populasi.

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

Script menegaskan pasangan faktanya, status pembacaan PDF/Word yang belum diverifikasi, kontrol per sumber numerik, satu workbook, tiga sumber yang dicadangkan, dan tidak adanya file kerja privat setelah penyerahan. Uji unit tambahan menolak sumber wajib yang hilang, versi sumber yang berubah, sumber numerik tanpa kontrol, baris lokasi dokumen yang ganda, serta pasangan dengan kunci yang ambigu.

Uji pencocokan skala terpisah memakai **10.000 baris per sumber**, 20.000 fakta dan 10.000 pasangan tepat. Bagian pencocokan saja memerlukan **4,845 detik**, puncak alokasi Python **4,06 MiB**, keluaran CLI **251 karakter**, dan jejak hubungan di disk **1.860.194 byte**. Indeks SQLite sementara dibersihkan sesudah pencocokan. Angka ini menunjukkan pencocokan tidak perlu memuat seluruh pasangan ke konteks atau ke struktur Python, tetapi belum membuktikan kinerja pada jutaan baris dan belum menghitung memori native SQLite.

**Perbandingan terhadap v2.0.0:** rute instruksi inti tetap 23.167 karakter sebelum dan sesudah perubahan. Rute bulanan baru memuat 28.939 karakter, sekitar 5.772 karakter lebih banyak dari inti karena pembacaannya bersyarat. Angka karakter dibagi empat hanyalah perkiraan ukuran konteks, bukan token yang ditagih. Versi sebelumnya belum mempunyai register bulanan, penggabungan sumber bertahap, atau hubungan fakta PDF/Word dengan baris Excel/CSV. [Uji agent ChatGPT berpasangan berikutnya](w1-chatgpt-evaluation.md) mencatat token nyata, tetapi belum menetapkan biaya uang per hasil yang diterima.

Yang **belum diukur dalam uji mekanik ini**: token masukan dan keluaran model, harga per run, waktu agent menafsirkan format, kesalahan COA/cabang/periode pada data lapangan, transaksi yang luput, menit review akuntan, memori proses penuh pada workbook besar, dan keandalan ketika host atau Excel terputus. Uji agent W1 kini mengukur token dan waktu pada dua kasus fiktif secara terpisah. Dua contoh kecil tidak membuktikan skalabilitas pada jutaan baris. PDF/Word pada uji mekanik ini adalah dokumen tiruan; JSONL pembacaan host diberi lokasi, tetapi isi dokumen belum diverifikasi independen.

## Gerbang berikutnya

1. Ulangi [uji agent ChatGPT awal](w1-chatgpt-evaluation.md) dengan permintaan pengguna biasa dan label arm yang tidak memberi tahu versinya. Rekam setiap percobaan, token cached dan noncached, waktu, pertanyaan, temuan palsu, baris terlewat, dan menit review manusia.
2. Bandingkan baseline v2.0.0 dan kandidat pada fixture dan host yang sama dalam beberapa pengulangan. Jika salah satu arm tidak mampu memenuhi kontrak bulanan, catat kegagalan tersebut alih-alih mengarang biaya per hasil yang diterima.
3. Gunakan salinan lapangan yang disetujui untuk review akuntan independen. Cocokkan transaksi, PT, cabang, COA, periode dan nominal, bukan hanya total akhir. Catat menit review dan rupiah yang terdampak pada setiap selisih material.
4. Uji workbook besar, formula, makro, PDF hasil scan, versi sumber yang berubah pada tengah pekerjaan, serta pemulihan setelah proses terputus. Tutup temuan material dengan kasus regresi.
5. Promosikan hanya setelah hasil berulang menunjukkan tidak ada kesalahan material dan biaya **per hasil yang diterima** layak. Sampai itu tercapai, statusnya adalah kandidat salinan untuk review.

Satu hasil yang seimbang dan folder yang rapi membuktikan mekanisme penyerahan bekerja pada fixture. Keduanya tidak membuktikan bahwa seluruh kebijakan akuntansi atau bukti yang datang dari divisi lain sudah ditafsirkan benar.
