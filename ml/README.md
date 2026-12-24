# Bagian ML

Melatih dan menguji model yang mengenali ciri komentar. Kebutuhannya ada di `docs/prd-ml.md`.

## Menyiapkan

Perlu Python 3.12 atau lebih baru. Jalankan dari folder `ml/`:

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
```

`data/komentar.csv` dan `data/label.csv` harus sudah ada. Isu uji dan seed dibaca dari `alat-data/pengaturan.json`.

## Urutan kerja

| Perintah | Hasil |
|---|---|
| `python -m suryakanta_ml periksa-label` | Jumlah label dan kappa, beserta masalah yang harus diputuskan Syahrial |
| `python -m suryakanta_ml validasi` | Model ringan diuji antarisu, lalu C dan ambang dipilih |
| Buka `indobert.ipynb` di Google Colab | `prediksi-indobert.json`, simpan di `ml/keluaran/` |
| `python -m suryakanta_ml bandingkan` | Perbandingan kedua model |
| **Berhenti: Syahrial menyetujui model dan ambang** | |
| `python -m suryakanta_ml ekspor --versi 1.0.0` | `ml/ekspor/model.json` dan `contoh-uji.json` |
| `python -m suryakanta_ml istilah` | Daftar kata untuk diperiksa dari nama pribadi |
| `python -m suryakanta_ml uji-akhir --versi-disetujui 1.0.0` | Pengujian akhir, satu kali |

Nama pribadi yang ditemukan ditulis di `data/nama-dibuang.txt`, satu per baris. Setelah itu ulangi `validasi` dan `ekspor`. Berkas itu tidak masuk git.

## Penjaga

- Label isu uji tidak pernah dipakai melatih, memilih C, atau memilih ambang. Teksnya hanya dipakai untuk membuang komentar latih yang hampir kembar.
- Pelatihan berhenti jika kappa sebuah label di bawah 0,60, atau jika putaran `2` belum ada.
- `uji-akhir` hanya menampilkan sah atau belum sah sampai ada minimal 50 komentar yang seharusnya rendah dan 20 hasil tinggi. Setelah skor dibuka, perintah ini menolak dijalankan lagi.
- Setelah percobaan uji pertama, `model.json` tidak boleh berubah dan ekspor ulang ditolak untuk isu uji yang sama.
- Sampai pengujian akhir lolos, `mode` di `model.json` tetap `eksperimen`.

## Istilah

- **Macro-F1**: nilai gabungan ketepatan dan kelengkapan tebakan, dirata-ratakan antarkelas supaya kelas kecil ikut dihitung.
- **Kappa**: kesepakatan dua putaran pelabelan setelah dikurangi kesepakatan karena kebetulan.
- **C**: pengatur seberapa bebas model mengikuti data latih. Nilai kecil membuat model lebih sederhana.
- **Ambang**: batas peluang sebelum sebuah ciri dianggap ada.
