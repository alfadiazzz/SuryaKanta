"""Perintah kerja ML. Jalankan `python -m suryakanta_ml --help` dari folder ml/."""

import argparse
import json
import sys
from pathlib import Path

from . import alur, periksa_label, praproses
from .data import DataTidakSah, baca

AKAR = Path(__file__).resolve().parents[2]
PERINTAH = {
    "periksa-label": "hitung jumlah label dan kappa",
    "bagi": "tulis pembagian data antarisu (id saja)",
    "validasi": "latih model ringan dengan validasi antarisu, pilih C dan ambang",
    "bandingkan": "bandingkan dengan keluaran/prediksi-indobert.json",
    "ekspor": "latih dengan semua isu latih dan tulis ml/ekspor/",
    "istilah": "tampilkan semua kata di model untuk diperiksa dari nama pribadi",
    "uji-akhir": "pengujian akhir, SATU KALI, setelah disetujui Syahrial",
}


def _argumen(argv):
    p = argparse.ArgumentParser(prog="python -m suryakanta_ml", description=__doc__)
    p.add_argument("--akar", type=Path, default=AKAR, help="folder repo")
    sub = p.add_subparsers(dest="perintah", required=True)
    anak = {n: sub.add_parser(n, help=h) for n, h in PERINTAH.items()}
    anak["validasi"].add_argument("--setuju-contoh-kurang", action="store_true",
                                  help="hanya jika Syahrial setuju melatih ciri di bawah 150 contoh")
    anak["ekspor"].add_argument("--versi", required=True)
    anak["uji-akhir"].add_argument("--versi-disetujui", required=True)
    return p.parse_args(argv)


def _nama_dibuang(jalur):
    if not jalur.exists():
        return frozenset()
    return frozenset(praproses.kata(jalur.read_text(encoding="utf-8")))


def _json(jalur):
    return json.loads(jalur.read_text(encoding="utf-8"))


def jalankan(a):
    keluaran, ekspor = a.akar / "ml" / "keluaran", a.akar / "ml" / "ekspor"
    if a.perintah == "istilah":
        model = _json(ekspor / "model.json")
        print("\n".join(sorted({k for i in model["kata"]["istilah"] for k in i.split()}
                               | set(model["kata_dikenal"]))))
        return

    pengaturan = _json(a.akar / "alat-data" / "pengaturan.json")
    isu_uji, seed = pengaturan["isu_uji"], pengaturan["seed"]
    data = baca(a.akar / "data")
    buang = _nama_dibuang(a.akar / "data" / "nama-dibuang.txt")
    keluaran.mkdir(parents=True, exist_ok=True)

    def simpan(nama, isi):
        (keluaran / nama).write_text(json.dumps(isi, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8")

    if a.perintah == "periksa-label":
        hasil = periksa_label.periksa(data, isu_uji)
        simpan("periksa-label.json", hasil)
    elif a.perintah == "bagi":
        isi = alur.pembagian(data, isu_uji)
        simpan("pembagian.json", isi)
        hasil = {l["isu"]: {"latih": len(l["latih"]), "validasi": len(l["validasi"])}
                 for l in isi["lipatan"]}
    elif a.perintah == "validasi":
        isi = alur.validasi(data, isu_uji, seed, buang=buang,
                            setuju_contoh_kurang=a.setuju_contoh_kurang)
        simpan("validasi.json", isi)
        hasil = {k: isi[k] for k in ("c", "macro_f1", "ambang", "tingkat", "masalah")}
    elif a.perintah == "bandingkan":
        hasil = alur.bandingkan(data, isu_uji, _json(keluaran / "validasi.json"),
                                _json(keluaran / "prediksi-indobert.json"))
        simpan("perbandingan.json", hasil)
    elif a.perintah == "ekspor":
        ukuran = alur.ekspor(data, isu_uji, _json(keluaran / "validasi.json"), a.versi,
                             ekspor, buang)
        hasil = {"versi": a.versi, "ukuran_gzip": ukuran}
    else:
        hasil = alur.uji_akhir(data, isu_uji, a.versi_disetujui, ekspor)
    print(json.dumps(hasil, indent=2, ensure_ascii=False))


def main(argv=None):
    try:
        jalankan(_argumen(argv))
    except (alur.Berhenti, DataTidakSah, FileNotFoundError) as galat:
        print(f"BERHENTI: {galat}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
