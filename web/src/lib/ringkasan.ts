import type { Arah, Ciri, Mode } from "suryakanta-mesin";

/** Bentuk ml/ekspor/ringkasan-hasil.json, ditulis oleh uji_akhir di ml/suryakanta_ml/alur.py. */
export interface Ringkasan {
  versi: string;
  tanggal_uji: string;
  mode: Mode;
  isu_uji: string;
  jumlah: Record<string, { total: number }>;
  kappa: Record<Label, { nilai: number | null; n: number }>;
  label: Record<Label, { kelas: Record<string, Ukuran>; macro_f1: number }>;
  rendah_jadi_tinggi: Proporsi;
  presisi_tinggi: Proporsi;
  tidak_yakin: Proporsi;
  memenuhi_batas: boolean;
}

export type Label = "arah" | Ciri;

interface Ukuran {
  precision: number;
  recall: number;
  f1: number;
  jumlah: number;
}

export interface Proporsi {
  k: number;
  n: number;
  nilai: number;
  rentang: [number, number];
}

const NAMA_ISU: Record<string, string> = {
  mbg: "Makan Bergizi Gratis",
  ikn: "Ibu Kota Nusantara",
  efisiensi: "Efisiensi anggaran",
  kopdes: "Koperasi Desa Merah Putih",
};

export const namaIsu = (id: string) => NAMA_ISU[id] ?? id;

const angka = (digit: number) =>
  new Intl.NumberFormat("id-ID", { minimumFractionDigits: digit, maximumFractionDigits: digit });

export const persen = (nilai: number) => `${angka(1).format(nilai * 100)}%`;
export const desimal = (nilai: number | null) =>
  nilai === null ? "tidak bisa dihitung" : angka(2).format(nilai);
export const bulat = (nilai: number) => angka(0).format(nilai);

export const tulisProporsi = ({ k, n, nilai }: Proporsi) =>
  `${persen(nilai)} (${bulat(k)} dari ${bulat(n)})`;
export const tulisRentang = ({ rentang: [bawah, atas] }: Proporsi) =>
  `${persen(bawah)} sampai ${persen(atas)}`;

export const tanggal = (iso: string) =>
  new Intl.DateTimeFormat("id-ID", { dateStyle: "long", timeZone: "Asia/Jakarta" }).format(
    new Date(iso),
  );

const KELAS: readonly [Label, Arah | "1", string][] = [
  ["arah", "pro", "Arah: mendukung"],
  ["arah", "kontra", "Arah: mengkritik"],
  ["arah", "netral", "Arah: netral atau tidak jelas"],
  ["serang", "1", "Menyerang pengkritik"],
  ["slogan", "1", "Slogan atau ajakan"],
  ["pujian", "1", "Pujian tanpa contoh"],
];

export const barisLabel = (r: Ringkasan) =>
  KELAS.map(([label, kelas, nama]) => ({ nama, ...r.label[label].kelas[kelas]! }));

export const barisKappa = (r: Ringkasan) =>
  (
    [
      ["arah", "Arah"],
      ["serang", "Menyerang pengkritik"],
      ["slogan", "Slogan atau ajakan"],
      ["pujian", "Pujian tanpa contoh"],
    ] as const
  ).map(([label, nama]) => ({ nama, ...r.kappa[label] }));
