/** Salinan aturan ml/PRAPROSES.md versi 1, ditambah pelacakan posisi teks asli. */

export const VERSI_PRAPROSES = "1";

export interface Kata {
  isi: string;
  /** Posisi pada teks asli, satuan indeks string JavaScript. */
  awal: number;
  akhir: number;
}

interface Huruf {
  isi: string;
  awal: number;
  akhir: number;
}

const POLA_KATA = /#[a-z0-9_]+|[a-z0-9]+/g;

function normalkan(teks: string): Huruf[] {
  const hasil: Huruf[] = [];
  let posisi = 0;
  for (const titik of teks) {
    const awal = posisi;
    posisi += titik.length;
    for (const isi of titik.normalize("NFKD")) {
      if (isi >= "\u0300" && isi <= "\u036f") {
        // Aksen dibuang, tetapi tetap ikut disorot bersama hurufnya.
        const sebelum = hasil.at(-1);
        if (sebelum) sebelum.akhir = posisi;
      } else {
        // Hanya A-Z yang dikecilkan, supaya sama persis dengan Python.
        const kecil = isi >= "A" && isi <= "Z" ? isi.toLowerCase() : isi;
        hasil.push({ isi: kecil, awal, akhir: posisi });
      }
    }
  }
  return ringkasBerulang(hasil);
}

/** Huruf a-z yang sama dan berurutan 3 kali atau lebih menjadi 1. */
function ringkasBerulang(huruf: Huruf[]): Huruf[] {
  const hasil: Huruf[] = [];
  for (let i = 0; i < huruf.length; ) {
    const h = huruf[i]!;
    let j = i + 1;
    while (j < huruf.length && huruf[j]!.isi === h.isi) j++;
    if (j - i >= 3 && h.isi >= "a" && h.isi <= "z") hasil.push({ ...h, akhir: huruf[j - 1]!.akhir });
    else hasil.push(...huruf.slice(i, j));
    i = j;
  }
  return hasil;
}

export function pecahKata(teks: string): Kata[] {
  const huruf = normalkan(teks);
  // Satu huruf bisa memakai dua satuan string, jadi posisinya dicatat per satuan.
  const satuan = huruf.flatMap((h) => Array.from({ length: h.isi.length }, () => h));
  const normal = huruf.map((h) => h.isi).join("");
  const hasil: Kata[] = [];
  for (const cocok of normal.matchAll(POLA_KATA)) {
    const isi = cocok[0];
    if (/^[#_]+$/.test(isi)) continue;
    hasil.push({
      isi,
      awal: satuan[cocok.index]!.awal,
      akhir: satuan[cocok.index + isi.length - 1]!.akhir,
    });
  }
  return hasil;
}
