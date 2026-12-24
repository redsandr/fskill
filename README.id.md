![fskill. Cek sumber dan tunjukkan dari mana angkanya berasal.](assets/banner.svg)

# fskill

**Temukan di mana angka di pembukuan Excel atau CSV-mu bermasalah, dan lihat baris sumber di balik setiap jawaban.**

![Kegunaan fskill dan cara memakainya: enam jenis pertanyaan keuangan, satu perintah pemasangan, pertanyaan dengan bahasa sendiri, lalu jawaban beserta barisnya, perbaikan yang diuji di salinan, dan lembar bukti.](assets/demo-start.gif)

fskill adalah skill untuk agent AI seperti Claude Code, Codex, dan ChatGPT. Berikan buku besar, mutasi bank, atau workbook, lalu bertanya dengan bahasa sehari-hari. Kamu mendapat jawaban singkat, baris sumber, koreksi yang diuji di salinan, dan lembar bukti.

[Coba showcase interaktif](https://fskill-umber.vercel.app/) · [Coba dalam 5 menit](#coba-dalam-5-menit) · [Lihat cara kerjanya](#lihat-cara-kerjanya) · [Bukti](#bukti) · [Panduan pemasangan](docs/pemasangan.md) · [English](README.md)

## Untuk siapa

**Cocok untuk** staf keuangan dan akuntansi, serta orang yang meninjau pekerjaan mereka. Contoh pertanyaannya: "kenapa saldo ini minus?", "kenapa dua laporan ini berbeda?", "tim sudah bisa pindah ke workbook baru belum?". fskill membaca file Excel (`.xlsx`, `.xlsm`) dan CSV.

**Tidak untuk** coding umum, nasihat investasi pribadi, atau pelaporan pajak. Kalau sebuah transaksi mungkin berpajak, fskill menyebut pajaknya dan mengarahkanmu ke konsultan.

## Kenapa dipakai

- **Angka bisa dilacak ke sumbernya.** Jawaban menyebut file, sheet, dan baris, atau pemeriksaan yang menghasilkan angkanya. Yang tidak bisa ditelusuri dilaporkan sebagai belum diketahui.
- **Koreksi diuji lebih dulu.** Agent mengusulkan jurnal baru dan menunjukkan saldo sebelum dan sesudahnya. Entri yang sudah terposting tidak diedit.
- **Kendali tetap di tanganmu.** Kamu menyetujui pratinjau, lalu operator menerapkannya dari terminal terpisah setelah ada cadangan.
- **Orang lain bisa meninjaunya.** Lembar bukti berisi daftar file, pemeriksaan, temuan, dan hal yang masih terbuka.

## Coba dalam 5 menit

**1. Pasang.** Kamu perlu Python 3.10 atau lebih baru. Untuk Claude Code, ganti `codex` dengan `claude-code`. Untuk ChatGPT dan aplikasi lain, buka [panduan pemasangan](docs/pemasangan.md).

```bash
git clone https://github.com/redsandr/fskill.git
cd fskill
python tools/install.py codex
python -m pip install openpyxl
```

Atau, kalau ada Node.js, pasang skill-nya saja: `npx skills add redsandr/fskill -g`

**2. Buat file contoh.** Jalankan dari folder repo yang baru diunduh.

```bash
python examples/make_example.py migrasi ./fskill-example
```

**3. Tanyakan ke agent.** Mulai ulang agent, arahkan ke `fskill-example/migrasi`, lalu tanya: “Pakai fskill untuk bandingkan rekap penjualan lama dan baru. Selisihnya di mana, dan staf sudah bisa pindah belum?”

Ada [14 contoh beserta kunci jawabannya](examples/README.md). Kalau mau mulai dari daftar tugas, ketik `fskill askboss: tim mau pindah ke file baru bulan depan`.

## Lihat cara kerjanya

Setiap demo membawa satu masalah keuangan dari pertanyaan sampai hasilnya, sekitar 20 detik. Teks di layar berbahasa Inggris.

### Mencari penyebab selisih bank

![Bank menunjukkan Rp182.345.000 dan buku besar Rp185.000.000. fskill menemukan transfer yang tercatat dua kali dan biaya bank yang belum dicatat, menguji perbaikannya di salinan sampai selisihnya nol, lalu menunggu. Buku besar baru berubah setelah disetujui dan diterapkan oleh orang.](assets/demo-hero.gif)

### Dapat jawaban sebelum rapat

![Pertanyaan yang sama mendapat saran umum dari chat AI biasa. fskill menjawab bahwa penjualan Mei terlalu tinggi Rp5.760.000 dan menunjukkan jurnal JU-0302 dan JU-0303.](assets/demo-meeting.gif)

### Askboss: daftar tugas sebelum ada pekerjaan

Kamu mengubah dan menyetujui daftarnya dulu. Hanya tugas yang disetujui yang dijalankan. [Cara kerja Askboss](docs/cara-kerja.md#askboss-daftar-tugas-disetujui-dulu)

![Permintaan menjadi draf daftar tugas. Pengguna menghapus satu tugas, menambah satu, dan menyetujui; hanya tugas yang disetujui yang dicentang.](assets/demo-askboss.gif)

### Menelusuri bukti kas kecil

![Setiap bukti dicocokkan dengan buku besar. KK-017 tidak ada di sana, jadi fskill membuat jurnalnya, mengujinya di salinan, dan menunggu persetujuan.](assets/demo.gif)

### Pindah ke file Excel baru

![Enam total bulanan dibandingkan antara workbook lama dan baru. Lima cocok. fskill menemukan penjualan yang hilang di baris 90, keenamnya cocok di salinan, dan tim memutuskan pindah.](assets/demo-terminal-migration.gif)

### Chat tetap ringkas, bukti tetap lengkap

![Sebelum 1.2.0, 400 selisih memasukkan 24.165 karakter ke chat. Sekarang ringkasannya 1.438 karakter, dan ke-400 selisih tetap ada di log.](assets/demo-context.gif)

## Cara kerja

Agent memeriksa file dan periode yang tersedia, mencocokkan angka, lalu menelusuri setiap selisih sampai ke baris sumbernya.

![Alur dari pertanyaan awal dan pemeriksaan sumber sampai pratinjau, persetujuan, dan lembar bukti.](assets/flow.svg)

Metode menentukan kapan agent meminta persetujuan, skrip memeriksa angka, dan pengaturan opsional Claude Code menambah pembatasan. Aplikasi lain mengikuti izinnya sendiri. [Catatan keamanan](SECURITY.md)

![Tiga lapis pengaman: metode kerja, skrip pemeriksaan, dan pengaturan aplikasi opsional.](assets/layers.svg)

Contoh dan kasus uji mempertahankan struktur file keuangan nyata, dengan semua nama dan angka diganti. Salah satunya mengikuti workbook produksi dengan ratusan ribu rumus, yang dicocokkan dengan referensinya sampai setiap selisih punya sebab yang tercatat.

## Bukti

Semua kasus di bawah ini rekaan dan dijalankan dengan Claude Haiku. Belum ada akuntan yang menilai jawabannya, jadi periksa baris yang dirujuk sebelum mengandalkan temuan yang material.

### Dibanding chat AI biasa

fskill versi awal, 12 kasus, masing-masing satu kali:

| | Chat AI biasa | Dengan fskill |
|---|---|---|
| Koreksi diuji dulu terhadap buku besar | 0 dari 5 | **5 dari 5** |
| Lembar bukti lolos pemeriksaan saat itu | 0 dari 12 | **12 dari 12** |
| Penyebab yang ditanam dan ditemukan | 90% | 95% |
| Token dan waktu per kasus | **sekitar 80.000, 50 dtk** | sekitar 99.000, 113 dtk |

![Hasil evaluasi 12 kasus dengan dan tanpa fskill.](assets/results.svg)

[Evaluasi, batas, dan biaya](docs/evidence-and-cost.md)

### Dibanding skill keuangan lain

22 kasus yang sama untuk setiap skill, satu jawaban per kasus, 24 Desember 2026:

| | fskill 2.2.0 | Plugin finance Anthropic | `month-end-close` |
|---|---|---|---|
| Masalah yang ditemukan | 60 dari 62 | 59 dari 62 | 61 dari 62 |
| Temuan palsu | 0 | 0 | 0 |
| Rata-rata waktu per kasus | 126 dtk | **52 dtk** | 60 dtk |
| Perkiraan biaya, 22 kasus | $1,98 | $0,63 | **$0,59** |
| Dipilih terbaik oleh satu pembaca, nama disembunyikan | 5 | 9 | 8 |

**fskill tidak lebih teliti, butuh waktu lebih dari dua kali lipat, dan biayanya sekitar tiga kali lipat.** Lembar bukti dan pratinjaunya tidak ikut dibandingkan, dan 2.2.1 belum dibandingkan dengan kedua skill ini. [Hasil lengkap](evals/RESULTS.md#twenty-two-cases-against-two-other-finance-skills-blind-choice-24-december-2026) · [Kapan alat lain lebih cocok](docs/alternatives.md)

## Batas yang diketahui

- **Buku besar yang diakhiri baris jumlah** (`Jumlah`, `Total`) terhitung dua kali saat koreksi diuji, dan pratinjaunya gagal kalau jumlah itu berupa rumus. Sampai ini diperbaiki, pakai salinan tanpa baris jumlah. [Rinciannya](docs/produksi.md#batas-yang-diketahui-buku-besar-yang-diakhiri-baris-jumlah)

## Yang baru di 2.2.1

- **Balasan bisa dibaca sekilas:** jawaban dan hal yang belum terbukti ada di awal, lalu bukti dan langkah bernomor.
- **Lebih jarang salah curiga transaksi dobel:** tanggal dan nominal yang sama saja tidak lagi cukup.
- **Lembar bukti bisa diselesaikan:** pada sembilan kasus, 9 dari 9 lolos pemeriksaan, dibanding 3 dari 9 di 2.2.0, dengan waktu sekitar 14% lebih lama dan biaya 11% lebih tinggi. Sebagian balasan belum memenuhi target bentuk kami sendiri. [Hasil semua uji, termasuk yang sesudahnya](evals/RESULTS.md)

![Yang ditambahkan tiap kelompok rilis, dari 0.1 pada 29 November sampai 2.2.1 pada 25 Desember 2026.](assets/demo-versions.gif)

[Versi sebelumnya](docs/riwayat-versi.md) · [Catatan perubahan](CHANGELOG.md) · [Unduhan](https://github.com/redsandr/fskill/releases)

## Masih percobaan

Dua alur untuk pekerjaan yang lebih besar baru diuji lokal. [Status](docs/workflow-rollout.md)

- **[Satu workbook dari folder berisi file mentah](docs/alur-satu-hasil.md)**, dengan jejak audit dan kontrol angka di dalamnya.
- **[Closing yang berjalan sepanjang bulan](docs/closing-sepanjang-bulan.md)**, dengan sumber dan pekerjaan terbuka per entitas.

## Tetap terbaru

- **Dipasang dengan `tools/install.py`:** `python tools/install.py update`
- **Dipasang dengan `npx skills`:** `npx skills update -g`
- **Diunggah sebagai zip:** hapus skill lama, lalu unggah yang baru dari [Releases](https://github.com/redsandr/fskill/releases)

Mulai ulang agent sesudahnya. [Cek versi dan dapatkan pemberitahuan](docs/pemasangan.md#pemberitahuan-update)

<details>
<summary><b>Istilah yang dipakai</b></summary>

| Istilah | Artinya |
|---|---|
| Skill | Instruksi dan skrip yang dimuat agent AI ketika permintaanmu cocok. |
| Lembar bukti | File yang dibaca, pemeriksaan, temuan, dan hal yang masih terbuka, dalam satu berkas untuk peninjau. |
| Pratinjau dan kode persetujuan | Salinan buku besarmu dengan koreksi yang diusulkan, dan kode untuk tepat salinan itu. |
| Askboss | Mode yang memberimu daftar tugas untuk diubah dan disetujui sebelum ada pekerjaan. |
| `fskill-output/` | Folder di samping datamu untuk hasil, pratinjau, dan log. |

</details>

<details>
<summary><b>Arsitektur</b></summary>

![Hubungan antara skill, metode, skrip pemeriksaan, folder hasil, dan pengaturan aplikasi.](assets/architecture.svg)

[Baca panduan arsitektur](docs/cara-kerja.md#arsitektur).

</details>

## Dokumentasi

- **Memakai:** [Pemasangan](docs/pemasangan.md) · [Contoh](examples/README.md) · [Prompt hemat token](docs/usage-efficient.md) · [Panduan operator](docs/produksi.md)
- **Mencari rujukan:** [Perintah pemeriksaan](skills/fskill/checks/README.md) · [Standar akuntansi](skills/fskill/references/standards.md) · [Cara kerja](docs/cara-kerja.md)
- **Menilai:** [Hasil uji](evals/RESULTS.md) · [Grafik](docs/grafik.md) · [Kecepatan dan memori](docs/benchmarks.md) · [Keamanan](SECURITY.md)
- **Ikut serta:** [Kontribusi](CONTRIBUTING.md) · [Lisensi MIT](LICENSE)
