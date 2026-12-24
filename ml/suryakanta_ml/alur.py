"""Langkah kerja: pembagian, validasi antarisu, perbandingan, ekspor, uji akhir."""

import gzip
import hashlib
import json
import platform
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy
import scipy
import sklearn

from . import praproses
from .contoh_uji import teks_contoh
from .data import LABEL
from .evaluasi import (BATAS_TIDAK_YAKIN, Prediksi, macro_f1, pilih_ambang, ringkas_label,
                       ringkas_tingkat)
from .model_ringan import bulatkan, latih, muat, peluang
from .pembagian import latih_bersih, lipatan
from .periksa_label import periksa
from .tingkat import sebab_teks

PILIHAN_C = (0.5, 2.0, 8.0)
SELISIH_MENANG = 0.05
UKURAN_MAKSIMAL = 3_000_000
MINIMAL_RENDAH = 50
MINIMAL_TINGGI = 20


class Berhenti(RuntimeError):
    """Pekerjaan harus berhenti dan ditanyakan ke Syahrial."""


def _sekarang():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _sidik(isi):
    teks = json.dumps(isi, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(teks.encode()).hexdigest()


def _baca(jalur):
    return json.loads(jalur.read_text(encoding="utf-8"))


def _tulis(jalur, isi, rapat=False):
    teks = json.dumps(isi, ensure_ascii=False, allow_nan=False,
                      **({"separators": (",", ":")} if rapat else {"indent": 2}))
    jalur.write_text(teks + "\n", encoding="utf-8")


def versi_pustaka():
    return {"python": platform.python_version(), "numpy": numpy.__version__,
            "scipy": scipy.__version__, "scikit-learn": sklearn.__version__}


def _pastikan_label_layak(data, isu_uji, setuju_contoh_kurang):
    masalah = [m for m in periksa(data, isu_uji)["masalah"]
               if not (setuju_contoh_kurang and m.startswith("contoh "))]
    if masalah:
        raise Berhenti("label belum layak dilatih: " + "; ".join(masalah))


def _prediksi(baris, peluang_, kata_dikenal):
    return [Prediksi(b.id, b.isu, sebab_teks(praproses.kata(b.teks), kata_dikenal),
                     {l: getattr(b, l) for l in LABEL}, p)
            for b, p in zip(baris, peluang_, strict=True)]


def _tebak(model, baris):
    siap = muat(model)
    return _prediksi(baris, [peluang(siap, b.teks) for b in baris],
                     set(model["kata_dikenal"]))


def pembagian(data, isu_uji):
    """Pembagian data berisi id saja, dipakai bersama oleh kedua model."""
    isi = {"isu_uji": isu_uji,
           "lipatan": [{"isu": l.isu, "latih": [b.id for b in l.latih],
                        "validasi": [b.id for b in l.validasi]}
                       for l in lipatan(data, isu_uji)]}
    return isi | {"sidik": _sidik(isi)}


def _rata_macro_f1(per_isu):
    """Rata-rata antarisu, sehingga isu yang datanya banyak tidak mendominasi."""
    nilai = {isu: macro_f1(p) for isu, p in per_isu.items()}
    return {"rata": sum(n["rata"] for n in nilai.values()) / len(nilai),
            "per_label": {l: sum(n["per_label"][l] for n in nilai.values()) / len(nilai)
                          for l in LABEL},
            "per_isu": {isu: n["rata"] for isu, n in nilai.items()}}


def validasi(data, isu_uji, seed, pilihan_c=PILIHAN_C, buang=frozenset(),
             setuju_contoh_kurang=False):
    """Pilih C dan ambang lewat validasi silang antarisu."""
    _pastikan_label_layak(data, isu_uji, setuju_contoh_kurang)
    bagian = lipatan(data, isu_uji)
    percobaan = {}
    for c in pilihan_c:
        prediksi = {l.isu: _tebak(latih(l.latih, c, seed, buang), l.validasi) for l in bagian}
        percobaan[c] = _rata_macro_f1(prediksi), prediksi
    c = max(percobaan, key=lambda c: (percobaan[c][0]["rata"], -c))
    nilai, prediksi = percobaan[c]
    semua = [p for isi in prediksi.values() for p in isi]
    ambang = pilih_ambang(semua)
    tingkat = ringkas_tingkat(semua, ambang)

    masalah = []
    if tingkat["tidak_yakin"]["nilai"] > BATAS_TIDAK_YAKIN:
        masalah.append("hasil tidak yakin lebih dari 20% pada validasi")
    if not tingkat["memenuhi_batas"]:
        masalah.append("batas layak tayang tidak tercapai pada validasi")
    return {"isu_uji": isu_uji, "seed": seed, "sidik_pembagian": pembagian(data, isu_uji)["sidik"],
            "c": c, "percobaan_c": {str(k): v[0]["rata"] for k, v in percobaan.items()},
            "macro_f1": nilai, "ambang": ambang, "label": ringkas_label(semua, ambang),
            "tingkat": tingkat, "sebab_tidak_yakin": _sebab_tidak_yakin(semua, ambang),
            "per_isu": {isu: {"label": ringkas_label(p, ambang),
                              "tingkat": ringkas_tingkat(p, ambang)}
                        for isu, p in prediksi.items()},
            "pustaka": versi_pustaka(), "masalah": masalah}


def _sebab_tidak_yakin(prediksi, ambang):
    sebab = Counter(p.sebab or "arah_ragu" for p in prediksi
                    if p.sebab or max(p.peluang["arah"].values()) < ambang["arah"])
    return dict(sorted(sebab.items()))


def bandingkan(data, isu_uji, validasi_ringan, indobert):
    """Bandingkan IndoBERT dengan model ringan pada pembagian yang sama persis."""
    bagi = pembagian(data, isu_uji)
    if not bagi["sidik"] == indobert["sidik"] == validasi_ringan["sidik_pembagian"]:
        raise Berhenti("pembagian data kedua model tidak sama")
    baris = {b.id: b for b in data.latih(isu_uji)}
    prediksi = {}
    for l in bagi["lipatan"]:
        hilang = [i for i in l["validasi"] if i not in indobert["peluang"]]
        if hilang:
            raise Berhenti(f"prediksi IndoBERT tidak lengkap: {len(hilang)} komentar hilang")
        isi = [baris[i] for i in l["validasi"]]
        prediksi[l["isu"]] = [Prediksi(b.id, b.isu, None, {n: getattr(b, n) for n in LABEL},
                                       indobert["peluang"][b.id]) for b in isi]
    nilai = _rata_macro_f1(prediksi)
    selisih = nilai["rata"] - validasi_ringan["macro_f1"]["rata"]
    return {"ringan": validasi_ringan["macro_f1"], "indobert": nilai, "selisih": selisih,
            "indobert_menang": round(selisih, 9) >= SELISIH_MENANG}


def ekspor(data, isu_uji, hasil_validasi, versi, folder, buang=frozenset()):
    """Latih dengan semua isu latih, bulatkan bobot, lalu tulis berkas K4."""
    folder = Path(folder)
    catatan_uji = folder / "catatan-uji.json"
    if catatan_uji.exists() and _baca(catatan_uji)["isu_uji"] == isu_uji:
        raise Berhenti("isu uji ini sudah dipakai menguji model; perbaikan perlu isu uji baru")
    if (hasil_validasi["isu_uji"] != isu_uji
            or hasil_validasi["sidik_pembagian"] != pembagian(data, isu_uji)["sidik"]):
        raise Berhenti("validasi berasal dari pembagian data yang berbeda; jalankan ulang")

    isi = latih(latih_bersih(data, isu_uji), hasil_validasi["c"], hasil_validasi["seed"], buang)
    model = bulatkan({"versi": versi, "dibuat": _sekarang(), "mode": "eksperimen",
                      "praproses": praproses.VERSI, **isi,
                      "ambang": hasil_validasi["ambang"]})
    ukuran = len(gzip.compress(json.dumps(model, ensure_ascii=False,
                                          separators=(",", ":")).encode(), mtime=0))
    if ukuran > UKURAN_MAKSIMAL:
        raise Berhenti(f"model {ukuran} bita setelah gzip, melebihi 3 MB")

    siap = muat(model)
    folder.mkdir(parents=True, exist_ok=True)
    _tulis(folder / "model.json", model, rapat=True)
    _tulis(folder / "contoh-uji.json",
           [{"teks": t, "peluang": peluang(siap, t)} for t in teks_contoh()])
    _tulis(folder / "catatan-latih.json",
           {"versi": versi, "sidik_model": _sidik_model(model), "ukuran_gzip": ukuran,
            "validasi": hasil_validasi})
    return ukuran


def _sidik_model(model):
    """Mode tidak ikut dihitung karena baru ditentukan oleh pengujian akhir."""
    return _sidik({k: v for k, v in model.items() if k != "mode"})


def uji_akhir(data, isu_uji, versi_disetujui, folder):
    """Pengujian akhir satu kali. Skor hanya dibuka jika datanya sudah cukup."""
    folder = Path(folder)
    model, latihan = _baca(folder / "model.json"), _baca(folder / "catatan-latih.json")
    if model["versi"] != versi_disetujui:
        raise Berhenti("versi yang disetujui tidak sama dengan versi model")
    if latihan["validasi"]["isu_uji"] != isu_uji:
        raise Berhenti("isu uji tidak sama dengan isu uji saat model dilatih")
    sidik = _sidik_model(model)
    if sidik != latihan["sidik_model"]:
        raise Berhenti("model berubah sejak diekspor")
    jalur = folder / "catatan-uji.json"
    catatan = _baca(jalur) if jalur.exists() else {"isu_uji": isu_uji, "percobaan": []}
    if any(p["sah"] for p in catatan["percobaan"]):
        raise Berhenti("pengujian akhir sudah pernah dijalankan")

    prediksi = _tebak(model, data.uji(isu_uji))
    tingkat = ringkas_tingkat(prediksi, model["ambang"])
    kurang = []
    if tingkat["rendah_jadi_tinggi"]["n"] < MINIMAL_RENDAH:
        kurang.append("komentar yang seharusnya rendah belum cukup")
    if tingkat["presisi_tinggi"]["n"] < MINIMAL_TINGGI:
        kurang.append("hasil tinggi belum cukup")
    waktu = _sekarang()
    catatan["percobaan"].append({"waktu": waktu, "versi": model["versi"], "sidik_model": sidik,
                                 "sah": not kurang, "kurang": kurang})
    _tulis(jalur, catatan)
    if kurang:
        return {"sah": False, "kurang": kurang}

    mode = "penuh" if tingkat["memenuhi_batas"] else "eksperimen"
    pemeriksaan = periksa(data, isu_uji)
    uji = Counter(p.label["arah"] for p in prediksi)
    pemeriksaan["jumlah"][isu_uji] |= dict(uji) | {
        c: sum(p.label[c] for p in prediksi) for c in LABEL[1:]}
    ringkasan = {"versi": model["versi"], "tanggal_uji": waktu, "mode": mode,
                 "isu_uji": isu_uji, "jumlah": pemeriksaan["jumlah"],
                 "kappa": pemeriksaan["kappa"],
                 "label": ringkas_label(prediksi, model["ambang"]),
                 "sebab_tidak_yakin": _sebab_tidak_yakin(prediksi, model["ambang"]), **tingkat}
    _tulis(folder / "ringkasan-hasil.json", ringkasan)
    _tulis(folder / "model.json", model | {"mode": mode}, rapat=True)
    return {"sah": True, "ringkasan": ringkasan}
