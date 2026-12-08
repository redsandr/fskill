# Handover FSkill ke Claude

Dokumen ini adalah titik masuk untuk agent lain yang melanjutkan pekerjaan FSkill. Baca ini sebelum membuka file keuangan atau mengubah workbook.

## 1. Tujuan FSkill

FSkill membantu pekerjaan finance dari file mentah menuju satu hasil yang dapat direview. Polanya:

1. pahami tujuan, periode, entitas dan populasi;
2. temukan sumber yang relevan;
3. cocokkan angka yang benar-benar unik;
4. telusuri pengecualian dari baris sumber;
5. buat satu workbook review dengan kontrol angka dan jejak audit;
6. biarkan keputusan akuntansi yang belum terbukti tetap terbuka.

FSkill bukan mesin yang boleh mengarang COA, PT, cabang, tanggal atau bukti hanya karena total akhirnya seimbang.

## 2. Cara membaca repository

Urutan bacanya:

1. `skills/fskill/SKILL.md` untuk cakupan dan aturan umum.
2. `skills/fskill/modules/core.md` untuk aturan kerja yang wajib.
3. `skills/fskill/modules/workflow.md` untuk pekerjaan dari folder mentah ke satu workbook.
4. `docs/alur-satu-hasil.md` untuk prosedur lengkap dengan bahasa pengguna.
5. `skills/fskill/modules/monthly.md` bila pekerjaan melibatkan closing beberapa sumber dan beberapa hari.
6. `docs/workflow-rollout.md` untuk status penerimaan dan batas klaim.

Kode pemeriksaan ada di `skills/fskill/checks/`. Dokumentasi publik menjelaskan mekanisme umum. Aturan COA, pemetaan PT, kebiasaan cabang, dan kebijakan jurnal perusahaan harus disimpan sebagai profil kerja privat, bukan dimasukkan ke skill umum.

## 3. Cara menjalankan pada pekerjaan nyata

Mulai dari folder input dan tujuan yang jelas. Buat run privat di folder output. Inventaris metadata lebih dulu supaya isi workbook besar tidak dimasukkan seluruhnya ke konteks.

Untuk pasangan unik, gunakan pencocokan kunci dan nominal. Untuk jurnal gabungan yang menulis total pada baris detail pertama, gunakan pemeriksaan grup. Pemeriksaan itu hanya membuat kandidat untuk staf:

- menjumlah semua rincian sampai total yang dinyatakan;
- menandai total yang tidak cocok;
- menahan nominal bank yang ganda;
- menahan rincian bersebelahan yang batas grupnya belum jelas;
- tidak mengubah, menolkan, atau membuat jurnal baru.

Nominal yang sama hanya berarti kandidat aritmetika. Identitas transaksi masih harus dibuktikan dari keterangan, tanggal, nomor referensi, bukti, PT, cabang dan COA.

## 4. Aturan untuk file hasil

Jika workbook hasil menyalin sheet sumber dengan nama yang sama, isi sel dan rumus sumber harus tetap sama. Usulan jurnal, pemetaan COA dan alternatif klasifikasi diletakkan pada sheet review terpisah. Jangan memperbaiki sel sumber dengan `=nilai*0` lalu menambah baris pengganti hanya untuk membuat total balance.

Sebelum hasil diserahkan:

- kontrol sumber dan hasil harus memiliki selisih nol;
- jumlah baris dan formula penting harus diverifikasi;
- audit harus menyebut sumber, tindakan, alasan, status dan referensi;
- file asli tidak diganti;
- backup harus memiliki hash yang sama dengan sumber;
- kasus yang belum terbukti harus ditulis sebagai “untuk review”.

Hasil seimbang belum membuktikan bahwa semua transaksi masuk, pasangan gabungan benar, atau COA tepat. Perbandingan dengan pekerjaan akuntan tetap diperlukan.

## 5. Konteks kasus WM

Konteks berikut adalah data dan kebijakan privat milik pekerjaan WM, bukan aturan umum FSkill:

- rekening koran menjadi sumber kas/bank;
- jurnal staf akuntansi menjadi referensi penulisan jurnal;
- transaksi gabungan sering dijelaskan lewat kolom keterangan;
- beberapa biaya dibebankan ke HO, cabang, atau PT sesuai kebijakan internal;
- COA, tanggal pengakuan dan pemilahan PT harus mengikuti workbook referensi serta keputusan staf;
- data BPJS, gaji, diskon, MDR, aset, sewa, persediaan, pajak, kartu kredit, deposit, dividen dan payment gateway berasal dari pemilik sumber yang berbeda.

Detail lokasi file, nama rekening, COA, pemilik data, dan pemetaan PT disimpan di folder kerja privat WM. Claude harus membaca profil privat itu bila pekerjaan WM memang sedang dikerjakan, tetapi tidak boleh menyalin data tersebut ke dokumentasi publik atau commit.

## 6. Saat melanjutkan Sandbox 2

Hasil review yang telah dibuat:

- `C:\Users\Lenovo\Documents\WM Testing Sandbox\Sandbox 2\fskill-output\SANDBOX2-REVIEW-REVISI-TANPA-JURNAL-OTOMATIS.xlsx`
- backup hasil lama ada di `C:\Users\Lenovo\Documents\WM Testing Sandbox\Sandbox 2\fskill-output\backup\`.

Review copy mempertahankan 67 sheet sumber dan menambahkan tab audit. Hasil lama ditolak oleh pengaman karena ada perubahan sel sumber. Jangan menghapus backup sebelum dibandingkan dengan hasil akuntan.

## 7. Status pengembangan

Hardening terbaru berada pada draft PR GitHub `#21`, branch `hardening/grouped-payments`, commit `c3c69ab`. Perubahannya mencakup pemeriksaan grup dan pengaman sheet sumber. Gate lokal terakhir: 238 test lolos, satu dilewati, dan leak check tidak menemukan data privat.

Statusnya masih review copy untuk production workflow. Jangan menyebutnya autonomous closing atau menganggap hasilnya siap posting sebelum akuntan membandingkan hasil dan semua keputusan terbuka ditutup.

## 8. Cara menghemat konteks dan biaya

- baca metadata dan header lebih dulu;
- pilih sheet, PT, rekening dan periode sebelum membaca baris;
- jumlahkan dan cocokkan secara lokal;
- kirim ke model hanya pengecualian, kandidat dan beberapa baris pembuktian;
- simpan detail lengkap di audit privat, bukan di percakapan;
- gunakan satu workbook hasil dan satu folder backup;
- jangan mengulang pembacaan file yang hash-nya tidak berubah;
- minta keputusan manusia hanya untuk pilihan material yang memang tidak bisa dibuktikan dari data.

## 9. Checklist sebelum handover selesai

- tujuan dan periode jelas;
- seluruh sumber yang dipakai tercatat;
- sumber asli tidak berubah;
- pasangan unik terpisah dari kandidat gabungan;
- kandidat gabungan tidak otomatis diposting;
- COA, PT, cabang dan tanggal punya bukti atau status terbuka;
- kontrol angka balance dari sumber ke hasil;
- formula tetap ada bila memang berasal dari sumber;
- audit dan backup tersedia;
- hasil utama hanya satu workbook;
- akuntan tahu bagian mana yang masih perlu dinilai.
