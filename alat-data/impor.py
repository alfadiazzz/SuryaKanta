"""Mengimpor berkas mentah satu isu, lalu menyimpan versi bersihnya.

Hanya angka yang ditampilkan di layar, bukan isi komentar.
"""

import argparse
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

import bersih
import berkas
import kembar


def proses(baris, isu, sumber, kolom_teks, kolom_akun=None):
    """Mengembalikan (baris bersih, hitungan)."""
    akun = bersih.pola_akun(b.get(kolom_akun) or "" for b in baris) if kolom_akun else None
    hitung = Counter(masuk=len(baris))
    calon = []
    for b in baris:
        teks = bersih.bersihkan(b.get(kolom_teks) or "", akun)
        if not teks:
            hitung["kosong"] += 1
        elif bersih.jumlah_kata(teks) < bersih.MIN_KATA:
            hitung["kurang_dari_5_kata"] += 1
        # Dihitung dengan satuan JavaScript, sama seperti batas di website.
        elif len(teks.encode("utf-16-le")) // 2 > bersih.MAKS_KARAKTER:
            hitung["lebih_dari_1000_karakter"] += 1
        else:
            calon.append(teks)
    simpan = kembar.buang_kembar(calon)
    hitung["kembar"] = len(calon) - len(simpan)
    hitung["disimpan"] = len(simpan)
    hasil = [
        {"id": buat_id(isu, calon[i]), "isu": isu, "sumber": sumber, "teks": calon[i]}
        for i in simpan
    ]
    return hasil, hitung


def buat_id(isu, teks):
    return f"{isu}-{hashlib.sha256(teks.encode('utf-8')).hexdigest()[:12]}"


def main(argv=None, folder_data=berkas.FOLDER_DATA):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("berkas", type=Path, help="berkas mentah, CSV atau XLSX")
    p.add_argument("--lihat-kolom", action="store_true", help="hanya tampilkan nama kolom")
    p.add_argument("--isu", help="nama singkat isu, misalnya mbg")
    p.add_argument("--sumber", help="nama dataset atau API")
    p.add_argument("--kolom-teks")
    p.add_argument("--kolom-akun", help="kolom nama akun, dipakai untuk menghapus nama itu dari teks")
    p.add_argument("--pemisah", default=",")
    a = p.parse_args(argv)

    try:
        if a.berkas.suffix.lower() == ".xlsx":
            baris = berkas.baca_xlsx(a.berkas)
        else:
            baris = berkas.baca_csv(a.berkas, a.pemisah)
    except FileNotFoundError:
        sys.exit(f"Berkas tidak ditemukan: {a.berkas}")
    except UnicodeDecodeError:
        sys.exit("Berkas bukan UTF-8. Simpan ulang sebagai CSV UTF-8.")
    if not baris:
        sys.exit("Berkas tidak berisi baris data.")
    kolom = [k for k in baris[0] if k is not None]
    if len(kolom) == 1 and (lain := re.search(r"[;\t|,]", kolom[0])):
        sys.exit(f"Kolom tidak terpisah. Coba tambahkan --pemisah {lain.group()!r}.")
    if a.lihat_kolom:
        print("Kolom:", ", ".join(kolom))
        print("Jumlah baris:", len(baris))
        return
    if not (a.isu and a.sumber and a.kolom_teks):
        p.error("--isu, --sumber, dan --kolom-teks wajib diisi")
    if not re.fullmatch(r"[a-z0-9_]+", a.isu):
        p.error("--isu hanya boleh berisi huruf kecil, angka, dan garis bawah")
    for k in (a.kolom_teks, a.kolom_akun):
        if k and k not in kolom:
            p.error(f"kolom '{k}' tidak ada. Pilihan: {', '.join(kolom)}")

    hasil, hitung = proses(baris, a.isu, a.sumber, a.kolom_teks, a.kolom_akun)
    berkas.tulis_csv(Path(folder_data) / "bersih" / f"{a.isu}.csv", berkas.KOLOM_BERSIH, hasil)
    for nama, n in hitung.items():
        print(f"{nama}: {n}")


if __name__ == "__main__":
    main()
