/** Tipe pada kontrak K3 di docs/prd-backend.md. */

export type Tingkat =
  | "rendah"
  | "sedang"
  | "tinggi"
  | "tidak_yakin"
  | "luar_lingkup"
  | "tanpa_pola";

export type Ciri = "serang" | "slogan" | "pujian";

export type Sebab = "terlalu_pendek" | "kata_asing" | "arah_ragu";

export interface Potongan {
  awal: number;
  akhir: number;
}

export interface Alasan {
  ciri: Ciri;
  /** Posisi pada teks asli; maksimal 3, selalu kosong untuk "pujian". */
  potongan: Potongan[];
}

export interface Hasil {
  tingkat: Tingkat;
  /** Hanya untuk tidak_yakin. */
  sebab?: Sebab;
  /** Hanya terisi jika arahnya pro. */
  alasan: Alasan[];
}

export type Arah = "pro" | "kontra" | "netral";
export type Mode = "penuh" | "eksperimen";

export const MAKS_KARAKTER = 1000;

export class TeksTidakValid extends Error {
  override name = "TeksTidakValid";
  readonly sebab: "kosong" | "terlalu_panjang";

  constructor(sebab: "kosong" | "terlalu_panjang") {
    super(sebab === "kosong" ? "Teks kosong." : `Teks lebih dari ${MAKS_KARAKTER} karakter.`);
    this.sebab = sebab;
  }
}

export class GagalMuatModel extends Error {
  override name = "GagalMuatModel";
}

export function pastikanTeksValid(teks: string): void {
  if (teks.trim() === "") throw new TeksTidakValid("kosong");
  if (teks.length > MAKS_KARAKTER) throw new TeksTidakValid("terlalu_panjang");
}
