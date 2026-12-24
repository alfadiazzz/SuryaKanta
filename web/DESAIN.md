# Desain website

## Pilihan

- Referensi: gabungan The Pudding (isi yang bergerak menjelaskan) dan iA Writer (tanda langsung di dalam kalimat). Yang ditiru hanya gayanya.
- Arah: **Lensa**. Kaca pembesar bergerak di atas komentar, sesuai arti nama Suryakanta.
- Warna: **Kabut**. Dipilih dias pada 25 Desember 2026.
- Logo dan halaman awal: disetujui dias pada 25 Desember 2026. [Desainnya di Figma](https://www.figma.com/design/ZsEobYQyHfDnI18qZuEYVd). Matahari terbit di dalam kaca pembesar; garis di bawahnya adalah baris teks yang dibaca.

## Ukuran

| Bagian | Nilai |
|---|---|
| Huruf judul | Funnel Display 600 dan 700, jarak huruf -0,05em sampai -0,02em |
| Huruf isi | Funnel Sans 400 sampai 600, dasar 18px, baris 1,5 |
| Lebar | isi maksimal 1.296px, nyaman mulai 360px |
| Tepi | 5,6% lebar layar, antara 20px dan 72px |
| Lengkung | panel 22 sampai 36px, pita 28 sampai 48px |
| Lensa | jari-jari 56 sampai 128px, perbesaran 1,4 kali; di halaman awal 82 sampai 166px |
| Ukuran komentar | empat tingkat menurut panjang: 100, 260, 520, dan 1.000 karakter |

| Warna | Nilai | Dipakai untuk |
|---|---|---|
| Kabut | `#dfe6ea` | latar |
| Tinta | `#13212b` | teks dan tombol |
| Laut | `#17384c` | peringatan sedang dan tinggi, keterbatasan |
| Kuning | `#ffd23f` | menyerang pengkritik |
| Tinta redup | `#4d606d` | keterangan kecil dan komentar di luar lensa halaman awal |
| Biru muda | `#8cc7f0` | slogan atau ajakan |
| Galat | `#8a2c12` | pesan kesalahan |

Warna tidak pernah jadi satu-satunya penanda: tingkat selalu ditulis, dan tiap alasan mengutip katanya.

## Gerakan

Hanya lensa yang bergerak: ke kata pemicu saat hasil muncul atau kutipan ditekan, dan mengikuti kursor atau jari. Lensa bisa disembunyikan. Jika pengguna meminta gerakan dikurangi, lensa langsung berpindah tanpa animasi.

## Penyesuaian dari PRD

Pemeriksa pindah dari `/` ke `/periksa` karena halaman awal ditambahkan. Slogan besarnya ikut pindah ke halaman awal supaya kolom teks langsung terlihat.

Hasil menggantikan kolom teks, bukan muncul di bawahnya, supaya komentar tidak tampil dua kali di HP. "Ubah teks" mengembalikan kolom beserta isinya, dan hasil lama dihapus.

## Penyesuaian dari Figma

- Di HP, ikon penutup diletakkan di bawah tombol. Di Figma ikon itu masih menimpanya.
- Contoh hasil di halaman awal menjadi "Kemiripan sedang" pada mode eksperimen, karena mesin tidak pernah memberi "tinggi" di mode itu.
