# Alat data

Skrip untuk menyiapkan `data/komentar.csv`. Dijalankan di laptop, cukup dengan Python 3.10 ke atas. Isi komentar tidak pernah ditampilkan di terminal.

1. Simpan berkas mentah (CSV atau XLSX) di `data/mentah/`, lalu lihat nama kolomnya:
   ```
   python3 alat-data/impor.py data/mentah/mbg.csv --lihat-kolom
   ```
2. Impor dan bersihkan. Ulangi untuk tiap isu:
   ```
   python3 alat-data/impor.py data/mentah/mbg.csv --isu mbg --sumber "nama dataset" --kolom-teks NAMA_KOLOM --kolom-akun NAMA_KOLOM
   ```
   Tambahkan `--pemisah ';'` jika kolomnya dipisah titik koma.
3. Isi `isu_uji` di `pengaturan.json` setelah dipilih Syahrial.
4. Ambil sampel, 450 per isu:
   ```
   python3 alat-data/sampel.py
   ```
5. Periksa, lalu baca `data/periksa-100.txt`:
   ```
   python3 alat-data/periksa.py
   ```

Menambah komentar acak dari satu isu: `sampel.py --isu mbg --jumlah 600`. Menambah lewat kata kunci: `sampel.py --isu mbg --kata-kunci "kata satu" "kata dua" --jumlah 50`. Baris yang sudah ada tidak pernah diubah atau dibuang.

## Yang dibuang

- Mention, tautan, email, nomor telepon, NIK, dan nama akun berbentuk khas (berisi angka, titik, atau garis bawah) jika `--kolom-akun` diisi.
- Komentar kosong, kurang dari 5 kata, atau lebih dari 1.000 karakter. Mesin tidak menilai komentar seperti itu. Akibatnya, hasil uji hanya berlaku untuk komentar 5 kata ke atas.
- Komentar kembar dan yang potongan tiga hurufnya sama minimal 85%, termasuk antarisu.

## Yang tidak bisa dikenali otomatis

Nama orang tanpa `@`, sisa nama tampilan setelah mention (misalnya kata kedua pada nama yang memakai spasi), dan nomor yang ditulis dengan huruf. Karena itu 100 baris acak tetap dibaca manual.
