# Menggunakan fskill dengan hemat token

**Mulai dari pertanyaan yang sempit. Jalankan pemeriksaan pada data, lalu berikan model ringkasan dan baris yang menentukan keputusan.** Lebih sedikit isi chat biasanya berarti lebih sedikit input per request. Uji lama fskill memakai lebih banyak token daripada chat biasa. Panduan ini adalah strategi untuk diuji pada pekerjaanmu, tanpa janji persentase penghematan. [Bukti dan biaya](evidence-and-cost.md)

## Pilih alur paling ringan yang memenuhi kebutuhan

| Pekerjaan | Mulai dari | Hasil yang dibawa ke model |
|---|---|---|
| Perhitungan berulang dengan aturan tetap | Query, rumus, atau CLI fskill yang sudah divalidasi | Ringkasan pengecualian saja. Menjalankan Python lokal sendiri tidak memakai token model. |
| Satu selisih pada laporan | fskill dengan dua sheet, satu periode dan kunci pencocokan yang jelas | Jumlah baris diperiksa, total, pengecualian, dan jejak baris. |
| Usulan koreksi jurnal | fskill, satu masalah dalam satu sesi terfokus | Baris asal, saldo sebelum/sesudah, bukti simulasi, preview, dan keputusan yang masih terbuka. |
| Migrasi atau tutup buku dengan banyak keputusan | Askboss untuk menyetujui daftar pekerjaan, lalu satu tugas tiap tahap | Status tugas, bukti terakhir, dan keputusan yang belum selesai. |
| Tata letak, formula, dan pembuatan workbook | Skill spreadsheet atau Excel | Spesifikasi workbook dan area yang akan dibuat. Jika hasilnya material, cek rekon dengan fskill pada salinan. |

## Cara memberi pekerjaan

1. **Satu keluaran keputusan.** Tulis apa yang harus diputuskan, periode, entitas, file, sheet, dan unit pencocokan. Untuk dua laporan, tetapkan sisi acuan dan toleransi. Jika input kurang, minta agent menyebutkan persis apa yang kurang.
2. **Inventaris ringkas dulu.** Baca nama sheet, kolom, jumlah baris dan periode. Pilih sheet yang dibutuhkan. Untuk detail, cari rentang, nomor jurnal, nominal, atau cabang tertentu. Batasi baris yang dipresentasikan ke chat sambil menjaga laporan utuh di log.
3. **Pisahkan total dari kesesuaian baris.** Minta jumlah populasi dan status kolom kosong atau nominal tak terbaca. Gunakan kunci yang cukup rinci, misalnya tanggal × cabang × jurnal. Sebuah grand total yang sama belum cukup untuk menyatakan laporan cocok.
4. **Buat artefak satu kali.** Simpan log, bukti, dan preview di satu folder output per kasus atau periode. Setelah satu hasil diverifikasi, rujuk path dan bagian yang relevan. Hindari meminta ringkasan penuh, log mentah, dan seluruh workbook sekaligus.
5. **Lanjut dari status terakhir.** Bawa path plan, periode, tahap aktif, keputusan, dan rujukan bukti. Jika sumber berubah, ulangi pemeriksaan yang bergantung pada perubahan itu. Untuk koreksi, gunakan bukti dan preview yang masih sesuai dengan ledger dan proposal terkini.

### Prompt siap pakai · rekonsiliasi terarah

> Pakai fskill secara baca-saja. Cocokkan sheet Rekap Lama dan Rekap Baru untuk Januari–Maret 2026, satu pasang per bulan dan cabang. Acuannya Rekap Lama, toleransi Rp0. Laporkan jumlah kunci cocok, beda, hilang, dan belum bisa dibandingkan. Di chat tunjukkan paling banyak lima pengecualian paling material beserta file, sheet, dan baris sumber. Simpan bukti lengkap di folder hasil. Berhenti setelah aku tahu bagian mana yang belum memenuhi syarat pindah.

### Prompt siap pakai · satu koreksi

> Pakai fskill. Telusuri bukti KK-017 untuk April pada log kas dan buku besar. Cari posting pasangan memakai tanggal, nomor bukti dan nominal. Jika perlu koreksi, siapkan jurnal baru dan saldo sebelum/sesudah di preview. Jika akun atau periode bergantung keputusan, tulis syaratnya. Simpan bukti dan tanyakan hal yang menentukan pilihan. Aku akan meninjau preview di luar alur agent sebelum ada perubahan pada ledger.

## Pemilihan model dan caching

- **Mulai dari model ringan yang lulus fixture timmu.** Untuk lingkup, kunci, kolom dan aturan akuntansi yang sudah jelas, uji Haiku atau model ringan yang tersedia. Naikkan model hanya jika ada persoalan nyata, misalnya beberapa kebijakan saling memengaruhi, gagal memahami cakupan, atau keliru membedakan temuan dan dugaan. Beri model kedua paket bukti kecil untuk review terfokus. Angka Maret belum menetapkan model terbaik secara umum.
- **Pertahankan instruksi awal yang stabil jika memakai API dengan caching.** Letakkan konteks stabil di awal yang sama dan input tugas yang berubah di akhir. Ukur cache read, cache write dan input biasa secara terpisah. Jika host mengelola caching, periksa laporan pemakaiannya sebelum menganggap cache aktif. Untuk Haiku 5.5, batas 100.000 prompt token berlaku per request dan mencakup token cache. [Rujukan harga dan cache](https://platform.claude.com/docs/en/about-claude/pricing)
- **Jangan memakai konteks panjang sebagai tempat penyimpanan.** Angka penting harus tinggal di artefak yang bisa dibuka. Panjang prompt yang besar tetap menambah biaya membaca, terutama ketika log dan tabel yang sama dikirim kembali berkali-kali.

## Cara menguji apakah penghematan benar

Bandingkan alur biasa dan alur terarah pada file contoh atau salinan yang disetujui. Pakai versi model, tool, fixture, kondisi cache, dan kriteria selesai yang sama. Pisahkan request awal dari follow-up, catat total token per kategori, waktu sampai hasil siap, retry, serta menit review. Minta reviewer mengecek baris sumber dan kasus gagal sebelum melihat biaya.

Pilih alur lebih ringan jika hasilnya tetap memenuhi syarat: populasi benar, pengecualian material ditemukan, nominal tak terbaca tetap dipisahkan, bukti bisa diulang, dan tak ada tindakan tanpa otorisasi. Ukur **biaya per hasil diterima**, bukan sekadar jumlah token yang paling kecil. Untuk memakai preview pada ledger hidup, terapkan izin operator dan uji format file representatif terlebih dahulu. [Panduan produksi](produksi.md) · [Posisi dan alternatif](alternatives.md)
