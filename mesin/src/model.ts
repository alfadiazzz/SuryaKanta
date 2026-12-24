import { type Arah, type Ciri, GagalMuatModel, type Mode } from "./kontrak.ts";
import { VERSI_PRAPROSES } from "./praproses.ts";

export const SEMUA_CIRI: readonly Ciri[] = ["serang", "slogan", "pujian"];
const SEMUA_ARAH: readonly Arah[] = ["pro", "kontra", "netral"];

export interface Blok {
  ngram: readonly [number, number];
  posisi: ReadonlyMap<string, number>;
  idf: readonly number[];
}

export interface Garis {
  bobot: readonly number[];
  intercept: number;
}

export interface Model {
  versi: string;
  mode: Mode;
  kata: Blok;
  huruf: Blok;
  kataDikenal: ReadonlySet<string>;
  arah: readonly (Garis & { kelas: Arah })[];
  ciri: Readonly<Record<Ciri, Garis>>;
  ambang: Readonly<Record<Ciri | "arah", number>>;
}

function pastikan(syarat: boolean, bagian: string): asserts syarat {
  if (!syarat) throw new GagalMuatModel(`Isi model tidak sah: ${bagian}.`);
}

function objek(nilai: unknown, bagian: string): Record<string, unknown> {
  pastikan(typeof nilai === "object" && nilai !== null && !Array.isArray(nilai), bagian);
  return nilai as Record<string, unknown>;
}

function angka(nilai: unknown, bagian: string): number {
  pastikan(typeof nilai === "number" && Number.isFinite(nilai), bagian);
  return nilai;
}

function daftarAngka(nilai: unknown, panjang: number, bagian: string): number[] {
  pastikan(Array.isArray(nilai) && nilai.length === panjang, bagian);
  return nilai.map((n) => angka(n, bagian));
}

function daftarTeks(nilai: unknown, bagian: string): string[] {
  pastikan(Array.isArray(nilai) && nilai.every((n) => typeof n === "string"), bagian);
  return nilai;
}

function bacaBlok(nilai: unknown, bagian: string): Blok {
  const b = objek(nilai, bagian);
  const istilah = daftarTeks(b.istilah, `${bagian}.istilah`);
  const [awal, akhir] = daftarAngka(b.ngram, 2, `${bagian}.ngram`) as [number, number];
  return {
    ngram: [awal, akhir],
    posisi: new Map(istilah.map((t, i) => [t, i])),
    idf: daftarAngka(b.idf, istilah.length, `${bagian}.idf`),
  };
}

/** Memeriksa isi model.json (kontrak K4) dan menyiapkannya untuk dipakai berulang. */
export function siapkanModel(mentah: unknown): Model {
  const m = objek(mentah, "bukan objek");
  pastikan(m.praproses === VERSI_PRAPROSES, "versi praproses berbeda");
  pastikan(m.mode === "penuh" || m.mode === "eksperimen", "mode");
  pastikan(typeof m.versi === "string", "versi");
  const kata = bacaBlok(m.kata, "kata");
  const huruf = bacaBlok(m.huruf, "huruf");
  const ukuran = kata.idf.length + huruf.idf.length;

  const a = objek(m.arah, "arah");
  const kelas = daftarTeks(a.kelas, "arah.kelas") as Arah[];
  pastikan(kelas.length === 3 && SEMUA_ARAH.every((k) => kelas.includes(k)), "arah.kelas");
  const intercept = daftarAngka(a.intercept, 3, "arah.intercept");
  pastikan(Array.isArray(a.bobot) && a.bobot.length === 3, "arah.bobot");
  const bobot = a.bobot.map((b) => daftarAngka(b, ukuran, "arah.bobot"));

  const garis = (nama: Ciri): Garis => {
    const g = objek(m[nama], nama);
    return {
      bobot: daftarAngka(g.bobot, ukuran, `${nama}.bobot`),
      intercept: angka(g.intercept, `${nama}.intercept`),
    };
  };
  const t = objek(m.ambang, "ambang");
  return {
    versi: m.versi,
    mode: m.mode,
    kata,
    huruf,
    kataDikenal: new Set(daftarTeks(m.kata_dikenal, "kata_dikenal")),
    arah: kelas.map((k, i) => ({ kelas: k, bobot: bobot[i]!, intercept: intercept[i]! })),
    ciri: { serang: garis("serang"), slogan: garis("slogan"), pujian: garis("pujian") },
    ambang: {
      arah: angka(t.arah, "ambang.arah"),
      serang: angka(t.serang, "ambang.serang"),
      slogan: angka(t.slogan, "ambang.slogan"),
      pujian: angka(t.pujian, "ambang.pujian"),
    },
  };
}

/** Mengunduh model. Ini satu-satunya permintaan jaringan di pustaka ini. */
export async function muatModel(url: string): Promise<Model> {
  let mentah: unknown;
  try {
    const jawaban = await fetch(url);
    if (!jawaban.ok) throw new Error(`status ${jawaban.status}`);
    mentah = await jawaban.json();
  } catch (galat) {
    throw new GagalMuatModel("Model gagal diunduh.", { cause: galat });
  }
  return siapkanModel(mentah);
}
