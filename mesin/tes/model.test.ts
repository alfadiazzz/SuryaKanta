import assert from "node:assert/strict";
import { afterEach, test } from "node:test";

import { GagalMuatModel, muatModel } from "../src/index.ts";
import { siapkanModel } from "../src/model.ts";
import { bacaJson } from "./bantu.ts";

const mentah = () => bacaJson("./contoh/model.json");
const fetchAsli = globalThis.fetch;
afterEach(() => {
  globalThis.fetch = fetchAsli;
});

test("model yang sah dimuat dari url", async () => {
  globalThis.fetch = async () => Response.json(mentah());
  assert.equal((await muatModel("/model.json")).versi, "karangan");
});

test("gagal unduh, status galat, dan isi rusak menjadi GagalMuatModel", async () => {
  const jawaban = [
    async () => Promise.reject(new TypeError("putus")),
    async () => new Response("", { status: 404 }),
    async () => new Response("<html>"),
    async () => Response.json(null),
  ];
  for (const j of jawaban) {
    globalThis.fetch = j as typeof fetch;
    await assert.rejects(muatModel("/model.json"), GagalMuatModel);
  }
});

test("bentuk model yang tidak cocok ditolak", () => {
  const ubahan: ((m: any) => void)[] = [
    (m) => (m.praproses = "2"),
    (m) => (m.mode = "lain"),
    (m) => m.kata.idf.pop(),
    (m) => m.serang.bobot.pop(),
    (m) => (m.slogan.bobot[0] = null),
    (m) => m.arah.bobot.pop(),
    (m) => (m.arah.kelas[0] = "pro"),
    (m) => delete m.ambang.arah,
    (m) => delete m.kata_dikenal,
  ];
  for (const ubah of ubahan) {
    const m = mentah();
    ubah(m);
    assert.throws(() => siapkanModel(m), GagalMuatModel, ubah.toString());
  }
});
