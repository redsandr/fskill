# Upgrade ke fskill 2.0 dan penyiapan produksi

Perbarui skill agent dan instalasi tepercaya operator bersama-sama. Untuk instalasi ZIP, ganti seluruh skill agar semua modul memiliki versi yang sama. Bila memakai Claude Code, gabungkan [template izin terbaru](../templates/claude-settings.json) ke pengaturan yang sudah ada.

Pisahkan izin di filesystem atau sandbox. Agent membaca ledger dan hanya menulis ke folder output miliknya. Operator punya hak mengganti ledger serta menyimpan bukti, cadangan, dan tanda terima di folder privat. Di Windows, periksa juga izin turunan untuk menghapus dan mengganti nama file. Tutup Excel dan hentikan penulis lain, termasuk klien sinkronisasi, saat mengganti ledger.

Ganti pemanggilan `apply` otomatis dengan serah terima ke operator. Operator menyalin CSV usulan ke folder privat, memilih ledger dan kolom, lalu membuat ulang bukti simulasi dan pratinjau. Setelah pratinjau diperiksa dan ditutup, operator menjalankan perintah dengan `--ledger` dan mengetik konfirmasi di terminalnya sendiri. Jalankan pemeriksaan integritas sebelum dan sesudah dari folder output privat yang sama. [Urutan perintah dan contoh](production.md#run-the-first-correction-on-a-disposable-ledger)

Uji pada ledger salinan sebelum memakai data produksi. Pastikan agent bisa membaca tetapi filesystem menolak penggantian dan penghapusan oleh agent. Pastikan operator bisa menerapkan koreksi, membaca cadangan dan tanda terima, dan menuntaskan pemeriksaan integritas. Jika proses terputus, ikuti [prosedur pemulihan](../SECURITY.md#separate-operator-workflow) sebelum mencoba lagi.

Untuk workbook besar, pilih sheet yang diperiksa. Siapkan ruang memori untuk sheet terbesar dan untuk salinan workbook saat membuat pratinjau atau menerapkan koreksi. [Hasil benchmark](benchmarks.md)

## Batas yang diketahui: buku besar yang diakhiri baris jumlah

Terjadi di 2.2.0 dan 2.2.1, belum diperbaiki. Kalau sheet buku besar diakhiri baris jumlah (`Jumlah`, `Total`), `simulate` ikut menjumlahkan baris itu sehingga totalnya tampil dua kali lipat. Kalau jumlahnya berupa rumus, `preview` juga berhenti dengan pesan "the preview does not total what simulate proved" dan tidak menyimpan apa pun. Sementara ini, jalankan simulasi dan pratinjau pada salinan buku besar tanpa baris jumlah, lalu cocokkan total yang ditampilkan `simulate` dengan total di sheet.
