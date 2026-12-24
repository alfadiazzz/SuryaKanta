import { hitungFitur, hitungPeluang, sumbanganKata } from "./hitung.ts";
import { type Arah, type Hasil, pastikanTeksValid } from "./kontrak.ts";
import { type Model, SEMUA_CIRI } from "./model.ts";
import { pecahKata } from "./praproses.ts";
import { pilihPotongan } from "./sorot.ts";
import { sebabTidakYakin, tentukanTingkat } from "./tingkat.ts";

/** Memeriksa satu komentar. Teks tidak dikirim, disimpan, atau dicatat. */
export function periksa(teks: string, model: Model): Hasil {
  pastikanTeksValid(teks);
  const kata = pecahKata(teks);
  const fitur = hitungFitur(kata, model);
  const peluang = hitungPeluang(fitur, model);
  const [arah, peluangArah] = (Object.entries(peluang.arah) as [Arah, number][]).reduce((a, b) =>
    b[1] > a[1] ? b : a,
  );

  const sebab = sebabTidakYakin({
    jumlahKata: kata.length,
    jumlahKataAsing: kata.filter((k) => !model.kataDikenal.has(k.isi)).length,
    peluangArah,
    ambangArah: model.ambang.arah,
  });
  if (sebab) return { tingkat: "tidak_yakin", sebab, alasan: [] };

  const ada = (ciri: (typeof SEMUA_CIRI)[number]) => peluang[ciri] >= model.ambang[ciri];
  const tingkat = tentukanTingkat(
    { arah, serang: ada("serang"), slogan: ada("slogan"), pujian: ada("pujian") },
    model.mode,
  );
  if (arah !== "pro") return { tingkat, alasan: [] };
  return {
    tingkat,
    alasan: SEMUA_CIRI.filter(ada).map((ciri) => ({
      ciri,
      potongan:
        ciri === "pujian"
          ? []
          : pilihPotongan(teks, kata, sumbanganKata(fitur, model.ciri[ciri], kata.length)),
    })),
  };
}
