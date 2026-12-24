import type { Alasan, Ciri } from "suryakanta-mesin";

export interface Bagian {
  teks: string;
  ciri: Ciri[];
}

/**
 * Membagi teks asli menurut potongan yang disorot. Potongan dari ciri berbeda
 * bisa bertumpuk, jadi satu bagian bisa memuat lebih dari satu ciri.
 */
export function bagiTeks(teks: string, alasan: readonly Alasan[]): Bagian[] {
  const potongan = alasan.flatMap(({ ciri, potongan }) =>
    potongan.map(({ awal, akhir }) => ({ ciri, awal, akhir })),
  );
  const batas = [...new Set([0, teks.length, ...potongan.flatMap((p) => [p.awal, p.akhir])])].sort(
    (a, b) => a - b,
  );
  return batas.slice(1).map((akhir, i) => {
    const awal = batas[i]!;
    return {
      teks: teks.slice(awal, akhir),
      ciri: potongan.filter((p) => p.awal <= awal && p.akhir >= akhir).map((p) => p.ciri),
    };
  });
}
