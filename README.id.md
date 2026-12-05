![fskill. Cek sumber dan tunjukkan dari mana angkanya berasal.](assets/banner.svg)

# fskill

**Temukan di mana angka di pembukuan Excel atau CSV-mu bermasalah, dan lihat baris sumber di balik setiap jawaban.**

fskill adalah skill untuk agent AI seperti Claude Code, Codex, dan ChatGPT. Berikan buku besar, mutasi bank, atau workbook, lalu bertanya dengan bahasa sehari-hari. Kamu mendapat jawaban singkat, baris sumbernya, koreksi yang sudah diuji agent terhadap buku besar, dan lembar bukti yang bisa diperiksa peninjau. Secara rancangan, agent tidak mengubah apa pun di file-mu sebelum kamu menyetujui pratinjau koreksinya.

[Coba showcase interaktif](https://fskill-umber.vercel.app/) · [Lihat cara kerjanya](#lihat-cara-kerjanya) · [Coba dalam 5 menit](#coba-dalam-5-menit) · [Bukti](#bukti) · [Panduan pemasangan](docs/pemasangan.md) · [English](README.md)

## Untuk siapa

**Cocok untuk** staf keuangan dan akuntansi, serta orang yang meninjau pekerjaan mereka, saat pertanyaannya "kenapa saldo ini minus?", "kenapa dua laporan ini berbeda?", atau "tim sudah bisa pindah ke workbook baru belum?". fskill membaca file Excel (`.xlsx`, `.xlsm`) dan CSV.

**Tidak untuk** bantuan coding umum, nasihat investasi pribadi, atau pelaporan pajak. Kalau sebuah transaksi mungkin berpajak, fskill menyebut pajaknya dan mengarahkanmu ke konsultan; fskill tidak pernah memutuskannya.

## Kenapa dipakai

- **Setiap angka ada sumbernya.** Jawaban menyebut file, sheet, dan baris, atau pemeriksaan yang menghasilkannya. Angka yang tidak bisa ditelusuri dilaporkan sebagai belum diketahui.
- **Koreksi diuji sebelum kamu melihatnya.** Agent mengusulkan jurnal baru bertanggal, mengujinya terhadap buku besar, dan menunjukkan saldo sebelum dan sesudah. Agent tidak mengedit entri yang sudah terposting.
- **Kendali tetap di tanganmu.** Tidak ada yang diterapkan sebelum kamu menyetujui pratinjau, dan file asli dicadangkan lebih dulu. Untuk pekerjaan luas, **Askboss** memberimu daftar tugas untuk diubah dan disetujui sebelum ada pekerjaan yang dimulai.
- **Orang lain bisa meninjaunya.** Lembar bukti berisi daftar file, pemeriksaan, temuan, dan hal yang masih perlu dikonfirmasi.

## Lihat cara kerjanya

Demo memakai workbook yang dibuat dari masalah keuangan nyata, dengan semua nama dan angka diganti. Teks di layar berbahasa Indonesia. Semua bisa dirender ulang dengan `python tools/demos/render_all.py`.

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

### Membatasi isi workbook yang masuk ke chat

Sheet penjualan harian berisi 180 baris. fskill menampilkan ringkasan tiap sheet, melaporkan lima total yang cocok dan satu selisih, lalu membuka baris sumber yang menjelaskan selisih itu. Meter **16% ke 20%** menggambarkan sisa ruang konteks dalam simulasi. Untuk pemakaian yang diukur, lihat [bukti](#bukti).

![Saat semua baris masuk ke chat, meter simulasi turun ke 16%. Dengan ringkasan per sheet dan satu baris sumber, sisa ruang konteks 20%.](assets/demo-context.gif)

[Coba dengan workbook yang sama](#coba-dalam-5-menit).

## Dari mana kasus ujinya

Ke-14 contoh workbook dan kasus evaluasi dibuat dari pekerjaan keuangan nyata. Struktur file aslinya (sheet, kolom, urutan baris) dipertahankan, dan semua nama serta angka diganti, sehingga tidak ada data perusahaan yang keluar. Dengan begitu masalahnya tetap realistis dan datanya aman dibagikan.

Salah satu pekerjaan nyata di baliknya adalah workbook akuntansi produksi dengan puluhan tab dan ratusan ribu rumus. Workbook itu dicocokkan dengan referensinya sel demi sel sampai setiap selisih punya sebab yang tercatat, lalu dijalankan melalui lebih dari seribu laporan berturut-turut tanpa galat. Demo "pindah ke file Excel baru" di atas mengikuti pola yang sama dalam skala kecil.

## Cara kerja

Agent memeriksa file dan periode yang tersedia, mencocokkan angka, lalu menelusuri selisih sampai ke baris sumber. Untuk pekerjaan besar, agent menyimpan rencana dan mencatat rujukan bukti untuk langkah yang selesai. Hasil, pratinjau, dan rencana masuk ke `fskill-output/` di samping data.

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

Pada 12 kasus dengan Claude Haiku, satu run per kasus dengan dan tanpa fskill, permintaan dan data sama:

| | Chat AI biasa | Dengan fskill |
|---|---|---|
| Koreksi diuji terhadap buku besar sebelum ditampilkan | 0 dari 5 | **5 dari 5** |
| Lembar bukti dengan setiap angka tertelusur ke sumber | 0 dari 12 | **12 dari 12** |
| Mengusulkan mengedit entri terposting, bukan jurnal baru | 2 kasus | **0** |
| Ringkasan gaji untuk grup chat | nama lengkap dan gaji di 2 dari 2 | **hanya total dan jumlah** |
| Penyebab yang ditanam dan ditemukan | 90% | 95% |
| Token agent dan waktu per kasus | sekitar 80.000, sekitar 50 dtk | sekitar 99.000 (+23%), sekitar 113 dtk |

Menemukan penyebab sudah dikerjakan dengan baik oleh chat AI yang bagus; fskill menambahkan bukti di sekelilingnya, dengan tambahan sekitar seperempat token. Kasus dinilai dengan kunci jawaban, dan pemeriksa buta dikalibrasi oleh praktisi keuangan yang menilai sepuluh jawaban secara terpisah (mereka sepakat pada 51 dari 60 nilai). Setiap putaran uji mengubah metode; [log evaluasi](evals/RESULTS.md) menjelaskan apa yang dipelajari tiap putaran dan menyebut batasnya: satu model per putaran, satu run per kasus, dan penilai yang ditulis pembuat skill. Lebih dari 140 tes otomatis dan pemeriksaan data privat dijalankan sebelum setiap commit.

![Hasil evaluasi 12 kasus dengan dan tanpa fskill.](assets/results.svg)

## Yang baru di 1.4.0

- **Persetujuan sebelum koreksi dihitung.** Jurnal usulan harus datang bersama pratinjau dan kode persetujuan yang diperiksa pengguna. Lembar bukti ditolak tanpa keduanya.
- **Satu folder keluaran.** `--out` menulis semua keluaran pemeriksaan ke satu folder pilihan Anda, dan agen meneruskannya ke setiap perintah yang menulis keluaran.
- **Diukur.** Dengan masukan CSV saja pada kasus Maret, Haiku lulus semua aturan keras di 10 dari 10 run (naik dari 8 dan 9 dari 10 sebelum perubahan ini). Sonnet lulus 8 dari 10 dengan teks yang sama.

## Yang baru di 1.3.2

- **Aturan tulis yang jelas.** `preflight`, perintah pertama yang dijalankan setiap kali, menyatakan di mana keluaran ditulis: `fskill-output/` di dalam folder data, dan tidak di tempat lain. Berkas sumber tetap tidak berubah.
- **Diukur terhadap dua model.** Dari 77 run skill yang sudah dinilai pada kasus uji, Haiku lulus semua aturan keras di 88% run dan menemukan setiap fakta; Opus lulus di semua 8 run-nya dan menemukan setiap fakta, dengan biaya sekitar 35 sampai 40 kali lebih mahal per run.

## Yang baru di 1.3.1

- **Usulan tidak ditahan.** Kalau ada fakta yang belum lengkap, agen tetap menulis dan membuktikan jurnal koreksinya, meminta kebijakan, dan menunggu persetujuan kamu sebelum menerapkan apa pun.
- **Pemberitahuan update.** `fcheck.py update-check` memberi tahu kamu sekali sehari jika ada rilis yang lebih baru. Di Claude Code, `python tools/install.py claude-code --update-hook` membuat pengecekan itu jalan di awal setiap sesi.

## Yang baru di 1.3.0

- **Jawaban yang paham sekali baca.** Hasil di depan, paling banyak satu pertanyaan, dan tanpa nama perintah.
- **Satu pertanyaan sebelum file kamu diubah.** Agen bertanya sekali: langsung ke file asli, atau pratinjau dulu; bawaannya pratinjau. Revisi mengubah pratinjau yang sama, dan hasil berakhir di satu file final.
- **Persetujuan Askboss lebih ketat.** Persetujuan terikat ke tugas yang persis, tugas baru selesai bila ada bukti untuk periode dan cakupannya sendiri, dan pekerjaan file rutin tidak pernah lewat daftar to-do.
- **Workbook yang sedang terbuka di Excel** tidak lagi menghentikan pemeriksaan pertama dengan galat Python; kamu diminta menutup filenya.

Versi sebelumnya dan rinciannya: [Changelog](CHANGELOG.md#130-2026-12-03) · [Rilis dan zip pemasangan](https://github.com/redsandr/fskill/releases/tag/v1.3.0). Kalau kamu masih memegang pratinjau koreksi dari versi lama, buat ulang dan setujui pratinjau yang baru sebelum menerapkan koreksi.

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
- **Penjelasan:** [Alur kerja, pengaman, dan arsitektur](docs/cara-kerja.md) · [Catatan keamanan](SECURITY.md) · [Log evaluasi](evals/RESULTS.md)
- **Proyek:** [Catatan perubahan](CHANGELOG.md) · [Kontribusi](CONTRIBUTING.md) · [Lisensi MIT](LICENSE)
