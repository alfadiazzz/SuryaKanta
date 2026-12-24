"""Membaca komentar.csv (K1) dan label.csv (K2), serta memisahkan isu uji.

Pesan kesalahan hanya menyebut id, tidak pernah isi komentar.
"""

import csv
from dataclasses import dataclass
from pathlib import Path

ARAH = ("pro", "kontra", "netral")
CIRI = ("serang", "slogan", "pujian")
LABEL = ("arah", *CIRI)


class DataTidakSah(ValueError):
    pass


@dataclass(frozen=True)
class Baris:
    id: str
    isu: str
    teks: str
    asal: str
    putaran: str
    arah: str
    serang: int
    slogan: int
    pujian: int


class Data:
    def __init__(self, isu_komentar, baris, lewati):
        self.isu_komentar = isu_komentar
        self.baris = baris
        self.lewati = lewati

    def putaran(self, putaran):
        return [b for b in self.baris if b.putaran == putaran]

    def periksa_isu_uji(self, isu_uji):
        if isu_uji not in set(self.isu_komentar.values()):
            raise DataTidakSah(f"isu uji {isu_uji!r} belum ditetapkan atau tidak ada di data")
        if any(b.isu == isu_uji for b in self.putaran("uji")):
            raise DataTidakSah("putaran uji coba memuat komentar dari isu uji")

    def latih(self, isu_uji):
        """Label putaran 1 dari semua isu selain isu uji."""
        self.periksa_isu_uji(isu_uji)
        return [b for b in self.putaran("1") if b.isu != isu_uji]

    def uji(self, isu_uji):
        """Label putaran 1 dari isu uji. Hanya untuk pengujian akhir."""
        self.periksa_isu_uji(isu_uji)
        baris = [b for b in self.putaran("1") if b.isu == isu_uji]
        if any(b.asal != "acak" for b in baris):
            raise DataTidakSah("isu uji memuat sampel kata_kunci; hanya boleh acak")
        return baris


def _csv(jalur, kolom):
    with open(jalur, encoding="utf-8-sig", newline="") as f:
        pembaca = csv.DictReader(f)
        kurang = set(kolom) - set(pembaca.fieldnames or [])
        if kurang:
            raise DataTidakSah(f"{jalur.name}: kolom {sorted(kurang)} tidak ada")
        return list(pembaca)


def baca(folder):
    folder = Path(folder)
    komentar = {}
    for k in _csv(folder / "komentar.csv", ("id", "isu", "sumber", "teks", "asal")):
        if k["id"] in komentar:
            raise DataTidakSah(f"komentar.csv: id {k['id']} ganda")
        if k["asal"] not in ("acak", "kata_kunci"):
            raise DataTidakSah(f"komentar.csv: asal pada id {k['id']} tidak dikenal")
        komentar[k["id"]] = k

    baris, lewati, terlihat = [], [], set()
    for l in _csv(folder / "label.csv", ("id", "putaran", *LABEL, "lewati")):
        kunci = (l["id"], l["putaran"])
        if l["id"] not in komentar:
            raise DataTidakSah(f"label.csv: id {l['id']} tidak ada di komentar.csv")
        if l["putaran"] not in ("uji", "1", "2"):
            raise DataTidakSah(f"label.csv: putaran pada id {l['id']} tidak dikenal")
        if kunci in terlihat:
            raise DataTidakSah(f"label.csv: label ganda untuk id {l['id']}")
        terlihat.add(kunci)
        if l["lewati"] == "1":
            lewati.append(kunci)
            continue
        if (l["lewati"] != "0" or l["arah"] not in ARAH
                or any(l[c] not in ("0", "1") for c in CIRI)):
            raise DataTidakSah(f"label.csv: label pada id {l['id']} tidak lengkap atau salah")
        k = komentar[l["id"]]
        baris.append(Baris(l["id"], k["isu"], k["teks"], k["asal"], l["putaran"],
                           l["arah"], *(int(l[c]) for c in CIRI)))
    return Data({i: k["isu"] for i, k in komentar.items()}, baris, lewati)
