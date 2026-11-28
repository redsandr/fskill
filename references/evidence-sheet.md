# Evidence sheet template

Normally created by `fcheck.py evidence <data folder> --topic "<topic>" --lang id|en`. Copy this by hand only when Python is not available. Keep every heading, in this order, even when a section only says "tidak ada" or "none". Mask personal data as core rule 9 describes.

## Bahasa Indonesia

```markdown
# Lembar bukti: <topik>

Tanggal: <yyyy-mm-dd>

## Pertanyaan
Satu kalimat: apa yang ditanyakan, entitas, periode.

## Sumber data
| File | Sheet | Isi | Periode | Baris |
|---|---|---|---|---|

Yang tidak ada:

## Cek yang dijalankan
| Cek | Perintah atau cara | Hasil |
|---|---|---|

## Temuan
1. Temuan (measured / inferred / guess). Sumber: file, sheet, baris.

## Usulan tindakan
| No | Jurnal atau tindakan | Debit | Kredit | Status |
|---|---|---|---|---|

Status: menunggu persetujuan, disetujui, atau ditolak.

## Catatan pajak
Tidak ada, atau apa yang mungkin kena pajak dan saran konfirmasi ke konsultan pajak.

## Yang belum dicek
Apa yang belum dicek dan alasannya.
```

## English

```markdown
# Evidence sheet: <topic>

Date: <yyyy-mm-dd>

## Question
## Data sources
## Checks run
## Findings
## Proposed actions
## Tax flags
## Not checked
```

The English sections hold the same content as the Indonesian ones above.
