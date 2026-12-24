import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { test } from "node:test";

import { type Hasil, periksa, TeksTidakValid } from "../src/index.ts";
import { pilihPotongan } from "../src/sorot.ts";
import { pecahKata } from "../src/praproses.ts";
import { bacaJson, model } from "./bantu.ts";

const LENGKAP =
  "👍🏽 Saya DUKUNG program ini!\nYang kritik barisan sakit hati 😂, ayo kita dukung bersama #Lanjutkan. Luar biasa hebat sekali";

const sorotan = (teks: string, hasil: Hasil, ciri: string) =>
  hasil.alasan.find((a) => a.ciri === ciri)?.potongan.map((p) => teks.slice(p.awal, p.akhir));

test("komentar pro dengan semua ciri", () => {
  const hasil = periksa(LENGKAP, model);
  assert.equal(hasil.tingkat, "tinggi");
  assert.equal(hasil.sebab, undefined);
  assert.deepEqual(hasil.alasan.map((a) => a.ciri), ["serang", "slogan", "pujian"]);
  assert.ok(sorotan(LENGKAP, hasil, "serang")!.some((p) => p.includes("barisan sakit hati")));
  assert.ok(sorotan(LENGKAP, hasil, "slogan")!.some((p) => p.includes("#Lanjutkan")));
  assert.deepEqual(sorotan(LENGKAP, hasil, "pujian"), []);
});

test("mode eksperimen menurunkan tinggi, alasannya tetap", () => {
  const hasil = periksa(LENGKAP, { ...model, mode: "eksperimen" });
  assert.equal(hasil.tingkat, "sedang");
  assert.equal(hasil.alasan.length, 3);
});

test("alasan hanya terisi jika arahnya pro", () => {
  const kontra = "tolak saja program itu, programnya buang anggaran, yang protes kurang piknik";
  assert.deepEqual(periksa(kontra, model), { tingkat: "luar_lingkup", alasan: [] });
  const netral = "kapan program sampai sini, tanya jadwal di sekolah hari ini";
  assert.deepEqual(periksa(netral, model), { tingkat: "tanpa_pola", alasan: [] });
});

test("ketiga sebab tidak yakin", () => {
  const sebab = (teks: string, m = model) => {
    const hasil = periksa(teks, m);
    assert.equal(hasil.tingkat, "tidak_yakin");
    assert.deepEqual(hasil.alasan, []);
    return hasil.sebab;
  };
  assert.equal(sebab("👍👍👍👍👍👍"), "terlalu_pendek");
  assert.equal(sebab("saya dukung program ini"), "terlalu_pendek");
  assert.equal(sebab("lorem ipsum dolor sit amet consectetur"), "kata_asing");
  assert.equal(sebab(LENGKAP, { ...model, ambang: { ...model.ambang, arah: 1.01 } }), "arah_ragu");
});

test("teks tidak valid ditolak", () => {
  assert.throws(() => periksa(" \n", model), TeksTidakValid);
  assert.throws(() => periksa("a".repeat(1001), model), TeksTidakValid);
});

test("potongan selalu sah pada semua contoh", () => {
  for (const { teks } of bacaJson("./contoh/contoh-uji.json")) {
    if (teks.trim() === "") continue;
    for (const { ciri, potongan } of periksa(teks, model).alasan) {
      assert.ok(potongan.length <= (ciri === "pujian" ? 0 : 3));
      let akhirLama = 0;
      for (const { awal, akhir } of potongan) {
        assert.ok(awal >= akhirLama && akhir > awal && akhir <= teks.length);
        akhirLama = akhir;
      }
    }
  }
});

test("pemilihan potongan", () => {
  const teks = "satu dua tiga. empat lima enam tujuh delapan";
  const kata = pecahKata(teks);
  const pilih = (n: number[]) => pilihPotongan(teks, kata, n).map((p) => teks.slice(p.awal, p.akhir));
  assert.deepEqual(pilih([0, 4, 4, 4, 0, 0, 0, 0]), ["dua tiga", "empat"]);
  assert.deepEqual(pilih([5, 0, 4, 0, 3, 0, 2, 0]), ["satu", "tiga", "lima"]);
  assert.deepEqual(pilih([0, 9, 0, 0, 1, 0, 0, 0]), ["dua"]);
  assert.deepEqual(pilih([-1, 0, 0, 0, 0, 0, 0, -2]), []);
});

test("periksa tidak membuat permintaan jaringan, menyimpan, atau mencatat teks", () => {
  const global = globalThis as any;
  const nama = ["fetch", "XMLHttpRequest", "WebSocket", "EventSource", "navigator", "localStorage",
    "sessionStorage", "indexedDB", "document", "console", "process"];
  const lama = nama.map((n) => [n, Object.getOwnPropertyDescriptor(global, n)] as const);
  const dipakai: string[] = [];
  try {
    for (const n of nama) {
      Object.defineProperty(global, n, {
        configurable: true,
        get() {
          dipakai.push(n);
          return undefined;
        },
      });
    }
    periksa(LENGKAP, model);
  } finally {
    for (const [n, d] of lama) {
      if (d) Object.defineProperty(global, n, d);
      else delete global[n];
    }
  }
  assert.deepEqual(dipakai, []);
});

test("hanya model.ts yang menyentuh jaringan", () => {
  const folder = new URL("../src/", import.meta.url);
  const terlarang = /\b(fetch|XMLHttpRequest|WebSocket|sendBeacon|EventSource|localStorage|sessionStorage|indexedDB|cookie|console)\b/;
  const temuan = readdirSync(folder).filter((f) => terlarang.test(readFileSync(new URL(f, folder), "utf8")));
  assert.deepEqual(temuan, ["model.ts"]);
});
