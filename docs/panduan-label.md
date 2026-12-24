# Panduan Label Suryakanta

Versi: 0.2 (belum dipakai pada uji coba)

Semua contoh di sini karangan, bukan komentar asli orang.

## 1. Aturan umum

1. Nilai **teksnya**, bukan orangnya. Jangan menebak apakah penulisnya buzzer, dan jangan membuka akunnya.
2. Pakai hanya teks komentar dan nama isunya. Jangan meminta pendapat AI.
3. Isi keempat label secara terpisah. Ciri `serang`, `slogan`, dan `pujian` tetap diisi walaupun arahnya kontra atau netral.
4. Kalau ragu soal arah, pilih `netral`. Kalau ragu soal ciri, pilih `tidak`.
5. Komentar pendek tetap dilabeli selama maksudnya jelas.
6. Jangan mengubah label supaya jumlahnya seimbang.

**"Pemerintah"** berarti pemerintah pusat yang sedang menjabat: presiden, wakil presiden, kementerian/lembaga, dan program nasionalnya. DPR, pemerintah daerah, dan partai tidak termasuk, kecuali komentarnya juga membela pemerintah pusat.

## 2. Urutan mengisi

1. Bisa dipahami, berbahasa Indonesia, dan bukan spam? Jika tidak, pilih `lewati` dan selesai.
2. Komentar ini mendukung atau menentang pemerintah? Isi `arah`.
3. Ada orang yang direndahkan karena mengkritik? Isi `serang`.
4. Ada tagar kampanye, yel, atau ajakan? Isi `slogan`.
5. Ada pujian, dan pujiannya tanpa alasan konkret? Isi `pujian`.

## 3. Kapan memilih "lewati"

- Maksudnya tidak bisa dipahami: "wkwk yg itu tuh"
- Seluruhnya atau hampir seluruhnya bukan bahasa Indonesia, termasuk bahasa daerah.
- Spam atau jualan: "Butuh dana cepat? Cek bio"
- Hanya emoji atau tanda baca: "👍👍👍"

Bahasa campuran **tidak** dilewati selama maksudnya bisa dipahami.

## 4. Label `arah`

Pertanyaannya: apakah komentar ini jelas mendukung atau menentang pemerintah atau programnya?

| Nilai | Contoh | Alasan |
|---|---|---|
| pro | "Program ini harus jalan terus, anak-anak butuh." | Jelas mendukung |
| pro | "Setuju sama kebijakan menteri kali ini." | Jelas mendukung |
| pro | "Yang protes itu cuma iri, programnya sudah benar." | Membela program |
| kontra | "Anggaran segini mending buat gaji guru." | Menolak program |
| kontra | "Stop saja programnya, banyak yang bocor." | Jelas menentang |
| kontra | "Menterinya tidak becus mengurus ini." | Menentang pejabat pusat |
| netral | "Sekolah di desa saya kapan dapat ya?" | Hanya bertanya |
| netral | "Menunya apa hari ini?" | Tidak ada sikap |
| netral | "Bupatinya kerja bagus." | Pemerintah daerah, bukan pusat |

**Kasus sulit**

- "Programnya bagus, tapi pembagiannya sering telat. Semoga diperbaiki." → `pro`. Ada kritik, tetapi ia ingin programnya berlanjut.
- "Niatnya bagus, pelaksanaannya kacau." → `netral`. Pujian dan kritiknya seimbang, tanpa sikap akhir.
- "Yang kritik lebay deh." → `netral`. Mengejek pengkritik belum tentu mendukung pemerintah. `serang` tetap `ya`.

## 5. Label `serang` (menyerang pengkritik)

Pertanyaannya: apakah komentar ini merendahkan **orang** yang mengkritik pemerintah? Membantah **isi** kritiknya bukan serangan.

| Nilai | Contoh | Alasan |
|---|---|---|
| ya | "Barisan sakit hati belum bisa move on." | Mengejek pengkritik |
| ya | "Yang protes pasti kurang piknik." | Merendahkan orangnya |
| ya | "Otaknya dipakai dulu sebelum mengkritik." | Menghina pengkritik |
| tidak | "Kritiknya keliru, dananya bukan dari pos itu." | Membantah isi |
| tidak | "Saya tidak setuju dengan pendapat ini." | Berbeda pendapat |
| tidak | "Menterinya bodoh." | Menghina pejabat, bukan pengkritik |

**Kasus sulit**

- "Datanya salah, baca lagi. Dasar tukang nyinyir!" → `ya`. Ada bantahan, tetapi ada juga hinaan.
- "Yang kritik sudah menyumbang apa buat negara?" → `ya`. Yang dipersoalkan orangnya, bukan isi kritiknya.
- "Yang membela pemerintah dibayar semua." → `tidak`. Yang diserang pendukung, bukan pengkritik.

## 6. Label `slogan` (slogan atau ajakan)

Pertanyaannya: apakah ada tagar kampanye, yel, atau ajakan mendukung?

| Nilai | Contoh | Alasan |
|---|---|---|
| ya | "#DukungProgramIni sampai tuntas" | Tagar kampanye |
| ya | "Ayo kita kawal dan dukung bersama!" | Mengajak orang lain |
| ya | "Lanjutkan! Lanjutkan!" | Yel |
| tidak | "Tadi dapat nasi sama telur #MBG" | Tagar topik biasa |
| tidak | "Saya mendukung program ini." | Pendapat sendiri, tidak mengajak |
| tidak | "Semoga lancar ya." | Harapan biasa |

**Kasus sulit**

- "Semangat terus, Pak!" → `tidak`. Menyemangati pejabat, bukan mengajak orang lain.
- "#MBG #IndonesiaMaju" → `ya`. Tagar pertama hanya topik, tetapi tagar kedua berupa slogan.
- "#TolakProgramIni" → `ya`. Bentuknya tagar kampanye, walaupun arahnya kontra.

## 7. Label `pujian` (pujian tanpa contoh)

Pertanyaannya: apakah komentar ini memuji pemerintah, pejabat, atau programnya **tanpa satu pun** pengalaman, contoh, atau data? Jika tidak ada pujian sama sekali, isi `tidak`.

| Nilai | Contoh | Alasan |
|---|---|---|
| ya | "Luar biasa, pemerintah memang hebat!" | Tidak ada alasan |
| ya | "Program terbaik sepanjang masa." | Tidak ada alasan |
| ya | "Keren banget kerjanya, mantap!" | Tidak ada alasan |
| tidak | "Bagus, anak saya jadi mau sarapan." | Ada pengalaman |
| tidak | "Mantap, sekolah di kampung kami sudah dapat sejak Senin." | Ada contoh |
| tidak | "Saya setuju programnya diteruskan." | Mendukung, tetapi tidak memuji |

**Kasus sulit**

- "Bagus karena bermanfaat bagi rakyat." → `ya`. Kata "karena" ada, tetapi alasannya terlalu umum.
- "Programnya keren, tapi nasi di sekolah anak saya pernah basi." → `ya`. Contohnya mendukung kritik, bukan pujiannya.

## 8. Sindiran, bahasa campuran, dan komentar bercampur

**Sindiran.** Ikuti maksudnya jika petunjuknya ada di dalam teks. Jika tidak ada petunjuk, ikuti arti biasa kalimatnya. Pujian yang jelas menyindir bukan pujian.

**Bahasa campuran.** Nilai maknanya seperti biasa.

**Mengkritik sekaligus memuji.** Tentukan `arah` dari sikap akhirnya. Jika tidak ada sikap akhir, pilih `netral`.

| Contoh | arah | serang | slogan | pujian | Catatan |
|---|---|---|---|---|---|
| "Hebat sekali, baru seminggu sudah ada yang keracunan." | kontra | tidak | tidak | tidak | Sindiran, petunjuknya "keracunan" |
| "Wah hebat ya pemerintah kita." | pro | tidak | tidak | ya | Mungkin sindiran, tetapi tanpa petunjuk |
| "Programnya so good, proud banget!" | pro | tidak | tidak | ya | Bahasa campuran |
| "Haters gonna hate, yang penting rakyat kenyang." | pro | ya | tidak | tidak | Bahasa campuran, mengejek pengkritik |
| "Idenya hebat, tapi lebih baik dihentikan dulu." | kontra | tidak | tidak | ya | Memuji, tetapi sikap akhirnya menolak |
| "Luar biasa! Yang kritik cuma barisan sakit hati. #LanjutkanTerus" | pro | ya | ya | ya | Semua ciri ada |

## 9. Catatan perubahan

| Versi | Perubahan |
|---|---|
| 0.1 | Draf pertama, sebelum uji coba 100 komentar |
| 0.2 | Empat aturan tambahan disetujui: emoji saja dilewati, mengejek pengkritik belum tentu pro, tagar penolakan dihitung slogan, dan contoh pada bagian kritik tidak membatalkan `pujian` |
