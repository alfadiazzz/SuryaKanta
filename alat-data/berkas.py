"""Membaca dan menulis berkas data."""

import csv
import json
import os
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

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


def baca_xlsx(jalur):
    """Membaca lembar pertama berkas Excel. Baris pertama dianggap nama kolom."""
    with zipfile.ZipFile(jalur) as z:
        nama = z.namelist()
        teks_bersama = []
        if "xl/sharedStrings.xml" in nama:
            akar = ElementTree.fromstring(z.read("xl/sharedStrings.xml"))
            teks_bersama = [_teks_sel(si) for si in akar.iterfind("{*}si")]
        lembar = min(
            (n for n in nama if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)),
            key=lambda n: int(re.search(r"\d+", n).group()),
        )
        baris = []
        for r in ElementTree.fromstring(z.read(lembar)).iterfind(".//{*}row"):
            isi = {}
            for c in r.iterfind("{*}c"):
                kolom = re.match(r"[A-Z]+", c.get("r")).group()
                if c.get("t") == "inlineStr":
                    isi[kolom] = _teks_sel(c.find("{*}is"))
                elif (v := c.find("{*}v")) is not None:
                    isi[kolom] = teks_bersama[int(v.text)] if c.get("t") == "s" else v.text
            baris.append(isi)
    if not baris:
        return []
    kepala = baris[0]
    return [{judul: b.get(k, "") for k, judul in kepala.items()} for b in baris[1:]]


def _teks_sel(sel):
    """Teks satu sel, tanpa petunjuk pelafalan (rPh)."""
    bagian = [sel.find("{*}t"), *sel.iterfind("{*}r/{*}t")]
    gabung = "".join(t.text or "" for t in bagian if t is not None)
    return re.sub(r"_x([0-9A-Fa-f]{4})_", lambda m: chr(int(m.group(1), 16)), gabung)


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
