import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { test } from "node:test";

import { hitungFitur, hitungPeluang } from "../src/hitung.ts";
import { siapkanModel } from "../src/model.ts";
import { pecahKata } from "../src/praproses.ts";
import { bacaJson } from "./bantu.ts";

const SELISIH_MAKS = 0.000001;

function bandingkan(folder: string) {
  const model = siapkanModel(bacaJson(`${folder}/model.json`));
  const contoh = bacaJson(`${folder}/contoh-uji.json`);
  assert.ok(contoh.length >= 200, "contoh uji minimal 200");
  let terbesar = 0;
  for (const { teks, peluang } of contoh) {
    const hasil = hitungPeluang(hitungFitur(pecahKata(teks), model), model);
    const pasangan = [
      ...(["pro", "kontra", "netral"] as const).map((a) => [hasil.arah[a], peluang.arah[a]]),
      ...(["serang", "slogan", "pujian"] as const).map((c) => [hasil[c], peluang[c]]),
    ];
    for (const [a, b] of pasangan) {
      assert.ok(Math.abs(a - b) <= SELISIH_MAKS, `${JSON.stringify(teks.slice(0, 60))}: ${a} dan ${b}`);
      terbesar = Math.max(terbesar, Math.abs(a - b));
    }
  }
  return `${contoh.length} teks, selisih terbesar ${terbesar}`;
}

test("peluang sama dengan Python pada model karangan", (t) => {
  t.diagnostic(bandingkan("./contoh"));
});

const ekspor = "../../ml/ekspor";
const adaEkspor = existsSync(new URL(`${ekspor}/model.json`, import.meta.url));
test("peluang sama dengan Python pada ml/ekspor", { skip: !adaEkspor && "model asli belum ada" }, (t) => {
  t.diagnostic(bandingkan(ekspor));
});
