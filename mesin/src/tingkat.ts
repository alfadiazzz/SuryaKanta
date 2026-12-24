import type { Arah, Ciri, Mode, Sebab, Tingkat } from "./kontrak.ts";

const MIN_KATA = 5;

export interface Dugaan extends Record<Ciri, boolean> {
  arah: Arah;
}

export interface Keyakinan {
  jumlahKata: number;
  jumlahKataAsing: number;
  /** Peluang arah yang tertinggi. */
  peluangArah: number;
  ambangArah: number;
}

/** Aturan 1 sampai 3 di docs/prd-backend.md bagian 5. */
export function sebabTidakYakin(k: Keyakinan): Sebab | undefined {
  if (k.jumlahKata < MIN_KATA) return "terlalu_pendek";
  if (k.jumlahKataAsing * 2 > k.jumlahKata) return "kata_asing";
  if (k.peluangArah < k.ambangArah) return "arah_ragu";
  return undefined;
}

/** Aturan 4 sampai 8, lalu penurunan untuk mode eksperimen. */
export function tentukanTingkat(d: Dugaan, mode: Mode): Tingkat {
  if (d.arah === "kontra") return "luar_lingkup";
  if (d.arah === "netral") return "tanpa_pola";
  if (d.serang && (d.slogan || d.pujian)) return mode === "eksperimen" ? "sedang" : "tinggi";
  if (d.serang || d.slogan) return "sedang";
  return "rendah";
}
