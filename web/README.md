# Website Suryakanta

Tiga halaman statis dengan Astro: halaman awal (`/`), pemeriksa (`/periksa`), dan cara kerja (`/cara-kerja`). Pemeriksaan sepenuhnya memakai `mesin/`. Ukuran desain ada di [DESAIN.md](DESAIN.md).

```
npm ci
npm run dev            # http://localhost:4321
npm run periksa-tipe
npm test
npm run test:browser   # sekali saja sebelumnya: npx playwright install chromium
```

## Model dan hasil uji

Keduanya dibaca saat build dari `ml/ekspor/`. Selama `model.json` belum ada, dipakai model karangan dari `mesin/tes/contoh/`, dan semua halaman menampilkan "Versi percobaan".

Build di Vercel sengaja gagal sampai `model.json` dan `ringkasan-hasil.json` yang asli ada. Tes selalu memakai berkas karangan.

## Menjaga komentar tetap pribadi

- Kolom komentar tidak punya `name` dan tidak berada di dalam form, jadi isinya tidak bisa masuk URL.
- Pemeriksa ejaan dan isian otomatis dimatikan, karena sebagian browser mengirim teksnya ke server.
- Komentar ditampilkan sebagai teks, tidak pernah sebagai HTML.
- `vercel.json` hanya mengizinkan sambungan ke situs ini sendiri. Tes berjalan dengan header yang sama.

## Mengganti logo

Ganti `src/komponen/Logo.astro` dan `public/favicon.svg`. Tulisan "Suryakanta" di sampingnya memakai huruf judul biasa.

## Menyiapkan Vercel

Root Directory: `web`, dengan "Include source files outside of the Root Directory" aktif karena build membaca `mesin/` dan `ml/`. Jangan ditayangkan sebelum disetujui Syahrial.
