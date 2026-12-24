import assert from "node:assert/strict";
import { test } from "node:test";

import { pecahKata } from "../src/praproses.ts";
import { bacaJson } from "./bantu.ts";

test("kata sama dengan hasil Python pada semua contoh", () => {
  for (const { teks, kata } of bacaJson("./contoh/contoh-uji.json")) {
    assert.deepEqual(pecahKata(teks).map((k) => k.isi), kata, JSON.stringify(teks.slice(0, 60)));
  }
});

const potongan = (teks: string) => pecahKata(teks).map((k) => teks.slice(k.awal, k.akhir));

test("posisi menunjuk teks asli", () => {
  const kasus: [string, string[]][] = [
    ["👍🏽 Program INI\nbagus!", ["Program", "INI", "bagus"]],
    ["👨‍👩‍👧 #LanjutkanTerus 🇮🇩", ["#LanjutkanTerus"]],
    ["bangeeeet KERENNNN", ["bangeeeet", "KERENNNN"]],
    ["𝗵𝗲𝗯𝗮𝘁 ＭＡＪＵ", ["𝗵𝗲𝗯𝗮𝘁", "ＭＡＪＵ"]],
    ["café re\u0301sume\u0301 ﬁlm", ["café", "re\u0301sume\u0301", "ﬁlm"]],
    ["satu\r\n\r\ndua", ["satu", "dua"]],
    ["\ud83d rusak \ud83d", ["rusak"]],
  ];
  for (const [teks, harapan] of kasus) assert.deepEqual(potongan(teks), harapan);
});
