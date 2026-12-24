# PRD Frontend: Website Suryakanta

Proyek: `suryakanta`
Rujukan utama: `docs/2026-12-24-suryakanta-design.md` ("rancangan"). Jika PRD ini bertentangan dengan rancangan, berhenti dan tanyakan ke Syahrial.

## 1. Tujuan

Orang awam menempelkan satu komentar, memahami seberapa mirip komentar itu dengan pola buzzer pemerintah beserta alasannya, lalu menilai sendiri. Website berperan sebagai kaca pembesar, bukan hakim.

**Pengguna:** masyarakat umum, kebanyakan membuka dari HP dan tidak paham istilah machine learning.

### Nama
- **Suryakanta**, artinya kaca pembesar.
- Tagline: "Lihat lebih dekat sebelum percaya." Tampil di dekat nama pada halaman pemeriksa, karena tidak semua orang tahu arti namanya.
- Arti nama dijelaskan satu kalimat di halaman "Cara kerja & keterbatasan".
- Tulis di kaki kedua halaman: "Proyek independen. Tidak terkait dengan pemerintah atau platform lain bernama Suryakanta." Nama yang sama dipakai repositori data sains di domain PENS.
- Kaca pembesar boleh menjadi ide logo dan sorotan kata, asalkan hasilnya tetap mudah dibaca.

## 2. Teknologi

Astro dan TypeScript, situs statis di Vercel, kode di `web/`. Pemeriksaan memakai pustaka `mesin/` (kontrak K3 di `docs/prd-backend.md`). Frontend tidak menghitung ulang tingkat dan tidak membuat aturan sendiri.

## 3. Halaman

### F1. Halaman pemeriksa (`/`)
- Satu kolom teks dengan label yang jelas, penghitung karakter (maksimal 1.000), dan tombol **Periksa**.
- Hasil tampil di halaman yang sama, di bawah kolom, dan diumumkan ke pembaca layar.
- Urutan hasil: tingkat, alasan, peringatan, langkah cek sendiri.
- Bagian komentar yang memicu ciri disorot pada teks aslinya.
- Tersedia tombol untuk memeriksa komentar lain dan 2–3 contoh karangan yang bisa dicoba.
- Ada keterangan singkat bahwa komentar tidak disimpan atau dikirim.

### F2. Halaman "Cara kerja & keterbatasan" (`/cara-kerja`)
- Memuat semua isi di rancangan bagian 8.
- Angka diambil dari `ml/ekspor/ringkasan-hasil.json`, tidak ditulis manual.
- Menampilkan hasil buruk dan fakta bahwa label dibuat satu orang.
- Mencantumkan sumber dan lisensi data.

## 4. Tampilan tiap hasil

| `tingkat` | Judul | Penjelasan |
|---|---|---|
| `rendah` | Kemiripan rendah | Komentar ini mendukung pemerintah, tetapi hampir tidak menunjukkan pola yang kami kenali. |
| `sedang` | Kemiripan sedang | Ada pola yang sering dikaitkan dengan buzzer. |
| `tinggi` | Kemiripan tinggi | Ada beberapa pola yang sering dikaitkan dengan buzzer. |
| `tidak_yakin` | Tidak yakin | Sesuaikan dengan `sebab`: komentarnya terlalu pendek, banyak kata yang tidak dikenali, atau arahnya tidak jelas. |
| `luar_lingkup` | Di luar lingkup | Komentar ini tampak mengkritik pemerintah. Alat ini hanya mengenali pola buzzer pemerintah. |
| `tanpa_pola` | Tidak terlihat pola pro-pemerintah | Komentar ini tampak netral atau arahnya tidak jelas. |

| `ciri` | Kalimat alasan |
|---|---|
| `serang` | Menyerang orang yang mengkritik, bukan membahas kritiknya |
| `slogan` | Memakai slogan atau tagar ajakan |
| `pujian` | Memuji tanpa contoh atau data (tanpa sorotan) |

Kalimat boleh dihaluskan selama maknanya tetap.

**Peringatan wajib untuk `sedang` dan `tinggi`,** terlihat tanpa diklik:
> Ini bukan bukti bahwa penulisnya buzzer. Pendukung yang tulus juga bisa menulis begini.

**Cek sendiri:** apakah akunnya baru, apakah kalimat yang sama muncul dari akun lain, dan apakah klaimnya punya sumber.

Jika `mode` bernilai `eksperimen`, tampilkan keterangan "Versi eksperimen" di kedua halaman.

## 5. Keadaan yang harus ditangani

| Keadaan | Perilaku |
|---|---|
| Kolom kosong | Beri tahu untuk menempelkan komentar; jangan memeriksa |
| Lebih dari 1.000 karakter | Tunjukkan kelebihannya; jangan memotong diam-diam |
| Model sedang dimuat | Kolom tetap bisa diisi; tombol menunjukkan proses |
| Model gagal dimuat | Jelaskan masalahnya dan sediakan tombol coba lagi; teks tidak hilang |
| Teks diubah setelah ada hasil | Hasil lama disembunyikan agar tidak keliru dibaca |
| JavaScript mati | Tampilkan bahwa pemeriksa membutuhkan JavaScript |

## 6. Larangan

- Cap "BUZZER / BUKAN BUZZER", persentase, meteran angka, atau skor.
- Kolom nama akun atau tautan, tombol bagikan hasil, dan gambar hasil siap unggah.
- Menaruh isi komentar di URL, penyimpanan browser, log, atau statistik pengunjung.
- Logo, lambang negara, foto pejabat, atau warna yang mengesankan situs resmi atau partai.
- Menampilkan teks pengguna sebagai HTML.

## 7. Kualitas

- Nyaman mulai lebar 360 piksel, tanpa geser ke samping.
- Kontras memenuhi WCAG 2.1 AA, semua fungsi bisa dipakai dengan keyboard, dan fokus terlihat.
- Tingkat dibedakan dengan teks, bukan warna saja. Hindari merah menyala yang terasa seperti vonis.
- Halaman tampil dulu, model dimuat setelahnya.
- Animasi menghormati `prefers-reduced-motion`.

## 8. Tahapan

1. **Referensi:** 5 website dengan arah visual berbeda, dilihat langsung di browser, lengkap dengan tautan, tangkapan layar, dan bagian yang akan ditiru. Syahrial memilih satu atau menggabungkan.
2. **Desain:** contoh tampilan kedua halaman untuk HP dan desktop berdasarkan pilihan itu, termasuk keenam hasil. Syahrial menyetujui sebelum koding.
3. **Bangun dengan mesin tiruan:** data palsu yang mengikuti K3, jelas ditandai, dan tidak bisa ikut tayang.
4. **Sambungkan** `mesin/`, `model.json`, dan `ringkasan-hasil.json` asli.
5. **Tayang** hanya setelah model selesai diuji dan Syahrial menyetujui.

Yang ditiru adalah gayanya, bukan kode, logo, gambar, teks, atau font berbayar milik situs lain. Bagian 6 dan 7 tetap berlaku untuk referensi apa pun.

Tahap 1 sampai 3 bisa dikerjakan selama pelabelan.

## 9. Kriteria selesai

- [ ] Referensi pilihan dan ukuran desainnya tercatat di `web/DESAIN.md`.
- [ ] Keenam tingkat, ketiga `sebab`, dan semua keadaan di bagian 5 punya tes.
- [ ] Sorotan tepat pada teks yang memuat emoji dan baris baru.
- [ ] Tab jaringan browser tidak menunjukkan permintaan berisi teks komentar.
- [ ] Teks seperti `<img onerror=...>` tampil sebagai tulisan biasa.
- [ ] Pemeriksaan aksesibilitas otomatis bersih dan alur utama lolos uji keyboard.
- [ ] Minimal 3 orang awam bisa menjelaskan arti hasil "tinggi", dan tidak ada yang mengartikannya sebagai "pasti buzzer". Pengujian ini dilakukan Syahrial.

## 10. Di luar lingkup

Akun pengguna, riwayat, pengecekan banyak komentar, ekstensi browser, bahasa Inggris, dan halaman admin.
