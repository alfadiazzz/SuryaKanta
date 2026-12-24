/** Berkas model dan hasil uji yang dibaca saat build. Tidak pernah dipakai di browser. */
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import type { Mode } from "suryakanta-mesin";
import type { Ringkasan } from "./ringkasan.ts";

const AKAR = resolve(process.cwd(), "..");
const MODEL_ASLI = resolve(AKAR, "ml/ekspor/model.json");
const RINGKASAN_ASLI = resolve(AKAR, "ml/ekspor/ringkasan-hasil.json");
const MODEL_KARANGAN = resolve(AKAR, "mesin/tes/contoh/model.json");

const baca = (jalur: string) => readFileSync(jalur, "utf8");

/** Tes memakai berkas karangan supaya hasilnya tetap sama setelah model asli ada. */
const paksaKarangan = process.env.SURYAKANTA_KARANGAN === "1";
const ringkasanKarangan = process.env.SURYAKANTA_RINGKASAN_KARANGAN;

export const percobaan = paksaKarangan || !existsSync(MODEL_ASLI);
export const isiModel = baca(percobaan ? MODEL_KARANGAN : MODEL_ASLI);

const jalurRingkasan =
  ringkasanKarangan ?? (!percobaan && existsSync(RINGKASAN_ASLI) ? RINGKASAN_ASLI : undefined);
export const ringkasan: Ringkasan | undefined = jalurRingkasan
  ? JSON.parse(baca(jalurRingkasan))
  : undefined;

export const mode: Mode = ringkasan?.mode ?? JSON.parse(isiModel).mode;

if (process.env.VERCEL && (percobaan || ringkasanKarangan || !ringkasan)) {
  throw new Error(
    "Belum boleh tayang: ml/ekspor/model.json dan ringkasan-hasil.json yang asli harus ada.",
  );
}
