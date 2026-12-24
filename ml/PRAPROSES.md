# Praproses dan perhitungan model (versi 1)

Dokumen ini adalah acuan untuk menyalin model ke TypeScript. Kode acuannya `suryakanta_ml/praproses.py` dan `suryakanta_ml/model_ringan.py`. Jika aturan di sini berubah, naikkan `VERSI` di `praproses.py`.

## 1. Menormalkan teks

Kerjakan berurutan:

1. Ubah ke bentuk Unicode **NFKD**. Huruf hias menjadi huruf biasa, dan aksen terpisah dari hurufnya.
2. Hapus karakter `U+0300` sampai `U+036F` (aksen).
3. Ubah hanya `A-Z` menjadi `a-z`. Jangan memakai `toLowerCase()`, karena hasilnya bisa berbeda dari Python.
4. Ringkas huruf `a-z` yang sama dan berurutan **3 kali atau lebih** menjadi 1. Pola: `([a-z])\1{2,}`. Huruf ganda ("maaf") dan angka ("1000") tidak berubah.

**Melacak posisi teks asli.** NFKD boleh dihitung per titik kode (code point), karena hasil pemecahan katanya sama. Simpan posisi asal tiap karakter hasil. Saat huruf berulang diringkas, rentangnya mencakup semua huruf yang diringkas. Potongan pada teks asli dimulai dari awal karakter pertama dan berakhir di akhir karakter terakhir.

## 2. Memecah kata

Ambil semua kecocokan pola ini dari kiri ke kanan:

```
#[a-z0-9_]+|[a-z0-9]+
```

Buang hasil yang hanya berisi `#` dan `_`. Karakter lain menjadi pemisah, termasuk emoji, tanda baca, tanda hubung, apostrof, dan aksara non-Latin.

| Teks | Kata |
|---|---|
| `Program INI bagus!` | `program`, `ini`, `bagus` |
| `anak-anak` | `anak`, `anak` |
| `jum'at` | `jum`, `at` |
| `#LanjutkanTerus` | `#lanjutkanterus` |
| `#satu#dua` | `#satu`, `#dua` |
| `snake_case` | `snake`, `case` |
| `#dukung_program` | `#dukung_program` |
| `bangeeeet` | `banget` |
| `𝗵𝗲𝗯𝗮𝘁` | `hebat` |
| `15.000` | `15`, `000` |
| `👍👍 !!!` | (kosong) |

Jumlah kata untuk aturan `terlalu_pendek` dan `kata_asing` adalah panjang daftar ini, dengan kata berulang tetap dihitung. Sebuah kata dikenal jika ada di `kata_dikenal`.

## 3. Istilah

- **`kata`**: 1 dan 2 kata berurutan, digabung dengan satu spasi.
- **`huruf`**: tiap kata diapit satu spasi (` kata `), lalu diambil semua potongan sepanjang 3, 4, dan 5 karakter. Potongan tidak melintasi batas kata. Tanda `#` ikut dihitung.

## 4. TF-IDF

Untuk tiap blok (`kata`, lalu `huruf`) secara terpisah:

1. Hitung berapa kali tiap istilah muncul. Abaikan istilah yang tidak ada di `istilah`.
2. Kalikan dengan `idf` pada urutan yang sama.
3. Bagi semua nilai dengan akar dari jumlah kuadratnya. Jika tidak ada istilah yang cocok, blok bernilai nol.

Saat pelatihan, `idf = ln((1 + n) / (1 + df)) + 1`. Mesin cukup memakai nilai di `model.json`.

## 5. Peluang

Urutan bobot: semua istilah `kata`, disusul semua istilah `huruf`.

- `skor = intercept + jumlah(bobot[i] * nilai[i])`
- `arah`: `softmax` dari ketiga skor. Baris `bobot` ke-n dan `intercept` ke-n milik `kelas` ke-n.
- `serang`, `slogan`, `pujian`: `1 / (1 + exp(-skor))`

Ciri dianggap ada jika peluangnya **lebih besar atau sama dengan** ambang. Arah dianggap ragu jika peluang tertingginya **di bawah** ambang.

## 6. Bentuk `model.json`

```
{
  "versi": "...", "dibuat": "ISO 8601", "mode": "penuh" | "eksperimen", "praproses": "1",
  "kata":  { "ngram": [1, 2], "istilah": [...], "idf": [...] },
  "huruf": { "ngram": [3, 5], "istilah": [...], "idf": [...] },
  "kata_dikenal": [...],
  "arah":   { "kelas": ["kontra", "netral", "pro"], "bobot": [[...], [...], [...]], "intercept": [...] },
  "serang": { "bobot": [...], "intercept": 0.0 },
  "slogan": { "bobot": [...], "intercept": 0.0 },
  "pujian": { "bobot": [...], "intercept": 0.0 },
  "ambang": { "arah": 0.0, "serang": 0.0, "slogan": 0.0, "pujian": 0.0 }
}
```

Baca urutan kelas dari `kelas`, jangan ditulis tetap di kode. Semua angka sudah dibulatkan ke 6 desimal.

`contoh-uji.json` berupa daftar `{ "teks", "peluang": { "arah": { "pro", "kontra", "netral" }, "serang", "slogan", "pujian" } }`. Peluangnya dihitung dari bobot yang sudah dibulatkan. Teks kosong juga ada di sana untuk menguji perhitungannya, walaupun `periksa` menolaknya.
