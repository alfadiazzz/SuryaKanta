import type { Ciri, Hasil, Sebab, Tingkat } from "suryakanta-mesin";

export const TAGLINE = "Lihat lebih dekat sebelum percaya.";

export const JUDUL: Record<Tingkat, string> = {
  rendah: "Kemiripan rendah",
  sedang: "Kemiripan sedang",
  tinggi: "Kemiripan tinggi",
  tidak_yakin: "Tidak yakin",
  luar_lingkup: "Di luar lingkup",
  tanpa_pola: "Tidak terlihat pola pro-pemerintah",
};

const PENJELASAN: Record<Exclude<Tingkat, "tidak_yakin">, string> = {
  rendah:
    "Komentar ini tampak mendukung pemerintah, tetapi hampir tidak menunjukkan pola yang kami kenali.",
  sedang: "Ada pola yang sering dikaitkan dengan buzzer.",
  tinggi: "Ada beberapa pola yang sering dikaitkan dengan buzzer.",
  luar_lingkup:
    "Komentar ini tampak mengkritik pemerintah. Alat ini hanya mengenali pola buzzer pemerintah.",
  tanpa_pola: "Komentar ini tampak netral atau arahnya tidak jelas.",
};

const PENJELASAN_SEBAB: Record<Sebab, string> = {
  terlalu_pendek: "Komentarnya terlalu pendek. Alat ini butuh sedikitnya 5 kata.",
  kata_asing: "Banyak kata yang tidak dikenali, misalnya bahasa daerah atau singkatan.",
  arah_ragu: "Arah komentarnya tidak jelas. Sindiran, misalnya, sulit dibaca oleh alat ini.",
};

export function penjelasan(hasil: Hasil): string {
  if (hasil.tingkat !== "tidak_yakin") return PENJELASAN[hasil.tingkat];
  return hasil.sebab ? PENJELASAN_SEBAB[hasil.sebab] : "Alat ini tidak bisa menilai komentar ini.";
}

export const ALASAN: Record<Ciri, string> = {
  serang: "Menyerang orang yang mengkritik, bukan membahas kritiknya",
  slogan: "Memakai slogan atau tagar ajakan",
  pujian: "Memuji tanpa contoh atau data",
};

const BUKAN_BUKTI = [
  "Ini bukan bukti bahwa penulisnya buzzer.",
  "Pendukung yang tulus juga bisa menulis begini.",
] as const;

/** Kalimat pertama ditebalkan. */
export const PESAN: Record<Tingkat, readonly [string, string]> = {
  sedang: BUKAN_BUKTI,
  tinggi: BUKAN_BUKTI,
  rendah: [
    "Kemiripan rendah bukan jaminan apa pun tentang penulisnya.",
    "Alat ini hanya melihat pola kata.",
  ],
  luar_lingkup: [
    "Ini bukan penilaian atas kritiknya.",
    "Buzzer dari pihak lain juga ada, tetapi tidak dikenali di sini.",
  ],
  tanpa_pola: ["Tidak ada yang perlu disimpulkan", "tentang penulisnya dari hasil ini."],
  tidak_yakin: [
    "Lebih baik tidak menebak.",
    "Coba komentar lain, atau nilai sendiri dengan pertanyaan ini.",
  ],
};

export const CEK_SENDIRI = [
  "Apakah akunnya baru dibuat?",
  "Apakah kalimat yang sama muncul dari akun lain?",
  "Apakah klaimnya punya sumber?",
];

/** Semuanya karangan. */
export const CONTOH = [
  "Program ini luar biasa! Yang kritik cuma barisan sakit hati. #LanjutkanTerus",
  "Program ini harus jalan terus. Ayo kawal sampai tuntas! #DukungProgramIni",
  "Programnya sudah jalan di sekolah adik saya, menunya ganti tiap hari. Semoga lancar terus.",
];
