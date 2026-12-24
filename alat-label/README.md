# Alat label

Halaman pelabelan yang jalan di laptop sendiri. Tidak butuh internet, akun, atau pemasangan paket; cukup Python 3.10 ke atas.

```
python3 alat-label/label.py
```

Browser terbuka otomatis. Tekan Ctrl+C di terminal untuk berhenti. Label tersimpan ke `data/label.csv` setiap kali Enter ditekan.

| Tombol | Fungsi |
|---|---|
| `1` `2` `3` | arah: pro, kontra, netral |
| `A` `S` `D` | ya/tidak: serang, slogan, pujian |
| `L` | lewati komentar |
| `Enter` | simpan dan lanjut |
| `←` `→` | komentar sebelumnya dan berikutnya |
| `Esc` | batalkan perubahan |

## Putaran

- **Uji coba:** 100 komentar acak. Baru bisa dibuka setelah `isu_uji` diisi di `alat-data/pengaturan.json`, dan tidak memuat komentar dari isu itu.
- **1:** semua komentar, termasuk 100 komentar uji coba.
- **2:** 300 komentar dari putaran 1 yang tidak dilewati. Terbuka 14 hari setelah label terakhir di putaran 1 disimpan, termasuk perbaikan. Setelah terbuka, komentar yang sama tidak bisa dilihat lagi di putaran 1.

Jangan mengubah `data/pilihan-putaran.json`. Berkas itu mencatat isi putaran uji coba dan putaran 2. Tutup `label.csv` di Excel sebelum melabeli, dan cadangkan folder `data/` secara berkala.

Rata-rata detik dihitung dari jarak antarlabel. Jarak di atas 5 menit dianggap istirahat.
