# Mesin pemeriksa

Pustaka TypeScript yang menjalankan model di browser. Kontraknya K3 di `docs/prd-backend.md`; perhitungannya mengikuti `ml/PRAPROSES.md`.

```ts
import { muatModel, periksa } from "suryakanta-mesin";

const model = await muatModel("/model.json"); // melempar GagalMuatModel
const hasil = periksa(teks, model); // melempar TeksTidakValid
```

- `periksa` tidak mengirim, menyimpan, atau mencatat teks. Permintaan jaringan hanya terjadi di `muatModel`.
- `TeksTidakValid.sebab` bernilai `kosong` atau `terlalu_panjang`.
- Potongan dalam satu ciri tidak bertumpuk dan urut dari awal teks. Potongan dari ciri yang berbeda **bisa** bertumpuk.
- Sumbernya TypeScript tanpa langkah build. Bundler seperti Vite bisa langsung memakainya.

## Cara potongan dipilih

Sumbangan tiap kata dihitung dari bobot model. Kata yang sumbangannya minimal seperempat dari kata terkuat dipakai, lalu kata bersebelahan dalam satu kalimat digabung. Paling banyak tiga potongan terkuat yang ditampilkan.

## Menguji

```
npm ci
npm run periksa-tipe
npm test
```

`tes/contoh/` berisi model kecil dari data karangan, bukan model sungguhan dan tidak boleh ditayangkan. Setelah `ml/ekspor/` ada, tes yang sama otomatis dijalankan pada model asli.
