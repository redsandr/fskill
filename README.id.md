![fskill. Cek sumber dan tunjukkan dari mana angkanya berasal.](assets/banner.svg)

# fskill

**Cek pembukuan Excel atau CSV dengan agent AI, lalu lihat dari mana angkanya berasal.**

Pakai fskill saat saldo terlihat janggal, dua laporan berbeda, atau timmu mau pindah ke workbook baru. Berikan file dan ajukan pertanyaan dengan bahasa sehari-hari. Kamu mendapat jawaban singkat, baris sumber yang bisa diperiksa, dan lembar bukti yang bisa dibagikan ke peninjau atau atasan.

[Yang baru](#yang-baru) · [Lihat demo](#demo) · [Coba dengan data contoh](#mulai-cepat) · [Hasil uji](#hasil-uji) · [Panduan pemasangan](docs/pemasangan.md) · [English](README.md)

## Yang baru

Di **1.2.0**, pemeriksaan memberi tahu bila tidak ada yang dibaca: sumber yang hanya berisi header atau filter yang tidak meloloskan baris kini tertulis NOTHING TESTED dan keluar dengan kode 1. Hasil besar disimpan utuh di `fskill-output/run-detail/` sementara layar menampilkan 20 baris pertama, rekonsiliasi membandingkan kunci gabungan secara tepat, edit rencana disimpan sekaligus, dan installer tidak akan menimpa sumbernya sendiri. Di **1.1.1**, Askboss tetap berpegang pada daftar itu walaupun kamu minta langsung dibereskan, hanya menganggap "setuju" yang jelas sebagai persetujuan, dan mencatat edit serta persetujuanmu di rencana. Di **1.1.0**, setelah membaca file Askboss mulai menyerahkan draf daftar tugas, bukan langsung bekerja atau bertanya berkali-kali. Ubah, hapus, atau tambah tugas dengan bahasamu sendiri, lalu setujui; hanya tugas yang disetujui yang dijalankan. Di **1.0.0**, Askboss mempertahankan cakupan yang disepakati saat periode tutup buku berubah, dan pemeriksaan rekonsiliasi mulai menandai nominal yang gagal dibaca.

Setiap pratinjau koreksi kini punya kode persetujuan sendiri. Kalau masih memegang pratinjau dari versi lama, buat ulang dan setujui pratinjau yang baru sebelum menerapkan koreksi. [Changelog](CHANGELOG.md#120-2026-12-02) · [Rilis dan zip pemasangan](https://github.com/redsandr/fskill/releases/tag/v1.2.0)

## Yang kamu dapat

- **Temuan yang bisa diperiksa.** Lihat file, sheet, atau baris sumber di balik jawabannya.
- **Pratinjau jika perlu koreksi.** Agent menunjukkan usulan jurnal dan dampaknya pada saldo. Dalam alur koreksi fskill, agent meminta kamu menyetujui pratinjaunya sebelum menerapkan koreksi.
- **Lembar bukti.** Isinya daftar file, pemeriksaan, temuan, dan hal yang masih perlu dikonfirmasi supaya orang lain bisa meninjau hasilnya.
- **Askboss untuk target luas.** Ketik `fskill askboss: …` dan agent membaca file, lalu memberimu daftar tugas untuk diubah dan disetujui sebelum ada pekerjaan yang dimulai. [Cara kerja](docs/cara-kerja.md#askboss-daftar-tugas-disetujui-dulu).

## Demo

Kelima demo memakai data fiktif. Semua bisa dirender ulang dengan `python tools/demos/render_all.py`.

### Askboss: tanya dulu sebelum mengubah

“Bantu persiapkan tutup buku November.” Tanpa Askboss, setiap rekomendasi AI di-OK-kan, file membengkak jadi 14 sheet dan 2.300 rumus, dan pemiliknya tidak lagi paham filenya sendiri. Dengan Askboss, agent membaca file dulu lalu menyerahkan draf daftar tugas; belum ada yang dikerjakan. Pengguna menghapus satu tugas, menambah cek kas kecil, dan menyerahkan pajak ke konsultan, lalu menyetujui. Hanya tugas yang disetujui yang dijalankan, satu per satu, dan file Excel tetap belum diubah.

![Dua babak: tanpa Askboss file Excel jadi padat dan membingungkan; dengan Askboss agent menyerahkan daftar tugas, pengguna mengedit dan menyetujuinya, dan hanya tugas yang disetujui yang dijalankan sementara file tetap belum diubah.](assets/demo-askboss.gif)

### Menelusuri bukti kas kecil

Bukti KK-017 senilai Rp250.000 ada di baris 18 log kas kecil dan belum masuk buku besar. Lihat bagaimana fskill menelusuri selisihnya, menguji usulan jurnal, lalu menunggu persetujuan.

![Agent menelusuri bukti kas kecil yang hilang, menguji jurnal koreksi, dan menunggu persetujuan.](assets/demo.gif)

### Menyiapkan bahan rapat

“Tolong beresin file Excel ini, sebentar lagi ada rapat.” Demo membandingkan saran umum dari chat AI biasa dengan fskill, yang mencocokkan buku besar dan rekap kasir lalu menunjuk penjualan 14 Mei yang tercatat dua kali beserta kedua jurnalnya. Usulan pembalikan menunggu persetujuan.

![Spreadsheet menyorot dua baris penjualan yang sama. Chat AI biasa memberi saran umum, sedangkan terminal fskill menunjuk jurnal JU-0302 dan JU-0303 senilai Rp5.760.000 dan menunggu persetujuan.](assets/demo-meeting.gif)

### Membatasi isi workbook yang masuk ke chat

Sheet penjualan harian berisi 180 baris. fskill menampilkan ringkasan tiap sheet, melaporkan lima total yang cocok dan satu selisih, lalu membuka baris sumber yang menjelaskan selisih itu. Meter **16% ke 20%** menggambarkan sisa ruang konteks dalam simulasi. Untuk pemakaian yang diukur, lihat [hasil uji](#hasil-uji).

![Saat semua baris masuk ke chat, meter simulasi turun ke 16%. Dengan ringkasan per sheet dan satu baris sumber, sisa ruang konteks 20%.](assets/demo-context.gif)

### Pindah ke file Excel baru

“File Excel lama berat. Bisa bantu tim pindah ke file baru tanpa bikin angka laporan berubah?” fskill mengusulkan ukuran selesai dan memecah pekerjaan jadi beberapa tugas. Setelah staf setuju dengan rencananya, agent menemukan penjualan 14 Februari senilai Rp4.330.500 yang belum masuk. Pratinjau hasil perbaikan cocok untuk keenam total per bulan dan cabang. Di akhir contoh, staf mencatat keputusan untuk pindah.

![Dalam satu tampilan terminal, rencana bergerak dari persetujuan ke pemeriksaan, uji ulang, dan keputusan staf untuk pindah.](assets/demo-terminal-migration.gif)

[Coba dengan file fiktif yang sama](#mulai-cepat).

## Cara kerja

Agent memeriksa file dan periode yang tersedia, mencocokkan angka, lalu menelusuri selisih sampai ke baris sumber. Untuk pekerjaan besar, agent menyimpan rencana dan mencatat rujukan bukti untuk langkah yang selesai. Hasil, pratinjau, dan rencana masuk ke `fskill-output/` di samping data. Untuk target luas yang keputusannya belum jelas, minta Askboss: agent memberimu daftar tugas untuk diedit dan disetujui, lalu hanya menjalankan tugas yang disetujui. [Cara kerja Askboss](docs/cara-kerja.md#askboss-daftar-tugas-disetujui-dulu).

![Alur dari pertanyaan awal dan pemeriksaan sumber sampai pratinjau, persetujuan, dan lembar bukti.](assets/flow.svg)

**Dari mana pengamannya?** Metode menentukan kapan agent perlu meminta persetujuan. Skrip memeriksa angka dan usulan perubahan. Pengaturan opsional di Claude Code menambah pembatasan pada tingkat aplikasi. Penanganan file di aplikasi lain mengikuti pengaturan izinnya. [Baca catatan keamanan](SECURITY.md).

![Tiga lapis pengaman: metode kerja, skrip pemeriksaan, dan pengaturan aplikasi opsional.](assets/layers.svg)

## Mulai cepat

**1. Pasang untuk agent-mu.** Untuk Codex, jalankan perintah di bawah dengan Python 3.10 atau lebih baru. Untuk Claude Code, ganti `codex` dengan `claude-code`. Untuk ChatGPT dan aplikasi lain, buka [panduan pemasangan](docs/pemasangan.md).

```bash
git clone https://github.com/redsandr/fskill.git
cd fskill
python tools/install.py codex
python -m pip install openpyxl
```

Atau, kalau ada Node.js, cukup satu baris: `npx skills add redsandr/fskill -g`. Perintah ini hanya memasang skill-nya dan menanyakan ke agent mana skill dipasang.

**2. Buat file Excel fiktif.** Jalankan perintah ini dari folder repo yang baru diunduh.

```bash
python examples/make_example.py migrasi ./fskill-example
```

**3. Tanyakan ke agent.** Buka atau mulai ulang agent, arahkan ke `fskill-example/migrasi`, lalu tempel pertanyaan yang muncul. Kamu juga bisa tanya, “Pakai fskill untuk bandingkan rekap penjualan lama dan baru. Selisihnya di mana, dan staf sudah bisa pindah belum?”

Ganti `migrasi` dengan `kas` untuk kasus kas kecil, `mei` untuk demo bahan rapat, atau `rekap-rusak` untuk rekonsiliasi dengan data yang belum lengkap. Lihat [14 contoh fiktif dan kunci jawabannya](examples/README.md).

**Coba Askboss.** Di folder `fskill-example/migrasi` yang sama, ketik `fskill askboss: tim mau pindah ke file baru bulan depan`. Agent menampilkan daftar tugas; balas dengan perubahan, misalnya "hapus 5, tambah cek per cabang", lalu setujui.

## Tetap terbaru

| Cara pasang | Cek versi | Perbarui |
|---|---|---|
| `tools/install.py` | `python tools/install.py --check` | `python tools/install.py update` (menjalankan `git pull`, lalu memperbarui semua pemasangan) |
| `npx skills add` | `npx skills ls -g` | `npx skills update -g` |
| Zip yang diunggah (ChatGPT, aplikasi Claude) | Versi di kartu deskripsi skill | Unduh `fskill-<versi>.zip` dari [Releases](https://github.com/redsandr/fskill/releases), hapus skill lama, unggah yang baru |

Supaya dapat email setiap ada versi baru, buka [repositori](https://github.com/redsandr/fskill), klik **Watch**, pilih **Custom**, lalu centang **Releases**. Isi perubahannya ada di [changelog](CHANGELOG.md). Mulai ulang agent setelah memperbarui.

## Hasil uji

Dalam perbandingan 12 kasus fiktif pada Claude Haiku, fskill menguji kelima usulan koreksi terhadap buku besar dan membuat lembar bukti untuk semua kasus. Penggunaan token total sekitar 23% lebih tinggi dalam perbandingan tersebut. Catatan evaluasi juga memuat uji awal Askboss dengan Codex beserta batas pengukurannya. [Catatan evaluasi](evals/RESULTS.md)

![Hasil evaluasi 12 kasus fiktif dengan dan tanpa fskill.](assets/results.svg)

## Arsitektur

<details>
<summary>Lihat bagian di balik alur kerja</summary>

Skill memberi tahu agent kapan metode dipakai. Skrip menjalankan pemeriksaan, sementara folder hasil menyimpan temuan dan pratinjau untuk ditinjau kembali. Pembatasan aplikasi pada diagram merujuk pada pengaturan opsional Claude Code.

![Hubungan antara skill, metode, skrip pemeriksaan, folder hasil, dan pengaturan aplikasi.](assets/architecture.svg)

[Baca panduan arsitektur](docs/cara-kerja.md#arsitektur).

</details>

## Dokumentasi

- [Pemasangan, daftar aplikasi, dan pemecahan masalah](docs/pemasangan.md)
- [Alur kerja, pengaman, dan arsitektur](docs/cara-kerja.md)
- [Perintah pemeriksaan dan padanannya di Excel](skills/fskill/checks/README.md)
- [Referensi standar akuntansi](skills/fskill/references/standards.md)
- [Catatan perubahan](CHANGELOG.md) · [Kontribusi](CONTRIBUTING.md) · [Lisensi MIT](LICENSE)
