# fskill

**Cek pembukuan Excel atau CSV dengan agent AI, lalu lihat dari mana angkanya berasal.**

Pakai fskill saat saldo terlihat janggal, dua laporan berbeda, atau timmu mau pindah ke workbook baru. Berikan file dan ajukan pertanyaan dengan bahasa sehari-hari. Kamu mendapat jawaban singkat, baris sumber yang bisa diperiksa, dan lembar bukti yang bisa dibagikan ke peninjau atau atasan.

[Lihat demo](#demo-pindah-ke-file-excel-baru) · [Coba dengan data contoh](#mulai-cepat) · [Panduan pemasangan](docs/pemasangan.md) · [English](README.md)

## Demo: Pindah ke file Excel baru

**Staf sudah bisa pakai rekap yang baru?** Dalam contoh fiktif ini, total Februari Cabang Selatan di rekap baru **lebih rendah Rp4.330.500**. fskill menelusuri selisihnya ke penjualan tanggal 14 Februari. Staf bisa tetap pakai rekap lama sambil memeriksa hasil perbaikan.

![Tiga adegan membandingkan total Februari, menelusuri selisih ke penjualan 14 Februari, dan menunjukkan yang perlu dicek sebelum pindah.](assets/migration-id.gif)

[Coba kasus ini dengan file fiktif yang sama](#mulai-cepat).

## Yang kamu dapat

- **Temuan yang bisa diperiksa.** Misalnya, bukti kas kecil KK-017 senilai Rp250.000 ada di baris 18 log kas kecil dan belum tercatat di buku besar.
- **Pratinjau jika perlu koreksi.** Agent menunjukkan usulan jurnal dan dampaknya pada saldo. Dalam alur koreksi fskill, agent meminta kamu menyetujui pratinjaunya sebelum menerapkan koreksi.
- **Lembar bukti.** Isinya daftar file, pemeriksaan, temuan, dan hal yang masih perlu dikonfirmasi supaya orang lain bisa meninjau hasilnya.

<details>
<summary>Lihat contoh kas kecil</summary>

![Agent menelusuri bukti kas kecil yang hilang, menguji jurnal koreksi, dan menunggu persetujuan.](assets/demo.gif)

</details>

## Mulai cepat

**1. Pasang untuk agent-mu.** Untuk Codex, jalankan perintah di bawah dengan Python 3.10 atau lebih baru. Untuk Claude Code, ganti `codex` dengan `claude-code`. Untuk ChatGPT dan aplikasi lain, buka [panduan pemasangan](docs/pemasangan.md).

```bash
git clone https://github.com/redsandr/fskill.git
cd fskill
python tools/install.py codex
python -m pip install openpyxl
```

**2. Buat file Excel fiktif.** Jalankan perintah ini dari folder repo yang baru diunduh.

```bash
python examples/make_example.py migrasi ./fskill-example
```

**3. Tanyakan ke agent.** Buka atau mulai ulang agent, arahkan ke `fskill-example/migrasi`, lalu tempel pertanyaan yang muncul. Kamu juga bisa tanya, “Pakai fskill untuk bandingkan rekap penjualan lama dan baru. Selisihnya di mana, dan staf sudah bisa pindah belum?”

Ganti `migrasi` dengan `kas` untuk mencoba kasus kas kecil. Lihat [13 contoh fiktif dan kunci jawabannya](examples/README.md).

## Cara kerja

Agent menentukan file dan periode yang bisa diperiksa, mencocokkan angka, lalu menelusuri selisih ke baris sumber. Untuk pekerjaan besar seperti pindah workbook, agent menyimpan rencana dengan ukuran selesai dan rujukan bukti untuk tiap langkah yang selesai. Hasil, pratinjau, dan rencana disimpan di folder `fskill-output/` di samping data.

Dalam evaluasi 12 kasus fiktif dengan Claude Haiku dan fskill, agent menguji kelima usulan koreksi terhadap buku besar dan membuat lembar bukti untuk semua kasus. Rincian waktu, penggunaan token, dan batas perbandingannya ada di [hasil evaluasi](evals/RESULTS.md).

Skrip pemeriksaan berjalan di lingkungan kerja agent. Cara aplikasi AI menangani data yang dibacanya mengikuti pengaturan aplikasi tersebut. Lihat [informasi keamanan dan pelaporan](SECURITY.md).

## Dokumentasi

- [Pemasangan, daftar aplikasi, dan pemecahan masalah](docs/pemasangan.md)
- [Alur kerja, pengaman, dan arsitektur](docs/cara-kerja.md)
- [Perintah pemeriksaan dan padanannya di Excel](checks/README.md)
- [Referensi standar akuntansi](references/standards.md)
- [Catatan perubahan](CHANGELOG.md) · [Kontribusi](CONTRIBUTING.md) · [Lisensi MIT](LICENSE)
