# PRD Machine Learning: Panduan Label, Pelatihan, dan Pengujian

Proyek: `suryakanta`
Rujukan utama: `docs/2026-12-24-suryakanta-design.md` ("rancangan"). Jika PRD ini bertentangan dengan rancangan, berhenti dan tanyakan ke Syahrial.

## 1. Tujuan

Membuat model yang mengenali **ciri** sebuah komentar, bukan memutuskan siapa penulisnya. Model ringan ditayangkan di browser; IndoBERT dilatih sebagai pembanding.

## 2. Masukan dan keluaran

| | Berkas | Pemilik |
|---|---|---|
| Masuk | `data/komentar.csv`, `data/label.csv` (kontrak K1, K2) | backend |
| Masuk | `kontrak/kasus-tingkat.json` (kontrak K5) | backend |
| Keluar | `docs/panduan-label.md` | ML |
| Keluar | `ml/ekspor/model.json`, `ml/ekspor/contoh-uji.json` (kontrak K4) | ML |
| Keluar | `docs/laporan-model.md`, `ml/ekspor/ringkasan-hasil.json` | ML |

K1, K2, K3, dan K5 dijelaskan di `docs/prd-backend.md` bagian 4.

## 3. Kebutuhan

### M1. Panduan label
- Mengikuti definisi di rancangan bagian 3.
- Tiap label punya minimal 3 contoh "ya", 3 contoh "tidak", dan 2 kasus sulit. Contohnya dikarang, bukan komentar asli orang.
- Ada contoh untuk sindiran, bahasa campuran, dan komentar yang mengkritik sekaligus memuji.
- Diperbarui setelah uji coba 100 komentar.

### M2. Pemeriksaan label
- Hitung jumlah tiap label per isu. Ciri dengan kurang dari 150 "ya" setelah 1.000 label dilaporkan ke Syahrial.
- Hitung Cohen's kappa antara putaran `1` dan `2` untuk tiap label. Target minimal 0,60.
- Label di bawah target tidak dilatih sebelum definisinya diperbaiki dan dilabeli ulang. Jika tetap gagal, usulkan membuang ciri itu.
- Label untuk pelatihan berasal dari putaran `1`. Baris `lewati` dibuang.

### M3. Pembagian data
- Isu uji ditentukan Syahrial sebelum pelatihan. Isinya tidak dipakai untuk memilih fitur, ambang, atau model, dan hanya memuat sampel `acak`.
- Isu lainnya dipakai dengan validasi silang antarisu: satu isu disisihkan bergantian.
- Komentar hampir kembar tidak boleh berada di dua sisi pembagian.

### M4. Model ringan (yang ditayangkan)
- TF-IDF kata dan potongan huruf, lalu regresi logistik: satu untuk `arah`, satu untuk masing-masing `serang`, `slogan`, dan `pujian`.
- Pembersihan dan pemecahan kata ditulis sebagai fungsi Python sederhana, bukan memakai penganalisis bawaan scikit-learn, supaya bisa disalin persis ke TypeScript.
- Kosakata hanya memuat kata yang muncul di minimal 3 komentar, untuk mengurangi risiko nama orang ikut terbit.
- Ambang keyakinan dipilih dari validasi antarisu.

### M5. IndoBERT (pembanding)
- Dilatih di notebook ber-GPU dengan pembagian data yang sama persis.
- Menang hanya jika rata-rata macro-F1-nya lebih tinggi minimal 0,05 pada validasi antarisu. Jika menang, laporkan dan berhenti. Jangan membangun server.

### M6. Pengujian akhir
- Dijalankan **sekali**, dengan perintah khusus, setelah Syahrial menyetujui model dan ambangnya. Catat tanggal dan versi model.
- Tingkat dihitung dari label manual dan dari tebakan model memakai aturan yang sama (PRD backend bagian 5), lalu dibandingkan.

## 4. Batas layak tayang

Diukur pada isu uji:

| Ukuran | Batas |
|---|---|
| Komentar yang seharusnya `rendah` tetapi diberi `tinggi` | paling banyak 5% |
| Hasil `tinggi` yang memang seharusnya `tinggi` | minimal 80% |
| Syarat sah | minimal 50 komentar yang seharusnya `rendah` dan 20 hasil `tinggi` |

- Jika syarat sah belum terpenuhi, minta tambahan komentar acak dari isu uji yang sama.
- Jika gagal, isi `mode` dengan `eksperimen` dan laporkan apa adanya. Jangan mengubah model lalu menguji ulang pada isu uji yang sama.

## 5. Kontrak K4

### `model.json`
| Bagian | Isi |
|---|---|
| `versi`, `dibuat` | versi model dan tanggal ISO 8601 |
| `mode` | `penuh` atau `eksperimen` |
| `praproses` | versi aturan pembersihan dan pemecahan kata |
| `kata`, `huruf` | rentang n-gram, daftar istilah, dan nilai IDF |
| `kata_dikenal` | kata yang muncul di minimal 2 komentar latih, untuk aturan `kata_asing` |
| `arah` | urutan kelas, bobot, dan intercept |
| `serang`, `slogan`, `pujian` | bobot dan intercept |
| `ambang` | nilai untuk `arah`, `serang`, `slogan`, `pujian` |

- Bobot dibulatkan dulu, baru `contoh-uji.json` dihitung dari bobot yang sudah dibulatkan.
- Ukuran maksimal 3 MB setelah gzip.
- Aturan pembersihan, pemecahan kata, perhitungan TF-IDF, dan normalisasi ditulis lengkap di `ml/PRAPROSES.md`, termasuk perlakuan emoji, tagar, dan huruf berulang.
- Satu tagar dihitung satu kata. Emoji dan tanda baca tidak dihitung sebagai kata.
- Sebelum diserahkan, baca daftar istilah dan buang nama pribadi selain pejabat publik.

### `contoh-uji.json`
Minimal 200 teks **karangan** beserta peluang semua label. Harus mencakup emoji, tagar, huruf besar, kata berulang, baris baru, kata asing, dan teks sangat pendek.

### `ringkasan-hasil.json`
Angka yang akan ditampilkan website: jumlah data per isu, kappa tiap label, precision/recall/F1 tiap label, dua ukuran di bagian 4 beserta rentang ketidakpastiannya, `mode`, dan tanggal pengujian.

## 6. Isi laporan model

- Perbandingan kedua model, termasuk hasil per isu.
- Tabel salah tebak dan rentang ketidakpastian.
- Pola kesalahan dengan contoh yang ditulis ulang, bukan kutipan komentar asli.
- Seberapa sering hasil `tidak_yakin` muncul dan sebabnya. Jika lebih dari 20% pada validasi, laporkan ke Syahrial sebelum ekspor.
- Keterbatasan: satu pelabel, bias pribadi yang tidak terukur, lemah pada sindiran, dan jumlah isu yang terbatas.

## 7. Kriteria selesai

- [ ] Panduan label dipakai pada uji coba dan sudah diperbarui.
- [ ] Kappa dilaporkan untuk semua label.
- [ ] Hasil bisa diulang dari data yang sama dengan seed tetap.
- [ ] Fungsi tingkat versi Python lulus 24 kasus K5.
- [ ] Tidak ada data isu uji di pelatihan, dibuktikan dengan tes otomatis.
- [ ] Ekspor lulus tes kesamaan di `mesin/`.
- [ ] Laporan memuat hasil buruk, bukan hanya hasil baik.

## 8. Di luar lingkup

Mendeteksi akun, menebak identitas penulis, memakai AI untuk membuat label, memakai API LLM, dan membangun server.
