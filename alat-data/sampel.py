"""Mengambil sampel dari data bersih ke data/komentar.csv.

Baris yang sudah ada di komentar.csv tidak pernah dibuang atau diubah, supaya
label yang sudah dibuat tetap cocok. Perintah ini hanya menambah sampai jumlahnya cukup.
"""

import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import berkas
import kembar


def _acak(seed, baris):
    return sorted(baris, key=lambda b: hashlib.sha256(f"{seed}:{b['id']}".encode()).digest())


def _tanpa_kembar(lama, calon):
    """Membuang calon yang kembar dengan baris lama atau calon lain, juga antarisu."""
    simpan = kembar.buang_kembar([b["teks"] for b in lama + calon])
    return [calon[i - len(lama)] for i in simpan if i >= len(lama)]


def sampel_acak(lama, bersih, jumlah, seed):
    ada = {b["id"] for b in lama}
    terisi = Counter(b["isu"] for b in lama if b["asal"] == "acak")
    per_isu = defaultdict(list)
    for b in _acak(seed, [b for b in bersih if b["id"] not in ada]):
        per_isu[b["isu"]].append(b)

    # Pemeriksaan kembar lambat pada puluhan ribu komentar, jadi calonnya diambil
    # secukupnya dulu dan ditambah hanya jika masih kurang.
    banyak = 2 * jumlah
    while True:
        dipakai = [b for daftar in per_isu.values() for b in daftar[:banyak]]
        jumlah_kini = terisi.copy()
        tambahan = []
        for b in _tanpa_kembar(lama, _acak(seed, dipakai)):
            if jumlah_kini[b["isu"]] < jumlah:
                jumlah_kini[b["isu"]] += 1
                tambahan.append({**b, "asal": "acak"})
        if all(jumlah_kini[i] >= jumlah or len(d) <= banyak for i, d in per_isu.items()):
            return lama + tambahan
        banyak *= 2


def sampel_kata_kunci(lama, bersih, kata, isu, jumlah, seed, isu_uji):
    if not isu_uji:
        raise ValueError("Isu uji belum ditetapkan di alat-data/pengaturan.json.")
    if isu == isu_uji:
        raise ValueError("Isu uji hanya boleh memuat sampel acak.")
    ada = {b["id"] for b in lama}
    cocok = [
        b
        for b in bersih
        if b["isu"] == isu
        and b["id"] not in ada
        and any(k.casefold() in b["teks"].casefold() for k in kata)
    ]
    calon = _tanpa_kembar(lama, _acak(seed, cocok))[:jumlah]
    return lama + [{**b, "asal": "kata_kunci"} for b in calon]


def main(argv=None, folder_data=berkas.FOLDER_DATA, pengaturan=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jumlah", type=int, default=450, help="jumlah per isu (acak) atau jumlah tambahan (kata kunci)")
    p.add_argument("--isu", help="batasi ke satu isu")
    p.add_argument("--kata-kunci", nargs="+", help="tambah komentar yang memuat salah satu kata ini")
    a = p.parse_args(argv)
    pengaturan = pengaturan or berkas.baca_pengaturan()

    folder = Path(folder_data)
    bersih = [b for f in sorted((folder / "bersih").glob("*.csv")) for b in berkas.baca_csv(f)]
    if a.isu:
        bersih = [b for b in bersih if b["isu"] == a.isu]
    if not bersih:
        sys.exit("Belum ada data bersih untuk pilihan ini. Jalankan impor.py dulu.")
    tujuan = folder / "komentar.csv"
    lama = berkas.baca_csv(tujuan) if tujuan.exists() else []

    if a.kata_kunci:
        if not a.isu:
            p.error("--kata-kunci membutuhkan --isu")
        try:
            hasil = sampel_kata_kunci(
                lama, bersih, a.kata_kunci, a.isu, a.jumlah, pengaturan["seed"], pengaturan["isu_uji"]
            )
        except ValueError as e:
            sys.exit(str(e))
    else:
        hasil = sampel_acak(lama, bersih, a.jumlah, pengaturan["seed"])

    berkas.tulis_csv(tujuan, berkas.KOLOM_KOMENTAR, hasil)
    print(f"Ditambahkan: {len(hasil) - len(lama)}")
    for (isu, asal), n in sorted(Counter((b["isu"], b["asal"]) for b in hasil).items()):
        print(f"{isu} ({asal}): {n}")


if __name__ == "__main__":
    main()
