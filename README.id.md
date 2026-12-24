![fskill. Cek sumber dan tunjukkan dari mana angkanya berasal.](assets/banner.svg)

# fskill

**Temukan di mana angka di pembukuan Excel atau CSV-mu bermasalah, dan lihat baris sumber di balik setiap jawaban.**

fskill adalah skill untuk agent AI seperti Claude Code, Codex, dan ChatGPT. Berikan buku besar, mutasi bank, atau workbook, lalu bertanya dengan bahasa sehari-hari. Kamu mendapat jawaban singkat, baris sumber, usulan koreksi yang sudah diuji, dan lembar bukti. Operator memeriksa pratinjau dan menerapkan perubahan dari terminal terpisah.

Untuk pekerjaan berbentuk folder dan target hasil, tersedia alur kerja baru: agent memilih sumber, menyelesaikan pasangan yang pasti, menelusuri pengecualian, lalu menyiapkan **satu workbook untuk review** dengan jejak audit dan kontrol angka di dalamnya. Salinan sumber ada di folder `backup/`; file kerja privat dibersihkan setelah hasil lolos. Untuk closing dengan file dari berbagai divisi, kandidat ini juga mencatat pemilik, versi, format dan hubungan antarsumber. Daftar pekerjaan closing per PT memastikan setiap pekerjaan wajib ditautkan ke sumber, kontrol dan lokasi hasil, atau ditandai terbuka untuk review. Aturan COA dan kebijakan perusahaan tetap di profil terpisah. Akurasi agent dan penghematan token masih perlu uji berpasangan. [Alur satu hasil](docs/alur-satu-hasil.md) · [Closing sepanjang bulan](docs/closing-sepanjang-bulan.md) · [Status penerimaan](docs/workflow-rollout.md).

[Coba showcase interaktif](https://fskill-umber.vercel.app/) · [Lihat cara kerjanya](#lihat-cara-kerjanya) · [Coba dalam 5 menit](#coba-dalam-5-menit) · [Bukti](#bukti) · [Riwayat versi](docs/riwayat-versi.md) · [Panduan pemasangan](docs/pemasangan.md) · [English](README.md)

![fskill 2.0 dalam satu alur: agent menemukan transfer bank yang tercatat dua kali dan biaya admin yang belum dijurnal, membuktikan dua jurnal membawa selisih dari Rp2.655.000 ke nol di pratinjau, lalu berhenti. Di terminal operator yang terpisah, kode dikonfirmasi, buku besar dikunci dan dicadangkan, lalu koreksi diterapkan.](assets/demo-hero.gif)

*Di 2.0, agent menelusuri dan membuktikan; operator yang menerapkan. Selisih saldo bank Rp2.655.000 menjadi nol lebih dulu di pratinjau, dan buku besar asli baru berubah setelah operator mengonfirmasi kodenya di terminal terpisah.*

## Untuk siapa

**Cocok untuk** staf keuangan dan akuntansi, serta orang yang meninjau pekerjaan mereka, saat pertanyaannya "kenapa saldo ini minus?", "kenapa dua laporan ini berbeda?", atau "tim sudah bisa pindah ke workbook baru belum?". fskill membaca file Excel (`.xlsx`, `.xlsm`) dan CSV.

**Tidak untuk** bantuan coding umum, nasihat investasi pribadi, atau pelaporan pajak. Kalau sebuah transaksi mungkin berpajak, fskill menyebut pajaknya dan mengarahkanmu ke konsultan; fskill tidak pernah memutuskannya.

## Kenapa dipakai

- **Setiap angka ada sumbernya.** Jawaban menyebut file, sheet, dan baris, atau pemeriksaan yang menghasilkannya. Angka yang tidak bisa ditelusuri dilaporkan sebagai belum diketahui.
- **Koreksi diuji sebelum kamu melihatnya.** Agent mengusulkan jurnal baru bertanggal, mengujinya terhadap buku besar, dan mencatat saldo sebelum dan sesudah di lembar bukti. Agent tidak mengedit entri yang sudah terposting.
- **Kendali tetap di tanganmu.** Tidak ada yang diterapkan sebelum kamu menyetujui pratinjau, dan file asli dicadangkan lebih dulu. Untuk pekerjaan luas, **Askboss** memberimu daftar tugas untuk diubah dan disetujui sebelum ada pekerjaan yang dimulai.
- **Balasannya bisa dibaca sekilas.** Jawaban dan hal yang belum terbukti ada di awal, lalu bukti beserta barisnya, langkah bernomor, dan catatan. Cara menghitungnya ada di lembar bukti.
- **Orang lain bisa meninjaunya.** Lembar bukti berisi daftar file, pemeriksaan, temuan, dan hal yang masih perlu dikonfirmasi. Setiap pekerjaan diakhiri lembar bukti, termasuk pertanyaan biasa. Bila ada fakta yang belum pasti, agent menanyakannya di balasan yang sama, dengan lembar bukti dan pratinjau koreksi sudah disiapkan.

## Lihat cara kerjanya

Setiap demo mengikuti satu jenis masalah keuangan dari pertanyaan sampai persetujuan, dan mencantumkan versi yang ditampilkan di pojoknya. Teks di layar berbahasa Indonesia. Semua bisa dirender ulang dengan `python tools/demos/render_all.py`.

### Dapat jawaban sebelum rapat

“Tolong beresin file Excel ini, sebentar lagi ada rapat.” Demo membandingkan saran umum dari chat AI biasa dengan fskill, yang mencocokkan buku besar dan rekap kasir lalu menunjuk penjualan 14 Mei yang tercatat dua kali beserta kedua jurnalnya. Usulan pembalikan menunggu persetujuan.

![Spreadsheet menyorot dua baris penjualan yang sama. Chat AI biasa memberi saran umum, sedangkan terminal fskill menunjuk jurnal JU-0302 dan JU-0303 senilai Rp5.760.000 dan menunggu persetujuan.](assets/demo-meeting.gif)

### Askboss: daftar tugas sebelum ada pekerjaan

“Bantu persiapkan tutup buku November.” Tanpa Askboss, setiap rekomendasi AI di-OK-kan, file membengkak jadi 14 sheet dan 2.300 rumus, dan pemiliknya tidak lagi paham filenya sendiri. Dengan Askboss, agent membaca file dulu lalu menyerahkan draf daftar tugas; belum ada yang dikerjakan. Pengguna menghapus satu tugas, menambah cek kas kecil, dan menyerahkan pajak ke konsultan, lalu menyetujui. Hanya tugas yang disetujui yang dijalankan, satu per satu, dan file Excel tetap belum diubah. [Cara kerja Askboss](docs/cara-kerja.md#askboss-daftar-tugas-disetujui-dulu).

![Dua babak: tanpa Askboss file Excel jadi padat dan membingungkan; dengan Askboss agent menyerahkan daftar tugas, pengguna mengedit dan menyetujuinya, dan hanya tugas yang disetujui yang dijalankan sementara file tetap belum diubah.](assets/demo-askboss.gif)

### Menelusuri bukti kas kecil

Bukti KK-017 senilai Rp250.000 ada di baris 18 log kas kecil dan belum masuk buku besar. Lihat bagaimana fskill menelusuri selisihnya, menguji usulan jurnal, lalu menunggu persetujuan.

![Agent menelusuri bukti kas kecil yang hilang, menguji jurnal koreksi, dan menunggu persetujuan.](assets/demo.gif)

### Pindah ke file Excel baru

“File Excel lama berat. Bisa bantu tim pindah ke file baru tanpa bikin angka laporan berubah?” fskill mengusulkan ukuran selesai dan memecah pekerjaan jadi beberapa tugas. Setelah staf setuju dengan rencananya, agent menemukan penjualan 14 Februari senilai Rp4.330.500 yang belum masuk. Pratinjau hasil perbaikan cocok untuk keenam total per bulan dan cabang. Di akhir contoh, staf mencatat keputusan untuk pindah.

![Dalam satu tampilan terminal, rencana bergerak dari persetujuan ke pemeriksaan, uji ulang, dan keputusan staf untuk pindah.](assets/demo-terminal-migration.gif)

### Chat tetap ringkas, bukti tetap lengkap

Sejak 1.2.0, `tie` menampilkan 20 selisih pertama dan menyimpan sisanya di run log. Diukur pada 400 kunci yang berbeda, teks yang masuk ke chat turun dari **24.165 ke 1.438 karakter (-94%)**, sementara ke-400 penanda selisih tetap tercatat di log. Angka ini jumlah karakter output cek, bukan token agent dari awal sampai akhir.

![Kiri: kisi 400 kunci yang berbeda. Sebelum 1.2.0 setiap selisih dicetak ke chat, 24.165 karakter. Sesudah 1.2.0 chat mendapat ringkasan dengan 20 selisih pertama dan run log menyimpan ke-400, 1.438 karakter, turun 94%.](assets/demo-context.gif)

[Coba dengan workbook yang sama](#coba-dalam-5-menit).

## Dibangun dari pekerjaan nyata

Ke-14 contoh workbook dan kasus evaluasi mengikuti pekerjaan keuangan nyata: sheet, kolom, dan urutan baris file aslinya dipertahankan, sementara tidak ada data perusahaan yang masuk ke repo. Dengan begitu masalahnya tetap realistis dan file-nya aman dibagikan.

Salah satu pekerjaan nyata di baliknya adalah workbook akuntansi produksi dengan puluhan tab dan ratusan ribu rumus. Workbook itu dicocokkan dengan referensinya sel demi sel sampai setiap selisih punya sebab yang tercatat, lalu dijalankan melalui lebih dari seribu laporan berturut-turut tanpa galat. Demo "pindah ke file Excel baru" di atas mengikuti pola yang sama dalam skala kecil.

## Cara kerja

Agent memeriksa file dan periode yang tersedia, mencocokkan angka, lalu menelusuri selisih sampai ke baris sumber. Untuk pekerjaan besar, agent menyimpan rencana dan mencatat rujukan bukti untuk langkah yang selesai. Alur satu hasil menyimpan pekerjaan sementara secara privat dan menyerahkan satu workbook serta backup setelah kontrol angka dan jejak sumber lulus.

![Alur dari pertanyaan awal dan pemeriksaan sumber sampai pratinjau, persetujuan, dan lembar bukti.](assets/flow.svg)

**Dari mana pengamannya?** Metode menentukan kapan agent perlu meminta persetujuan. Skrip memeriksa angka dan usulan perubahan. Pengaturan opsional di Claude Code menambah pembatasan pada tingkat aplikasi. Penanganan file di aplikasi lain mengikuti pengaturan izinnya. [Baca catatan keamanan](SECURITY.md).

![Tiga lapis pengaman: metode kerja, skrip pemeriksaan, dan pengaturan aplikasi opsional.](assets/layers.svg)

## Coba dalam 5 menit

**1. Pasang untuk agent-mu.** Untuk Codex, jalankan perintah di bawah dengan Python 3.10 atau lebih baru. Untuk Claude Code, ganti `codex` dengan `claude-code`. Untuk ChatGPT dan aplikasi lain, buka [panduan pemasangan](docs/pemasangan.md).

```bash
git clone https://github.com/redsandr/fskill.git
cd fskill
python tools/install.py codex
python -m pip install openpyxl
```

Atau, kalau ada Node.js, cukup satu baris: `npx skills add redsandr/fskill -g`. Perintah ini hanya memasang skill-nya dan menanyakan ke agent mana skill dipasang.

**2. Buat file contoh.** Jalankan perintah ini dari folder repo yang baru diunduh.

```bash
python examples/make_example.py migrasi ./fskill-example
```

**3. Tanyakan ke agent.** Buka atau mulai ulang agent, arahkan ke `fskill-example/migrasi`, lalu tempel pertanyaan yang muncul. Kamu juga bisa tanya, “Pakai fskill untuk bandingkan rekap penjualan lama dan baru. Selisihnya di mana, dan staf sudah bisa pindah belum?”

Ganti `migrasi` dengan `kas` untuk kasus kas kecil, `mei` untuk demo bahan rapat, atau `rekap-rusak` untuk rekonsiliasi dengan data yang belum lengkap. Lihat [14 contoh dan kunci jawabannya](examples/README.md).

**Coba Askboss.** Di folder `fskill-example/migrasi` yang sama, ketik `fskill askboss: tim mau pindah ke file baru bulan depan`. Agent menampilkan daftar tugas; balas dengan perubahan, misalnya "hapus 5, tambah cek per cabang", lalu setujui.

## Bukti

Evaluasi lama dengan Claude Haiku menguji 12 kasus uji yang sama. Tiap kasus dijalankan satu kali per perlakuan, dengan dan tanpa skill. Angka ini mendahului alur operator v2.0.

| | Chat AI biasa | Dengan fskill |
|---|---|---|
| Koreksi diuji terhadap buku besar sebelum ditampilkan | 0 dari 5 | **5 dari 5** |
| Lembar bukti yang lulus pemeriksaan saat evaluasi | 0 dari 12 | **12 dari 12** |
| Mengusulkan mengedit entri terposting, bukan jurnal baru | 2 kasus | **0** |
| Ringkasan gaji untuk grup chat | nama lengkap dan gaji di 2 dari 2 | **hanya total dan jumlah** |
| Penyebab yang ditanam dan ditemukan | 90% | 95% |
| Token agent dan waktu per kasus | sekitar 80.000, sekitar 50 dtk | sekitar 99.000 (+23%), sekitar 113 dtk |

Perubahan terbesar terlihat pada bukti koreksi dan artefak review. Perlakuan dengan fskill memakai sekitar 23% lebih banyak token dan memerlukan waktu lebih panjang. Grader yang dipelihara penulis dan sampel kecil membatasi kesimpulan untuk workbook lain. Untuk temuan material, tinjau transaksi dan baris yang dirujuk. [Evaluasi, batas bukti, dan contoh biaya API](docs/evidence-and-cost.md)

**Pilot lokal v2.0:** investigasi dan rekonsiliasi baca-saja, dengan preview pada salinan. Pada workbook buatan dua tab dengan 20.000 baris per tab, inventaris bermedian 9,71 detik dan puncak RAM proses preview 145,1 MiB. Penggantian ledger produksi memerlukan izin operator terpisah dan uji format yang akan dipakai. [Detail benchmark](docs/benchmarks.md) · [Panduan operator](docs/produksi.md)

![Hasil evaluasi 12 kasus dengan dan tanpa fskill.](assets/results.svg)

## Yang baru di 2.2.1

- **Balasan yang bisa dibaca sekilas.** Paragraf pertama berisi jawaban, kedua nominal sebelum selisihnya, dan hal yang belum terbukti. Setelah itu bukti beserta barisnya, langkah bernomor, dan catatan singkat. Beberapa temuan ditulis dalam satu daftar bernomor dari yang dampaknya terbesar, dan laporan mendapat tabel angka.
- **Lebih jarang salah curiga transaksi dobel.** Dua transaksi dengan tanggal dan nominal sama tetapi nomor faktur atau bukti berbeda tidak lagi dicurigai tanpa tanda kedua, misalnya mutasi bank yang hanya muncul sekali.
- **Lembar bukti bisa diselesaikan.** Hitungan percobaan yang tidak dipakai di lembar bukti tidak lagi menggagalkan pemeriksaannya.
- **Dibandingkan dengan 2.2.0** (ditambah perbaikan setelahnya) memakai Claude Haiku, sembilan kasus fiksi, satu run per kasus:

| | 2.2.1 | 2.2.0 |
|---|---|---|
| Fakta yang ditanam dan ditemukan | semua | semua |
| Lembar bukti lolos pemeriksaan | **9 dari 9** | 3 dari 9 |
| Rata-rata waktu per kasus | 264 dtk | **231 dtk** |
| Perkiraan biaya per kasus | $0,32 | **$0,29** |

Target bentuk balasan yang kami tetapkan sendiri belum tercapai: sebagian balasan masih menulis lokasi folder atau menyebut pemeriksaannya lolos. Kasusnya rekaan dan ditulis oleh pengelola, dan belum ada akuntan yang menilai balasannya. [Hasil lengkap](evals/RESULTS.md)

## Yang baru di 2.2.0

- **Membaca file besar lebih cepat.** Teks yang tidak mungkin tanggal tidak lagi dicoba diurai sebagai tanggal, `find` pada CSV membaca baris demi baris tanpa memuat seluruh file, dan `--rows 3,445,450-455` membaca beberapa baris dan rentang sekali jalan. Pada data fiksi: inventaris 2 × 5.000 baris 4,7 → 2,0 detik; tiga pencarian CSV 500.000 baris memakai sekitar 29 MiB, bukan 282 MiB.
- **Ringkasan lebih pendek dan cek berkelompok.** `inventory --fields` menampilkan sheet beserta nama kolomnya dalam beberapa baris. `checks/batch.py` menjalankan sampai 32 cek baca-saja yang saling lepas dalam satu proses dan mencatat setiap cek unik sekali.
- **Rencana lebih ketat.** Tugas yang ditambah lewat `plan --edit --add` perlu persetujuan tercatat sebelum dikerjakan, dan `plan --check` hanya menulis "Plan complete." bila semua langkah aktif sudah selesai.
- Claude Haiku pada dua kasus fiksi tetap memenuhi semua aturan wajib dan fakta dengan perubahan ini; pemakaian token dan waktu bergerak berlawanan arah antar kasus, jadi tidak ada klaim penghematan.

## Yang baru di 2.1.0

- **Setiap pekerjaan diakhiri lembar bukti.** Pertanyaan biasa juga mendapatkannya. Bila ada fakta yang belum pasti, agent menanyakannya di balasan yang sama, dengan lembar bukti dan pratinjau koreksi sudah disiapkan. `integrity` memberi catatan bila cek sudah berjalan tetapi lembar bukti belum ditulis.
- **Angka diambil dari cek yang tercatat.** Metode menyebut apa yang harus dilakukan dan alasannya: pratinjau dibuat di balasan yang sama, setiap angka diambil dari cek atau `calc`, dan agent terus bekerja sampai run log, pratinjau, lembar bukti, dan cek integritas lengkap. Claude Haiku pada dua kasus fiksi: 4 dari 4 run lulus; sampel kecil.
- **Dua alur baru, masih kandidat.** Alur satu hasil mengubah folder berisi file CSV dan Excel mentah menjadi satu workbook tinjauan dengan sheet audit dan kontrol, dan alur closing sepanjang bulan melacak sumber dan pekerjaan per entitas. Keduanya baru diuji lokal; uji dengan agent dan akuntan masih menyusul.

## Yang baru di 2.0.0

![Animasi riwayat rilis: 21 rilis dari v0.1.0 pada 29 November sampai v2.0.0 pada 5 Desember 2026, dengan kartu untuk setiap tonggak dan daftar kemampuan yang terus bertambah, diakhiri alur satu hasil sebagai kandidat berikutnya.](assets/demo-versions.gif)

- **Koreksi diterapkan oleh operator.** Agent membuat usulan. Operator memakai instalasi tepercaya, membuat ulang bukti dan pratinjau di folder privat, lalu mengonfirmasi ledger yang dipilih di terminal interaktif. Pisahkan izin filesystem sebelum menerapkan koreksi ke pembukuan produksi.
- **Pemeriksaan Excel membaca sheet yang diminta.** Pemeriksaan seluruh workbook memuat sheet bergantian. Pada workbook delapan tab, memilih satu sheet turun dari 2,127 ke 0,891 detik, dan puncak alokasi Python turun dari 15,93 ke 2,67 MiB.
- **Mesin cek lebih modular.** Perintah tetap `fcheck.py`, sementara pembaca sumber, siklus rencana, dan inspeksi formula/VBA berada di modul masing-masing. Pemeriksaan integritas mengecualikan folder output khusus di dalam sumber.

[Riwayat versi](docs/riwayat-versi.md) · [Grafik](docs/grafik.md) · [Panduan upgrade dan operator](docs/produksi.md) · [Benchmark dan audit evaluasi](docs/benchmarks.md) · [Catatan perubahan](CHANGELOG.md) · [Unduhan rilis](https://github.com/redsandr/fskill/releases)

## Kapan memakai fskill

Pakai fskill ketika selisih perlu jejak baris, lembar bukti, atau jurnal koreksi yang teruji. Untuk menata ekspor berulang, gunakan query tersimpan. Untuk menyusun workbook, gunakan skill spreadsheet. Untuk close lintas ERP dan pelaporan, bandingkan cakupan plugin finance. [Perbandingan alur kerja](docs/alternatives.md)

Supaya scope hemat, beri satu tujuan keputusan, periode, sheet, dan kunci pencocokan. Minta detail disimpan di folder hasil dan hanya pengecualian utama dibawa ke chat. [Panduan hemat token dan contoh prompt](docs/usage-efficient.md)

## Tetap terbaru

| Cara pasang | Cek versi | Perbarui |
|---|---|---|
| `tools/install.py` | `python tools/install.py --check` | `python tools/install.py update` (menjalankan `git pull`, lalu memperbarui semua pemasangan) |
| `npx skills add` | `npx skills ls -g` | `npx skills update -g` |
| Zip yang diunggah (ChatGPT, aplikasi Claude) | Versi di kartu deskripsi skill | Unduh `fskill-<versi>.zip` dari [Releases](https://github.com/redsandr/fskill/releases), hapus skill lama, unggah yang baru |

Supaya dapat email setiap ada versi baru, buka [repositori](https://github.com/redsandr/fskill), klik **Watch**, pilih **Custom**, lalu centang **Releases**. Mulai ulang agent setelah memperbarui.

Di Claude Code, `python tools/install.py claude-code --update-hook` juga menambahkan pengecekan saat sesi dimulai yang menampilkan satu baris jika ada rilis yang lebih baru.

## Istilah yang dipakai

| Istilah | Artinya |
|---|---|
| Skill | Folder berisi instruksi dan skrip yang dimuat agent AI ketika permintaanmu cocok. |
| Lembar bukti | Berkas berisi file yang dibaca, pemeriksaan yang dijalankan, temuan, dan pertanyaan yang masih terbuka, supaya peninjau bisa mengikuti pekerjaannya. |
| Pratinjau dan kode persetujuan | Salinan buku besarmu dengan koreksi yang diusulkan, dan kode yang menunjuk tepat pratinjau itu. Koreksi baru diterapkan setelah kamu menyetujuinya. |
| Askboss | Mode yang kamu minta dengan `fskill askboss: …`. Agent membaca file dan memberimu daftar tugas untuk diubah dan disetujui; hanya tugas yang disetujui yang dijalankan. |
| `fskill-output/` | Folder di samping datamu tempat hasil, pratinjau, rencana, dan log disimpan. File aslimu tidak diedit. |

## Arsitektur

<details>
<summary>Lihat bagian di balik alur kerja</summary>

Skill memberi tahu agent kapan metode dipakai. Skrip menjalankan pemeriksaan, sementara folder hasil menyimpan temuan dan pratinjau untuk ditinjau kembali. Pembatasan aplikasi pada diagram merujuk pada pengaturan opsional Claude Code.

![Hubungan antara skill, metode, skrip pemeriksaan, folder hasil, dan pengaturan aplikasi.](assets/architecture.svg)

[Baca panduan arsitektur](docs/cara-kerja.md#arsitektur).

</details>

## Dokumentasi

- **Tutorial:** [Coba dalam 5 menit](#coba-dalam-5-menit) dan [14 contoh](examples/README.md)
- **Cara melakukan:** [Pemasangan, daftar aplikasi, dan pemecahan masalah](docs/pemasangan.md) · [Tetap terbaru](#tetap-terbaru)
- **Referensi:** [Perintah pemeriksaan dan padanannya di Excel](skills/fskill/checks/README.md) · [Referensi standar akuntansi](skills/fskill/references/standards.md)
- **Penjelasan:** [Alur kerja, pengaman, dan arsitektur](docs/cara-kerja.md) · [Catatan keamanan](SECURITY.md) · [Log evaluasi](evals/RESULTS.md) · [Grafik semua hasil terukur](docs/grafik.md)
- **Proyek:** [Riwayat versi](docs/riwayat-versi.md) · [Catatan perubahan](CHANGELOG.md) · [Kontribusi](CONTRIBUTING.md) · [Lisensi MIT](LICENSE)
