# PRD Backend: Data, Alat Label, dan Mesin Pemeriksa

Proyek: `suryakanta`
Rujukan utama: `docs/2026-12-24-suryakanta-design.md` ("rancangan"). Jika PRD ini bertentangan dengan rancangan, berhenti dan tanyakan ke Syahrial.

## 1. Peran backend di proyek ini

Versi pertama **tidak punya server, API, database, atau login**. Komentar pengguna diproses di browser dan tidak pernah dikirim. Pekerjaan backend adalah:

1. Menyiapkan data komentar yang bersih dan anonim.
2. Membuat alat pelabelan lokal untuk Syahrial.
3. Membuat **mesin pemeriksa**: pustaka TypeScript yang menjalankan model di browser.
4. Menyiapkan repo dan pemeriksaan otomatis (CI).

## 2. Susunan repo

```
docs/            rancangan, PRD, prompt, panduan label
data/            komentar dan label, TIDAK masuk git
alat-data/       skrip Python: impor, bersihkan, ambil sampel   (backend)
alat-label/      halaman pelabelan lokal                         (backend)
kontrak/         file contoh yang dipakai bersama                (backend)
mesin/           pustaka TypeScript pemeriksa                    (backend)
ml/              pelatihan dan ekspor model                      (ML)
web/             website Astro                                   (frontend)
```

Setiap agen hanya mengubah folder miliknya. Perubahan kontrak harus disetujui Syahrial.

## 3. Kebutuhan

### B1. Menyiapkan data
- Impor dari berkas yang diunduh Syahrial atau API resmi platform. Tidak ada scraping yang melanggar ketentuan platform.
- Isu pertama adalah MBG (dataset Kaggle di rancangan bagian 4). Untuk isu lain, ajukan kandidat berisi: sumber, lisensi atau ketentuan, jumlah, kondisi teks, dan risikonya. **Syahrial yang memilih isunya dan menentukan isu uji.**
- Hapus nama akun, mention, tautan, email, dan nomor telepon. Pertahankan tagar, emoji, huruf besar, dan tanda baca.
- Buang komentar kembar dan hampir kembar, termasuk yang muncul di isu berbeda.
- Ambil sampel acak per isu dengan seed tetap, kira-kira 450 per isu.
- Tambahan lewat kata kunci ditandai `kata_kunci` dan tidak boleh berasal dari isu uji.

### B2. Alat label
- Jalan lokal di laptop, tanpa internet dan akun.
- Satu komentar per layar beserta nama isunya. Semua label bisa diisi dengan keyboard.
- Simpan otomatis setelah tiap komentar, bisa ditutup dan dilanjutkan, bisa kembali memperbaiki.
- Menampilkan jumlah selesai dan rata-rata detik per komentar.
- Mendukung tiga putaran: `uji` (100 komentar), `1` (semua), `2` (300 komentar acak, paling cepat 14 hari setelah putaran `1` selesai).
- Pada putaran `2`, label sebelumnya tidak boleh terlihat.
- Tidak menampilkan tebakan model atau AI.
- Panduan label (`docs/panduan-label.md`, dibuat agen ML) bisa dibuka dari halaman ini.

### B3. Mesin pemeriksa
- Mengimplementasikan kontrak K3 dan aturan tingkat di bagian 5.
- Memuat `model.json` dari agen ML dan menghasilkan peluang yang sama dengan Python.
- Tidak mengirim, menyimpan, atau mencatat teks ke mana pun, termasuk `console`.
- Tidak bergantung pada framework tampilan.

### B4. Repo dan CI
- `.gitignore` menutup `data/` dan berkas mentah **sebelum commit pertama**.
- CI menjalankan tes `mesin/`, tes `ml/`, dan build `web/` tanpa membutuhkan isi `data/`.
- Commit atas nama Syahrial, tanpa baris kontributor AI.

## 4. Kontrak bersama

### K1. `data/komentar.csv` (dibuat backend, dipakai ML)
| Kolom | Isi |
|---|---|
| `id` | teks unik dan tetap |
| `isu` | misalnya `mbg` |
| `sumber` | nama dataset atau API |
| `teks` | komentar yang sudah dibersihkan |
| `asal` | `acak` atau `kata_kunci` |

### K2. `data/label.csv` (dari alat label, dipakai ML)
| Kolom | Isi |
|---|---|
| `id` | sama dengan K1 |
| `putaran` | `uji`, `1`, atau `2` |
| `arah` | `pro`, `kontra`, atau `netral` |
| `serang`, `slogan`, `pujian` | `1` atau `0` |
| `lewati` | `1` atau `0`; jika `1`, kolom label lain kosong |
| `waktu` | ISO 8601 |

Kedua berkas memakai UTF-8, dengan baris pertama berisi nama kolom.

### K3. Fungsi mesin (dibuat backend, dipakai frontend)

```ts
type Tingkat =
  | "rendah" | "sedang" | "tinggi"
  | "tidak_yakin" | "luar_lingkup" | "tanpa_pola";

type Ciri = "serang" | "slogan" | "pujian";

interface Alasan {
  ciri: Ciri;
  // posisi pada teks ASLI, satuan indeks string JavaScript;
  // maksimal 3, selalu kosong untuk "pujian"
  potongan: { awal: number; akhir: number }[];
}

interface Hasil {
  tingkat: Tingkat;
  sebab?: "terlalu_pendek" | "kata_asing" | "arah_ragu"; // hanya untuk tidak_yakin
  alasan: Alasan[]; // hanya terisi jika arahnya pro
}

function muatModel(url: string): Promise<Model>; // melempar GagalMuatModel
function periksa(teks: string, model: Model): Hasil; // melempar TeksTidakValid
```

- `periksa` menolak teks kosong dan teks lebih dari 1.000 karakter.
- `Hasil` sengaja tidak memuat peluang, supaya tidak ada persentase yang tampil di website.
- Jika `alasan` ada tetapi kata pemicunya tidak jelas, `potongan` boleh kosong.

### K4. `ml/ekspor/model.json` dan `ml/ekspor/contoh-uji.json`
Dibuat agen ML. Rinciannya di `docs/prd-ml.md` bagian 5.

### K5. `kontrak/kasus-tingkat.json` (dibuat backend, dipakai mesin dan ML)
Memuat seluruh 24 kombinasi arah x serang x slogan x pujian beserta tingkat yang benar. Kode Python dan TypeScript wajib lulus kasus yang sama.

## 5. Aturan tingkat

Diperiksa berurutan, berhenti pada aturan pertama yang cocok:

1. Kurang dari 5 kata: `tidak_yakin` / `terlalu_pendek`
2. Lebih dari separuh kata tidak dikenal: `tidak_yakin` / `kata_asing`
3. Peluang arah tertinggi di bawah ambang: `tidak_yakin` / `arah_ragu`
4. Kontra: `luar_lingkup`
5. Netral: `tanpa_pola`
6. Pro, `serang`, dan (`slogan` atau `pujian`): `tinggi`
7. Pro dan (`serang` atau `slogan`): `sedang`
8. Pro lainnya: `rendah`

Jika `mode` di `model.json` bernilai `eksperimen`, hasil `tinggi` diturunkan menjadi `sedang`.

## 6. Kriteria selesai

- [ ] Tidak ada nama akun, mention, tautan, email, atau nomor telepon pada pemeriksaan otomatis dan pada 100 baris acak yang dibaca manual.
- [ ] Alat label tidak kehilangan label setelah browser ditutup paksa.
- [ ] Ekspor alat label sesuai K2 dan bisa dibaca kode ML.
- [ ] Mesin lulus 24 kasus K5.
- [ ] Selisih peluang mesin dan Python paling besar 0,000001 pada semua `contoh-uji.json`.
- [ ] Posisi potongan benar pada teks yang memuat emoji, huruf besar, dan baris baru.
- [ ] Tes membuktikan `periksa` tidak membuat permintaan jaringan.
- [ ] Riwayat git tidak memuat teks komentar asli.

## 7. Di luar lingkup

Server, database, akun pengguna, API publik, pengecekan banyak komentar, pengecekan akun atau tautan, dan server IndoBERT.
