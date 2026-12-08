# Alur satu hasil: dari folder mentah ke workbook untuk review

Status: kandidat setelah v2.0.0. Perintahnya diuji dengan file CSV dan Excel buatan tes lokal. Belum ada klaim bahwa agent selalu memilih COA yang benar atau bahwa penggunaan token turun pada pekerjaan nyata.

Pengguna cukup menyebut folder dan tujuan: “Bantu selesaikan rekonsiliasi periode ini; berikan satu workbook untuk saya review.” Agent yang memakai fskill menjalankan langkah di bawah. Ia membaca metadata lebih dulu, kemudian membuka baris rinci hanya untuk transaksi yang perlu ditelusuri. Buku sumber tidak diganti.

1. **Mulai.** `python skills/fskill/checks/fcheck.py workflow-start <folder> --goal "rekonsiliasi bank November"` menampilkan paling banyak 12 kandidat sheet. `run.json` privat mencatat seluruh sumber, hash, ukuran, nama sheet dan header. File lain seperti PDF harus dibaca memakai alat host dan ditautkan ke sumbernya; pembaca bawaan hanya mendukung CSV/XLSX/XLSM.
2. **Pilih populasi dan cocokkan.** Tentukan entitas, periode, sheet dan kunci dari data. Jalankan `workflow-match` dengan dua sumber, kolom kunci serta nominal. Hanya pasangan dengan kunci dan nominal unik persis yang dipastikan. Nominal sama yang berulang, nilai tidak terbaca, dan baris yang hanya ada di satu sisi tetap terbuka di berkas privat. Untuk jurnal gabungan yang menulis total pada baris rincian pertama, `workflow-group-candidates` menjumlah semua rincian dan menampilkan total bank yang sama sebagai usulan tinjauan staf. Total yang salah, bank ganda, atau rincian bersebelahan yang belum jelas batas grupnya tetap terbuka. Kesamaan nominal belum membuktikan identitas transaksi, PT, tanggal, atau COA.
3. **Siapkan workbook.** Buat salinan hasil di folder run privat. Biarkan sel dan rumus pada sheet sumber yang disalin tetap utuh; letakkan usulan jurnal di tab review tersendiri. Sertakan `fskill audit` dengan kolom `Source, Action, Reason, Status, Reference`. Isi keputusan material dan statusnya, termasuk inferensi atau pertanyaan terbuka. Sertakan `fskill control` dengan `Metric, Expected, Actual, Difference, Source`; kontrol wajib bernilai nol dan harus menutup populasi yang diminta. Workbook ini boleh berstatus “untuk review”, tidak berarti posting ke ledger asli disetujui.
4. **Buktikan tiap kontrol dari dua sisi.** Buat `verification.json` privat. Setiap baris kontrol harus punya satu entri yang memilih baris dari **sumber asli** dan dari **tabel hasil**, lalu menghitung ulang kedua jumlahnya. Contoh:

   ```json
   {
     "checks": [{
       "metric": "Rekening BANK-A November",
       "source": "C:/contoh/bank.csv",
       "sheet": "bank",
       "value": "Debit",
       "where": ["Rekening=BANK-A", "Periode=2026-11"],
       "result_sheet": "Result",
       "result_value": "Nominal",
       "result_where": ["Rekening=BANK-A"]
     }]
   }
   ```

   `source` harus ada di daftar run. `sheet` adalah nama tab atau nama file CSV tanpa ekstensi. `where` atau `result_where` boleh kosong jika semua baris termasuk. Untuk header di luar baris pertama, tambahkan `header_row` atau `result_header_row`. Untuk tanda desimal tertentu, tambahkan `decimal` atau `result_decimal` (`auto`, `comma`, `dot`). Pilihan kosong, nilai tak terbaca, atau beda nominal menggagalkan handoff. Tabel hasil harus berupa sheet kerja, bukan sel kontrol yang diketik.
5. **Serahkan.** `workflow-finish --run <run.json> --result <draft.xlsx> --verify <verification.json>` memeriksa sumber, kontrol, audit, serta nilai dan rumus pada sheet sumber yang namanya tetap sama di hasil. Sel yang dinolkan lalu diganti jurnal baru menggagalkan pemeriksaan meskipun total seimbang. Setelah lolos, perintah membuat backup yang hash-nya sama, menerbitkan `HASIL-FSKILL.xlsx` atau `.xlsm`, lalu membersihkan folder kerja milik run itu. Folder `fskill-output/` harus bersih saat mulai; hasil lama tidak ditimpa. `workflow-status` membantu melanjutkan run yang belum selesai.

Hasil akhir yang terlihat pengguna adalah satu workbook dan folder `backup/`. Jejak alasan serta kontrol berada di dalam workbook. Bila keputusan akuntansi belum bisa disimpulkan dari bukti, tulis statusnya di tab audit dan sampaikan singkat kepada pengguna. Penggantian ledger asli tetap mengikuti alur operator dan persetujuan koreksi tersendiri.

Pemeriksaan ini memastikan kontrol yang didefinisikan cocok dengan penjumlahan ulang dari sumber dan tabel hasil. Perlindungan sel berlaku pada sheet hasil yang memakai nama sheet sumber; sheet hasil baru tetap memerlukan kontrol baris, formula, dan review. Sistem belum membuktikan bahwa semua transaksi masuk cakupan, semua pasangan gabungan benar, atau semua COA tepat. Review akuntan dan perbandingan terhadap hasil independen tetap diperlukan sebelum closing dikunci.
