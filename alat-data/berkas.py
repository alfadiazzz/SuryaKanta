"""Membaca dan menulis berkas data."""

import csv
import json
import os
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
FOLDER_DATA = AKAR / "data"
KOLOM_KOMENTAR = ["id", "isu", "sumber", "teks", "asal"]
KOLOM_BERSIH = ["id", "isu", "sumber", "teks"]


def baca_pengaturan(jalur=AKAR / "alat-data" / "pengaturan.json"):
    return json.loads(Path(jalur).read_text(encoding="utf-8"))


def baca_csv(jalur, pemisah=","):
    csv.field_size_limit(10_000_000)
    with open(jalur, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=pemisah))


def tulis_csv(jalur, kolom, baris):
    """Menulis ke berkas sementara dulu, supaya berkas lama aman jika proses terhenti."""
    jalur = Path(jalur)
    jalur.parent.mkdir(parents=True, exist_ok=True)
    sementara = jalur.with_name(jalur.name + ".tmp")
    with open(sementara, "w", encoding="utf-8", newline="") as f:
        penulis = csv.DictWriter(f, kolom, lineterminator="\n")
        penulis.writeheader()
        penulis.writerows(baris)
        f.flush()
        os.fsync(f.fileno())
    os.replace(sementara, jalur)
