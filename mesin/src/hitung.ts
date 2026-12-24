import type { Arah, Ciri } from "./kontrak.ts";
import { type Blok, type Garis, type Model, SEMUA_CIRI } from "./model.ts";
import type { Kata } from "./praproses.ts";

/** Satu istilah yang ada di model, beserta kata-kata yang memuatnya. */
interface Fitur {
  indeks: number;
  nilai: number;
  /** Urutan kata untuk tiap kemunculan istilah. */
  muncul: number[][];
}

export interface Peluang extends Record<Ciri, number> {
  arah: Record<Arah, number>;
}

function* istilahKata(kata: readonly Kata[], [awal, akhir]: Blok["ngram"]): Generator<[string, number[]]> {
  for (let n = awal; n <= akhir; n++) {
    for (let i = 0; i + n <= kata.length; i++) {
      const urutan = Array.from({ length: n }, (_, j) => i + j);
      yield [urutan.map((u) => kata[u]!.isi).join(" "), urutan];
    }
  }
}

function* istilahHuruf(kata: readonly Kata[], [awal, akhir]: Blok["ngram"]): Generator<[string, number[]]> {
  for (const [u, { isi }] of kata.entries()) {
    const berbatas = ` ${isi} `;
    for (let n = awal; n <= akhir; n++) {
      for (let i = 0; i + n <= berbatas.length; i++) yield [berbatas.slice(i, i + n), [u]];
    }
  }
}

function tfidf(istilah: Iterable<[string, number[]]>, blok: Blok, geser: number): Fitur[] {
  const muncul = new Map<number, number[][]>();
  for (const [teks, urutan] of istilah) {
    const i = blok.posisi.get(teks);
    if (i === undefined) continue;
    const daftar = muncul.get(i);
    if (daftar) daftar.push(urutan);
    else muncul.set(i, [urutan]);
  }
  const fitur = [...muncul].map(([i, m]) => ({ indeks: geser + i, nilai: m.length * blok.idf[i]!, muncul: m }));
  const panjang = Math.sqrt(fitur.reduce((jumlah, f) => jumlah + f.nilai ** 2, 0));
  if (panjang === 0) return [];
  for (const f of fitur) f.nilai /= panjang;
  return fitur;
}

export function hitungFitur(kata: readonly Kata[], model: Model): Fitur[] {
  return [
    ...tfidf(istilahKata(kata, model.kata.ngram), model.kata, 0),
    ...tfidf(istilahHuruf(kata, model.huruf.ngram), model.huruf, model.kata.idf.length),
  ];
}

function skor(garis: Garis, fitur: readonly Fitur[]): number {
  return fitur.reduce((jumlah, f) => jumlah + garis.bobot[f.indeks]! * f.nilai, garis.intercept);
}

export function hitungPeluang(fitur: readonly Fitur[], model: Model): Peluang {
  const skorArah = model.arah.map((g) => skor(g, fitur));
  const terbesar = Math.max(...skorArah);
  const eksponen = skorArah.map((s) => Math.exp(s - terbesar));
  const jumlah = eksponen.reduce((a, b) => a + b, 0);
  const arah = Object.fromEntries(model.arah.map((g, i) => [g.kelas, eksponen[i]! / jumlah]));
  const ciri = Object.fromEntries(
    SEMUA_CIRI.map((c) => [c, 1 / (1 + Math.exp(-skor(model.ciri[c], fitur)))]),
  );
  return { arah, ...ciri } as Peluang;
}

/** Seberapa besar tiap kata mendorong satu ciri ke arah "ya". */
export function sumbanganKata(fitur: readonly Fitur[], garis: Garis, jumlahKata: number): number[] {
  const hasil = new Array<number>(jumlahKata).fill(0);
  for (const f of fitur) {
    const perMuncul = (garis.bobot[f.indeks]! * f.nilai) / f.muncul.length;
    for (const urutan of f.muncul) {
      for (const u of urutan) hasil[u]! += perMuncul / urutan.length;
    }
  }
  return hasil;
}
