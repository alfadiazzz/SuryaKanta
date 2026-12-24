# Rancangan: Suryakanta

Nama: Suryakanta (dipilih Syahrial). Nama repo: `suryakanta`
Tanggal: 24 Desember 2026
Status: dasar untuk PRD frontend, backend, dan ML

Tanda **[usulan]** berarti keputusan yang diisi Claude, bukan permintaan langsung Syahrial. Semuanya boleh diubah.

## 1. Tujuan

Website untuk masyarakat umum. Orang menempelkan satu komentar media sosial, lalu melihat seberapa mirip komentar itu dengan pola buzzer pemerintah beserta alasannya.

Setelah melihat hasil, pengguna diharapkan berhenti sejenak dan menilai sendiri, bukan menuduh penulisnya. **[usulan]** Proyek ini juga menjadi proyek data science di portofolio Syahrial.

### Berhasil jika
- Orang awam paham hasil dan alasannya tanpa penjelasan tambahan.
- Model memenuhi batas layak tayang (bagian 7) pada isu yang belum pernah dilihatnya.
- Keterbatasannya tertulis jujur dan mudah ditemukan.

### Gagal jika, walaupun secara teknis jalan
- Website dipakai sebagai bukti untuk menuduh orang.
- Pendukung biasa rutin mendapat tingkat "tinggi".
- Hasil tampak lebih pasti daripada kemampuan modelnya.

### Di luar lingkup versi pertama
- Memutuskan apakah seseorang benar-benar buzzer atau dibayar.
- Memeriksa akun, nama pengguna, atau tautan.
- Memeriksa banyak komentar sekaligus (calon versi kedua).
- Buzzer dari kubu lain. Batas ini ditulis di website.
- Penggunaan komersial.

## 2. Pendekatan

### Apa yang dilabeli
| Pilihan | Pertimbangan | Hasil |
|---|---|---|
| Label "buzzer / bukan" | Langsung menjawab, tetapi labelnya sulit dibuktikan dari teks | Tidak dipilih |
| **Label ciri komentar** | Terlihat di teks, bisa dilabeli sendiri, alasannya otomatis tersedia. Hanya mengukur kemiripan pola | **Dipilih Syahrial** |

### Model
| Pilihan | Pertimbangan | Hasil |
|---|---|---|
| **TF-IDF + regresi logistik** | Jalan di browser, komentar tidak dikirim ke mana pun. Lemah pada sindiran | **Ditayangkan dulu** |
| **IndoBERT** | Lebih paham konteks, tetapi butuh server dan alasannya lebih sulit ditunjukkan | **Dilatih sebagai pembanding** |
| API LLM | Berbayar per pemakaian dan bukan model buatan sendiri | Tidak dipilih |

Kombinasi ini disetujui Syahrial.

## 3. Definisi label

"Pemerintah" berarti pemerintah pusat yang sedang menjabat: presiden, wakil presiden, kementerian/lembaga, dan program nasionalnya. DPR, pemerintah daerah, dan partai tidak termasuk, kecuali komentarnya juga membela pemerintah pusat. **[usulan]**

| Label | Nilai | Ya jika | Tidak jika |
|---|---|---|---|
| Arah | pro / kontra / netral-tidak jelas | Komentar jelas mendukung atau menentang pemerintah atau programnya | Bertanya, bercanda, atau tidak bisa dipastikan: pilih netral |
| Serang pengkritik | ya / tidak | Merendahkan orang yang mengkritik ("barisan sakit hati") | Membantah isi kritiknya |
| Slogan/ajakan | ya / tidak | Tagar kampanye, yel, atau ajakan mendukung | Tagar topik biasa, seperti nama program |
| Pujian tanpa contoh | ya / tidak | Memuji tanpa pengalaman, contoh, atau data | Ada satu saja alasan konkret |

Ciri dilabeli apa pun arah komentarnya. Komentar yang tidak bisa dipahami, bukan bahasa Indonesia, atau spam ditandai "lewati" dan tidak dipakai.

## 4. Data

- **Jumlah:** sekitar 1.800 komentar berlabel, minimal 4 isu, kira-kira 450 per isu. **[usulan]**
- **Isu pertama:** MBG, dari [dataset Kaggle](https://www.kaggle.com/datasets/sinryurifal/dataset-komentar-tiktok-mbg-makan-bergizi-gratis). Datanya mentah, tanpa label, berlisensi CC BY-NC-SA 4.0: cantumkan sumber dan tetap nonkomersial.
- **Isu lain:** dipilih sebelum pelatihan. Utamakan dataset berlisensi jelas atau API resmi platform, dan baca ketentuan penyimpanan datanya sebelum mengambil. Tidak melakukan scraping yang dilarang platform.
- **Dataset IKN di Kaggle** hanya cadangan untuk data latih. Tanda baca dan mention-nya sudah dibuang, sehingga ciri slogan/tagar bisa hilang.
- **Pengambilan sampel:** acak per isu. Jika setelah 1.000 label ada ciri dengan kurang dari 150 contoh "ya", tambah komentar lewat pencarian kata kunci. Tambahan ini hanya masuk data latih.
- **Pembersihan:** hapus nama akun, mention, tautan, nomor telepon, dan email sejak awal. Simpan tagar, emoji, dan tanda baca. Buang komentar kembar atau hampir kembar sebelum data dibagi.
- **Publikasi:** teks komentar tidak diunggah ke repo publik. Yang dipublikasikan adalah kode, panduan label, angka ringkasan, dan model. **[usulan]**

## 5. Pelabelan

Syahrial melabeli semuanya sendiri.

1. **Uji coba 100 komentar**, lalu perjelas panduan. Label ulang yang 100 itu dengan panduan baru.
2. **Labeli sisanya**, dicicil dengan urutan isu diacak.
3. **Label ulang 300 komentar acak** setelah jeda minimal dua minggu, tanpa melihat label pertama.
4. Hitung Cohen's kappa tiap label. Targetnya minimal **0,60**. Label di bawah target diperjelas definisinya lalu dilabeli ulang; jika tetap gagal, ciri itu dibuang.

Perkiraan waktu: 1.800 + 300 komentar x 20 detik = sekitar 12 jam. Kecepatan 20 detik adalah asumsi dan dicek pada uji coba.

Alatnya berupa halaman lokal sederhana: satu komentar per layar, tombol keyboard, simpan otomatis, ekspor CSV. Halaman tidak menampilkan tebakan AI, supaya label tidak terpengaruh.

**Keterbatasan yang wajib ditulis di website:** label dibuat satu orang. Pelabelan ulang mengecek konsistensi, tetapi tidak bisa mengungkap bias pribadi pelabel.

## 6. Menentukan tingkat

Aturan diperiksa berurutan. **[usulan]**

| Kondisi | Hasil |
|---|---|
| Kurang dari 5 kata, atau lebih dari separuh katanya tidak dikenal model | Tidak yakin |
| Model tidak cukup yakin soal arah | Tidak yakin |
| Kontra | Di luar lingkup alat ini |
| Netral | Tidak terlihat pola pro-pemerintah |
| Pro, tanpa ciri atau hanya pujian tanpa contoh | Rendah |
| Pro + serang pengkritik + minimal satu ciri lain | Tinggi |
| Pro + serang pengkritik saja, atau ada slogan/ajakan | Sedang |

Pujian tanpa contoh sengaja tidak menaikkan tingkat sendirian, karena pendukung tulus sangat sering menulis begitu. Ambang keyakinan model ditentukan dari data latih lewat validasi silang, tidak pernah dari data uji.

## 7. Pelatihan dan pengujian

- **Data uji:** satu isu utuh, dipilih sebelum pelatihan dan hanya dipakai sekali di akhir.
- **Memilih model:** validasi silang antarisu pada isu-isu latih: latih pada sebagian isu, uji pada isu yang disisihkan, lalu bergantian.
- **Model ringan:** satu pengklasifikasi untuk arah dan satu untuk tiap ciri. Fitur berupa kata dan potongan huruf.
- **IndoBERT menang jika** rata-rata macro-F1-nya lebih tinggi minimal **0,05** pada validasi antarisu. **[usulan]** Jika menang, rancangan server dan privasinya dibahas dulu sebelum ditayangkan.
- **Yang dilaporkan:** precision, recall, dan F1 tiap label, tabel salah tebak, rentang ketidakpastian, serta contoh kesalahan yang ditulis ulang.

### Batas layak tayang **[usulan]**
Diukur pada isu uji, dibandingkan dengan tingkat yang dihitung dari label manual:
- Dari komentar yang seharusnya "rendah", paling banyak **5%** diberi "tinggi".
- Dari semua komentar yang diberi "tinggi", minimal **80%** memang seharusnya "tinggi".

Pengukuran baru dianggap sah jika isu uji memuat minimal 50 komentar yang seharusnya "rendah" dan model memberi "tinggi" pada minimal 20 komentar. Jika kurang, tambah komentar acak dari isu uji yang sama sebelum hasilnya dinilai.

Jika gagal, tingkat "tinggi" tidak ditampilkan. Website boleh tayang berlabel "eksperimen" dengan tingkat tertinggi "sedang", atau data ditambah. Jika data uji sudah dipakai untuk mengambil keputusan perbaikan, pengujian berikutnya memakai isu baru.

## 8. Website

Dua halaman berbahasa Indonesia, nyaman di HP.

### Halaman pemeriksa
```
Tempel komentar:
[ Program ini luar biasa! Yang kritik cuma    ]
[ barisan sakit hati. #LanjutkanTerus         ]
                                   [ Periksa ]

Kemiripan dengan pola buzzer: TINGGI

Kenapa?
 - "barisan sakit hati"  -> menyerang pengkritik
 - "#LanjutkanTerus"     -> slogan/ajakan
 - Memuji tanpa contoh atau data

Ini bukan bukti bahwa penulisnya buzzer.
Pendukung yang tulus juga bisa menulis begini.

Cek sendiri: apakah akunnya baru? Apakah kalimat
yang sama muncul dari akun lain?
```

- Kata yang paling memengaruhi tiap ciri disorot. Untuk "pujian tanpa contoh" cukup kalimat penjelas, karena yang dinilai adalah hal yang tidak ada.
- Kalimat "bukan bukti" selalu tampil bersama hasil "sedang" dan "tinggi".
- Tidak ada persentase, kolom nama akun, atau tombol bagikan hasil.
- Komentar diproses di browser dan tidak disimpan atau dikirim. Statistik pengunjung, jika ada, tidak boleh memuat isi komentar.
- Panjang maksimal 1.000 karakter. Kolom kosong dan model gagal dimuat punya pesan yang jelas.

### Halaman "Cara kerja & keterbatasan"
Isinya: empat label, aturan tingkat, sumber data dan lisensi, hasil pengujian termasuk kegagalannya, siapa yang melabeli, alasan lingkupnya hanya buzzer pemerintah, dan kelemahan pada sindiran.

## 9. Teknis **[usulan]**

- **Model:** Python dan scikit-learn; IndoBERT dengan Hugging Face Transformers, dilatih di notebook ber-GPU (misalnya Google Colab) karena berat untuk laptop biasa.
- **Website:** Astro dan TypeScript, situs statis di Vercel, sama seperti portofolio yang sudah ada.
- **Penghubung:** model diekspor ke JSON dan dihitung ulang di TypeScript. Tes wajib memastikan hasil Python dan browser sama untuk kumpulan komentar contoh.
- **Repo:** terpisah dari portofolio, lalu ditautkan dari sana. Tanpa baris kontributor AI di commit atau PR.

## 10. Urutan kerja

1. Panduan label dan halaman pelabelan
2. Data terkumpul dan uji coba 100 komentar
3. Pelabelan penuh, lalu label ulang setelah dua minggu
4. Pelatihan, perbandingan, dan pengujian
5. Website

Website dikerjakan setelah model lolos batas layak tayang. Selama jeda dua minggu, tampilan boleh dirancang.

## 11. Diserahkan kepada pembangun

Detail visual, susunan folder, pengaturan model, bentuk file ekspor, dan kalimat akhir di website, selama tidak melanggar bagian 1, 6, dan 8.
