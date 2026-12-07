# Closing sejak awal bulan

Status: kandidat kode setelah v2.0.0. Jalur ini menyimpan sumber yang datang bertahap dan menghasilkan **salinan untuk review**. Ia belum membuktikan bahwa agent selalu memilih COA, periode, atau alokasi cabang yang benar; uji dengan akuntan tetap menjadi gerbang rilis.

Pengguna menyebut tujuan, periode dan lokasi bahan. Agent menetapkan daftar sumber yang seharusnya ada dari proses yang disepakati. Saat file dari divisi lain tiba, agent menambahkannya ke catatan bulan yang sama. File asli disalin sebagai versi tetap; jika sumber berubah, versi lama tidak hilang dan hasil yang bergantung pada versi lama perlu diperiksa ulang.

## Apa yang distandarkan

Setiap sumber punya jenis, pemilik, PT, periode, waktu diterima, hash, versi dan status. Setiap fakta hasil pembacaan punya jenis serta rujukan ke baris Excel/CSV atau halaman/paragraf PDF/Word. Isi BPJS, kontrak sewa dan mutasi bank tetap berbeda. Hubungan antar fakta dibuat dari identitas bisnis pada tingkat yang tepat, bukan dari nama file atau angka yang kebetulan sama.

Daftar sumber dibuat sebagai JSON privat, misalnya untuk satu perusahaan:

```json
{"sources": [
  {"id": "bank", "owner": "Treasury", "required": true,
   "entities": ["Entitas-A"], "multiple": true},
  {"id": "journal", "owner": "Accounting", "required": true,
   "entities": ["Entitas-A"]},
  {"id": "contract", "owner": "Legal", "required": false,
   "entities": ["Entitas-A"]}
], "workstreams": [
  {"id": "bank_recon", "sources": ["bank", "journal"],
   "entities": ["Entitas-A"], "required": true},
  {"id": "rent_adjustment", "sources": ["contract"],
   "entities": ["Entitas-A"], "required": false,
   "depends_on": ["bank_recon"]}
]}
```

Daftar itu diturunkan dari proses bulan tersebut; nama bank, PT atau worksheet tidak dikunci di kode. Bila proses belum menetapkan apakah suatu sumber wajib, status kelengkapan tetap terbuka.

`workstreams` menjelaskan pekerjaan yang harus dipertanggungjawabkan dalam hasil closing. `sources` di setiap pekerjaan merujuk pada ID jenis sumber di atas; `depends_on` menyatakan urutan, misalnya penyesuaian yang menunggu rekonsiliasi. `entities` memungkinkan satu pekerjaan dinilai untuk setiap PT. Mesin menolak ID sumber yang tidak ada, pekerjaan berulang, dan lingkaran ketergantungan. Jenis sumber atau pekerjaan yang baru diketahui di tengah bulan dapat ditambahkan lewat `month-extend`; syarat lama tidak dihapus.

## Dari sumber ke hasil closing

Jika daftar pekerjaan ada, workbook hasil wajib mempunyai sheet `fskill close` dengan kolom berikut, persis sesuai urutan:

| Workstream | Entity | Status | Source Versions | Control Metrics | Result Sheet | Result Cell | Open Decision |
|---|---|---|---|---|---|---|---|
| `bank_recon` | `Entitas-A` | `ready` | ID versi bank; ID versi jurnal | Nama kontrol bank; nama kontrol jurnal | `AJP` | `B12` | kosong |

ID versi sumber dan nama kontrol dipisahkan titik koma. Keduanya berasal dari catatan bulan dan sheet `fskill control`, bukan diketik berdasarkan perkiraan. Setiap pekerjaan wajib memiliki satu baris per entitas yang dinyatakan. Versi sumber harus yang masih aktif dan semua kontrol angka yang relevan harus tercantum. `Result Sheet` dan `Result Cell` menunjuk sel hasil yang benar-benar ada dan berisi nilai. Baris audit yang menjelaskan pekerjaan itu harus menyebut `ID_pekerjaan:Entitas` pada kolom `Reference` (untuk pekerjaan global cukup ID); bila lebih dari satu referensi, pisahkan dengan titik koma.

Status `ready` berarti bukti mekanis untuk salinan review tersedia dan semua pekerjaan yang menjadi prasyarat juga `ready`. Bila ada interpretasi PDF/Word yang belum dicek pada dokumen asal, klasifikasi yang belum disepakati, atau hasil yang masih menunggu sumber, gunakan `open`, isi `Open Decision`, dan tandai pekerjaan itu terbuka di `fskill audit`. Status ini tetap memungkinkan satu workbook diserahkan untuk review, tetapi tidak menyatakan jurnal boleh diposting. Pekerjaan wajib yang hilang dari sheet, versi sumber lama, kontrol dari sumber lain, sel hasil kosong, atau pekerjaan lanjutan yang mengaku selesai saat prasyaratnya masih terbuka akan ditolak.

File verifikasi privat mengikat setiap nama kontrol ke pilihan baris sumber dan hasil. Jika file yang sama didaftarkan sebagai dua jenis sumber berbeda, tiap kontrol perlu `source_id` agar versi yang dimaksud tidak ambigu. Jejak ini disalin ke `backup/trace` saat serah terima.

## Batas antara mesin dan aturan perusahaan

| Disimpan di FSkill umum | Disimpan di profil perusahaan/konfigurasi bulan | Pilihan pengguna |
|---|---|---|
| Versi sumber, lokasi fakta, hubungan antarfakta, ketergantungan pekerjaan, pemeriksaan angka, audit dan serah terima | Entitas dan cabang, COA, pemilik data, jenis sumber yang wajib, pemetaan kolom, dasar alokasi, kebijakan periode dan pengakuan | Bahasa, bentuk hasil, lokasi keluaran, kapan meminta penjelasan |

Contohnya, mesin dapat menuntut jejak dari dokumen manfaat karyawan, daftar pegawai dan hasil AJP; pembacaan nominal PDF serta pembagian biaya layanan dan biaya kantor tetap memerlukan bukti atau kebijakan perusahaan. Mesin tidak memuat nama PT, akun, bank atau orang dari satu perusahaan. Profil dan aturan perusahaan tetap berada di ruang kerja privat, bukan paket skill publik.

## Alur yang dijalankan agent

1. `month-start <folder> --period YYYY-MM --goal "<tujuan>" --requirements <json>` membuka catatan bulan. Jika jenis sumber baru teridentifikasi, `month-extend` menambahkannya tanpa mengurangi syarat lama. `month-scan` menemukan file baru atau sumber yang berubah. `month-add` menerima satu file dengan jenis sumber dan PT yang tepat; pemilik dan versi tersimpan.
2. CSV/Excel memakai `month-import` dengan peta kolom privat. Contoh peta: `{"record_type":"bank","sheet":"Pengeluaran","columns":{"reference":"No Bukti","amount":"Debit"},"numeric":["amount"]}`. Nama kolom dapat diganti melalui peta ketika format dari divisi berubah. Fakta yang dihasilkan menyimpan nomor baris asal.
3. Untuk PDF/Word, alat pembaca pada host mengekstrak fakta ke JSONL privat. Setiap baris wajib menyebut `locator` seperti `page 2` atau `paragraph 4`, `type` dan `fields`. `month-import-host` menautkannya ke hash dokumen asli. Ekstraksi ini tetap **perlu cek sumber**; metadata halaman saja tidak membuktikan OCR atau penyalinan nominalnya benar.
4. `month-link-exact` memasangkan hanya fakta dengan kunci lengkap dan unik. Hubungan gabungan atau ambigu dapat dicatat dengan `month-link-proposed`, alasan dan status `inferred` atau `open`; ia muncul untuk review, bukan otomatis dianggap pasti. `month-status` merangkum sumber yang belum datang, belum diimpor, berubah, atau masih terbuka.
5. Agent menyiapkan satu workbook hasil. Tab `fskill audit` menyebut setiap versi sumber aktif dan menandai ekstraksi serta hubungan yang masih terbuka. Tab `fskill control` dan berkas verifikasi privat menghitung ulang setiap populasi angka yang diimpor dari sumber dan tabel hasil. Bila ada daftar pekerjaan, `fskill close` menunjukkan mana yang siap dan mana yang menunggu keputusan. `workflow-finish` menolak sumber atau pekerjaan wajib yang hilang, versi asal yang berubah, impor yang belum dibuat, hubungan lama yang kedaluwarsa, kasus terbuka tanpa jejak audit, populasi numerik tanpa kontrol, dan kontrol angka yang berbeda. Jika lulus, folder terlihat berisi `HASIL-FSKILL.xlsx` atau `.xlsm` dan `backup/`; pekerjaan privat dibersihkan.

Isi `backup/` mencakup versi asli sumber serta jejak bulan, peta kolom, hasil pembacaan, hubungan dan dasar verifikasi. Ini memungkinkan reviewer mengulang jalur angka setelah file kerja dibersihkan.

Untuk rekap transaksi dari PDF, pilih halaman yang memuat ringkasan dan transaksi berdasarkan isi dokumen, lalu catat nomor halaman setiap fakta. Berkas verifikasi dapat menambahkan `row_checks` untuk jumlah baris hasil dan `formula_checks` untuk sel rumus yang baru atau diubah. Rumus tanpa nilai hasil hitung ditolak saat serah terima. Pemeriksaan ini bersifat terarah: agent harus menyatakan baris dan rumus yang material, sedangkan keputusan kategori atau COA tetap perlu bukti kebijakan. Bila file OneDrive tidak dapat dibaca langsung, salin ke area kerja, cocokkan hash salinan dengan sumber, dan catat lokasi asli di audit.

## Menjaga kualitas sambil menekan biaya

Setiap file dibaca penuh hanya ketika perlu diimpor; status harian cukup membandingkan identitas dan perubahan file. Peta format serta hasil impor yang sama dipakai kembali selama versi sumber tidak berubah. Penjumlahan berjalan lokal dan pencocokan unik memakai indeks sementara di disk; model hanya menerima ringkasan dan paket kasus sulit. Keputusan material yang memerlukan orang tetap terbuka. Ukuran keberhasilannya adalah biaya, waktu dan menit review **per hasil yang diterima**, dengan kesalahan material serta transaksi yang terlewat dihitung terpisah.

Koneksi langsung ke portal bank, Drive atau pesan memerlukan keputusan integrasi dan izin pada host yang dipakai. Jalur awal ini menerima ekspor lokal dan dokumen yang dibaca alat host. Tidak ada tindakan yang mengganti ledger asli.

Hasil uji mekanisme dengan file buatan, batas klaim, dan langkah menuju uji lapangan tercatat di [evaluasi closing bulanan](monthly-close-evaluation.md).
