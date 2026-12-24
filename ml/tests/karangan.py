"""Data karangan untuk menguji kode. Bukan data latih dan tidak boleh diekspor."""

import csv
import random

ISU = ("isu_a", "isu_b", "isu_c", "isu_uji")

ARAH = {
    "pro": ["saya dukung program {i} ini", "programnya {i} memang benar adanya",
            "setuju dengan kebijakan {i} pemerintah"],
    "kontra": ["tolak saja program {i} itu", "programnya {i} buang anggaran",
               "hentikan kebijakan {i} yang bocor"],
    "netral": ["kapan program {i} sampai sini", "apa menu {i} hari ini",
               "tanya jadwal {i} di sekolah"],
}
CIRI = {
    "serang": ["yang kritik barisan sakit hati", "pengkritik cuma tukang nyinyir",
               "yang protes kurang piknik"],
    "slogan": ["ayo kita dukung bersama #lanjutkan", "lanjutkan terus #majubersama",
               "mari kawal sampai tuntas #lanjutkan"],
    "pujian": ["luar biasa hebat sekali", "keren mantap terbaik pokoknya",
               "hebat banget paling mantap"],
}
PENGISI = ["pagi", "siang", "malam", "kota", "desa", "guru", "murid", "orang",
           "tua", "kampung", "pasar", "jalan", "rumah", "kelas", "teman", "tetangga",
           "minggu", "senin", "selasa", "rabu", "kamis", "jumat", "ramai", "sepi"]


def buat(jumlah_per_isu=150, seed=7, salah=0.0, jumlah_uji=None):
    """Kembalikan (komentar, label) sebagai daftar kamus berbentuk K1 dan K2."""
    acak = random.Random(seed)
    komentar, label = [], []
    for isu in ISU:
        for n in range(jumlah_uji if jumlah_uji and isu == "isu_uji" else jumlah_per_isu):
            arah = acak.choices(list(ARAH), [6, 3, 2])[0]
            bagian = [acak.choice(ARAH[arah]).format(i=isu.replace("_", ""))]
            nilai = {}
            for ciri, contoh in CIRI.items():
                nilai[ciri] = int(acak.random() < 0.45)
                if nilai[ciri]:
                    bagian.append(acak.choice(contoh))
            bagian.append(" ".join(acak.sample(PENGISI, 6)))
            id_ = f"{isu}-{n:04d}"
            komentar.append({"id": id_, "isu": isu, "sumber": "karangan",
                             "teks": ", ".join(bagian), "asal": "acak"})
            for putaran in ("1", "2"):
                if putaran == "2" and n % 4:
                    continue
                baris = {"id": id_, "putaran": putaran, "arah": arah,
                         **{c: str(v) for c, v in nilai.items()},
                         "lewati": "0", "waktu": "2027-01-01T00:00:00Z"}
                if putaran == "1" and acak.random() < salah:
                    baris["serang"] = str(1 - nilai["serang"])
                label.append(baris)
    return komentar, label


def tulis(folder, komentar, label):
    for nama, baris in (("komentar.csv", komentar), ("label.csv", label)):
        with open(folder / nama, "w", encoding="utf-8", newline="") as f:
            penulis = csv.DictWriter(f, fieldnames=list(baris[0]))
            penulis.writeheader()
            penulis.writerows(baris)
