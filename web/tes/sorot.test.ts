import assert from "node:assert/strict";
import { test } from "node:test";
import { bagiTeks } from "../src/lib/sorot.ts";

const potong = (teks: string, kata: string) => {
  const awal = teks.indexOf(kata);
  return { awal, akhir: awal + kata.length };
};

test("tanpa alasan, teks tetap utuh", () => {
  assert.deepEqual(bagiTeks("Biasa saja", []), [{ teks: "Biasa saja", ciri: [] }]);
});

test("sorotan tepat pada teks dengan emoji dan baris baru", () => {
  const teks = "👏👨‍👩‍👧 Hebat!\n\nBarisan sakit hati 😡\r\n#Lanjutkan 🇮🇩";
  const bagian = bagiTeks(teks, [
    { ciri: "serang", potongan: [potong(teks, "Barisan sakit hati")] },
    { ciri: "slogan", potongan: [potong(teks, "#Lanjutkan")] },
  ]);
  assert.equal(bagian.map((b) => b.teks).join(""), teks);
  assert.deepEqual(
    bagian.filter((b) => b.ciri.length),
    [
      { teks: "Barisan sakit hati", ciri: ["serang"] },
      { teks: "#Lanjutkan", ciri: ["slogan"] },
    ],
  );
});

test("potongan dari ciri berbeda boleh bertumpuk", () => {
  assert.deepEqual(
    bagiTeks("satu dua tiga", [
      { ciri: "serang", potongan: [{ awal: 0, akhir: 8 }] },
      { ciri: "slogan", potongan: [{ awal: 5, akhir: 13 }] },
      { ciri: "pujian", potongan: [] },
    ]),
    [
      { teks: "satu ", ciri: ["serang"] },
      { teks: "dua", ciri: ["serang", "slogan"] },
      { teks: " tiga", ciri: ["slogan"] },
    ],
  );
});
