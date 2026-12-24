import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

import type { Tingkat } from "../src/kontrak.ts";
import { type Dugaan, sebabTidakYakin, tentukanTingkat } from "../src/tingkat.ts";

const kasus: (Dugaan & { tingkat: Tingkat })[] = JSON.parse(
  readFileSync(new URL("../../kontrak/kasus-tingkat.json", import.meta.url), "utf8"),
);

test("kontrak memuat 24 kombinasi yang berbeda", () => {
  const kunci = new Set(kasus.map((k) => [k.arah, k.serang, k.slogan, k.pujian].join()));
  assert.equal(kasus.length, 24);
  assert.equal(kunci.size, 24);
});

for (const k of kasus) {
  const nama = `${k.arah} serang=${k.serang} slogan=${k.slogan} pujian=${k.pujian}`;
  test(`${nama}: ${k.tingkat}`, () => {
    assert.equal(tentukanTingkat(k, "penuh"), k.tingkat);
    assert.equal(tentukanTingkat(k, "eksperimen"), k.tingkat === "tinggi" ? "sedang" : k.tingkat);
  });
}

const yakin = { jumlahKata: 10, jumlahKataAsing: 0, peluangArah: 0.9, ambangArah: 0.6 };

test("batas tiap sebab tidak yakin", () => {
  assert.equal(sebabTidakYakin(yakin), undefined);
  assert.equal(sebabTidakYakin({ ...yakin, jumlahKata: 4 }), "terlalu_pendek");
  assert.equal(sebabTidakYakin({ ...yakin, jumlahKata: 5 }), undefined);
  assert.equal(sebabTidakYakin({ ...yakin, jumlahKataAsing: 5 }), undefined);
  assert.equal(sebabTidakYakin({ ...yakin, jumlahKataAsing: 6 }), "kata_asing");
  assert.equal(sebabTidakYakin({ ...yakin, peluangArah: 0.6 }), undefined);
  assert.equal(sebabTidakYakin({ ...yakin, peluangArah: 0.59 }), "arah_ragu");
});

test("urutan sebab: terlalu pendek, kata asing, lalu arah ragu", () => {
  const ragu = { ...yakin, jumlahKataAsing: 10, peluangArah: 0.1 };
  assert.equal(sebabTidakYakin({ ...ragu, jumlahKata: 4 }), "terlalu_pendek");
  assert.equal(sebabTidakYakin(ragu), "kata_asing");
});
