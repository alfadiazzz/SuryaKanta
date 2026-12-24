"""Memeriksa data/komentar.csv dan menyiapkan 100 baris acak untuk dibaca manual.

Hanya id dan jenis masalah yang ditampilkan di layar, bukan isi komentar.
"""

import random
import sys
from pathlib import Path

import bersih
import berkas


def periksa(baris):
    """Mengembalikan daftar (id, masalah)."""
    temuan = []
    dilihat = set()
    for b in baris:
        temuan += [(b["id"], jenis) for jenis in bersih.cari_data_pribadi(b["teks"])]
        if b["id"] in dilihat:
            temuan.append((b["id"], "id_ganda"))
        dilihat.add(b["id"])
        if b["asal"] not in ("acak", "kata_kunci"):
            temuan.append((b["id"], "asal_tidak_sah"))
    return temuan


def main(folder_data=berkas.FOLDER_DATA, seed=None):
    folder = Path(folder_data)
    if not (folder / "komentar.csv").exists():
        sys.exit("data/komentar.csv belum ada. Jalankan sampel.py dulu.")
    baris = berkas.baca_csv(folder / "komentar.csv")
    seed = berkas.baca_pengaturan()["seed"] if seed is None else seed
    contoh = random.Random(seed).sample(baris, min(100, len(baris)))
    tujuan = folder / "periksa-100.txt"
    tujuan.write_text(
        "\n\n".join(f"[{i}] {b['id']}\n{b['teks']}" for i, b in enumerate(contoh, 1)) + "\n",
        encoding="utf-8",
    )
    temuan = periksa(baris)
    for id_, jenis in temuan:
        print(f"{id_}: {jenis}")
    print(f"Diperiksa: {len(baris)} baris, masalah: {len(temuan)}")
    print(f"Baca manual: {tujuan}")
    if temuan:
        sys.exit(1)


if __name__ == "__main__":
    main()
