import type { Potongan } from "./kontrak.ts";
import type { Kata } from "./praproses.ts";

const MAKS_POTONGAN = 3;
/** Kata dan potongan yang sumbangannya di bawah bagian ini dari yang terkuat tidak disorot. */
const BAGIAN_MINIMAL = 0.25;
const PEMISAH_KALIMAT = /[.!?\n]/;

/** Memilih potongan teks asli yang paling mendorong sebuah ciri, urut dari awal teks. */
export function pilihPotongan(teks: string, kata: readonly Kata[], sumbangan: readonly number[]): Potongan[] {
  const terkuat = Math.max(0, ...sumbangan);
  if (terkuat === 0) return [];

  const potongan: (Potongan & { nilai: number })[] = [];
  let terbuka: (Potongan & { nilai: number }) | undefined;
  for (const [i, k] of kata.entries()) {
    const nilai = sumbangan[i]!;
    if (nilai < BAGIAN_MINIMAL * terkuat) {
      terbuka = undefined;
    } else if (terbuka && !PEMISAH_KALIMAT.test(teks.slice(terbuka.akhir, k.awal))) {
      terbuka.akhir = k.akhir;
      terbuka.nilai += nilai;
    } else {
      terbuka = { awal: k.awal, akhir: k.akhir, nilai };
      potongan.push(terbuka);
    }
  }
  const batas = BAGIAN_MINIMAL * Math.max(...potongan.map((p) => p.nilai));
  return potongan
    .filter((p) => p.nilai >= batas)
    .sort((a, b) => b.nilai - a.nilai)
    .slice(0, MAKS_POTONGAN)
    .sort((a, b) => a.awal - b.awal)
    .map(({ awal, akhir }) => ({ awal, akhir }));
}
