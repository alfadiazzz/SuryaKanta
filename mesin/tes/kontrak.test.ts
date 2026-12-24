import assert from "node:assert/strict";
import { test } from "node:test";

import { pastikanTeksValid, TeksTidakValid } from "../src/index.ts";

const sebab = (nilai: string) => (e: unknown) => e instanceof TeksTidakValid && e.sebab === nilai;

test("teks kosong ditolak", () => {
  for (const teks of ["", "   ", "\n\t"]) assert.throws(() => pastikanTeksValid(teks), sebab("kosong"));
});

test("batas 1.000 karakter memakai satuan string JavaScript", () => {
  pastikanTeksValid("a".repeat(1000));
  pastikanTeksValid("👍".repeat(500));
  assert.throws(() => pastikanTeksValid("a".repeat(1001)), sebab("terlalu_panjang"));
  assert.throws(() => pastikanTeksValid("👍".repeat(501)), sebab("terlalu_panjang"));
});

test("pesan galat tidak memuat teks pengguna", () => {
  const rahasia = "rahasia".repeat(200);
  assert.throws(() => pastikanTeksValid(rahasia), (e: Error) => !e.message.includes("rahasia"));
});
