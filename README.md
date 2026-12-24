# Suryakanta

Website untuk melihat seberapa mirip sebuah komentar media sosial dengan pola buzzer pemerintah, beserta alasannya. Hasilnya bukan bukti bahwa penulisnya buzzer.

Status: sedang dibangun. Rancangannya ada di [`docs/`](docs/2026-12-24-suryakanta-design.md).

| Folder | Isi |
|---|---|
| `docs/` | rancangan, PRD, prompt, panduan label |
| `data/` | komentar dan label, tidak masuk git |
| `alat-data/` | skrip impor, pembersihan, dan pengambilan sampel |
| `alat-label/` | halaman pelabelan lokal |
| `kontrak/` | berkas contoh yang dipakai bersama |
| `mesin/` | pustaka TypeScript pemeriksa |
| `ml/` | pelatihan dan ekspor model |
| `web/` | website |
| `skrip/` | pemeriksaan repo |

Komentar asli tidak boleh masuk git. Periksa dengan `bash skrip/cek-berkas-data.sh`.
