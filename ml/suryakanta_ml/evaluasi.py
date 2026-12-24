"""Ukuran per label, dua batas layak tayang, dan pemilihan ambang."""

from collections import Counter
from dataclasses import dataclass

from scipy.stats import beta

from .data import ARAH, CIRI, LABEL
from .tingkat import tingkat_dari_label, tingkat_dari_peluang

BATAS_RENDAH_JADI_TINGGI = 0.05
BATAS_PRESISI_TINGGI = 0.80
BATAS_TIDAK_YAKIN = 0.20
AMBANG_NETRAL = {"arah": 0.0, "serang": 0.5, "slogan": 0.5, "pujian": 0.5}

_PILIHAN_CIRI = [n / 100 for n in range(30, 95, 5)]
_PILIHAN_ARAH = [n / 100 for n in range(35, 85, 5)]


@dataclass(frozen=True)
class Prediksi:
    id: str
    isu: str
    sebab: str | None  # terlalu_pendek atau kata_asing
    label: dict
    peluang: dict

    def tebakan(self, label, ambang):
        p = self.peluang[label]
        return max(p, key=p.get) if label == "arah" else int(p >= ambang[label])


def rentang(k, n, yakin=0.95):
    """Rentang ketidakpastian Clopper-Pearson untuk k dari n."""
    if n == 0:
        return 0.0, 1.0
    sisa = (1 - yakin) / 2
    return (0.0 if k == 0 else float(beta.ppf(sisa, k, n - k + 1)),
            1.0 if k == n else float(beta.ppf(1 - sisa, k + 1, n - k)))


def _bagi(a, b):
    return a / b if b else 0.0


def ringkas_label(prediksi, ambang):
    hasil = {}
    for l in LABEL:
        pasangan = Counter((p.label[l], p.tebakan(l, ambang)) for p in prediksi)
        kelas = {}
        for k in ARAH if l == "arah" else (0, 1):
            benar = pasangan[k, k]
            asli = sum(n for (a, _), n in pasangan.items() if a == k)
            ditebak = sum(n for (_, t), n in pasangan.items() if t == k)
            kelas[str(k)] = {"precision": _bagi(benar, ditebak), "recall": _bagi(benar, asli),
                             "f1": _bagi(2 * benar, asli + ditebak), "jumlah": asli}
        tabel = {}
        for (asli, tebak), n in sorted(pasangan.items()):
            tabel.setdefault(str(asli), {})[str(tebak)] = n
        hasil[l] = {"kelas": kelas, "tabel": tabel,
                    "macro_f1": sum(k["f1"] for k in kelas.values()) / len(kelas)}
    return hasil


def macro_f1(prediksi):
    """Macro-F1 tiap label tanpa ambang khusus, supaya kedua model dinilai setara."""
    per_label = {l: r["macro_f1"] for l, r in ringkas_label(prediksi, AMBANG_NETRAL).items()}
    return {"per_label": per_label, "rata": sum(per_label.values()) / len(per_label)}


def _proporsi(k, n):
    return {"k": k, "n": n, "nilai": _bagi(k, n), "rentang": list(rentang(k, n))}


def ringkas_tingkat(prediksi, ambang):
    """Bandingkan tingkat dari label manual dengan tingkat dari model."""
    pasangan = Counter()
    for p in prediksi:
        if p.sebab:
            asli = tebak = "tidak_yakin"
        else:
            asli = tingkat_dari_label(*(p.label[l] for l in LABEL))
            tebak, _ = tingkat_dari_peluang(p.peluang, ambang)
        pasangan[asli, tebak] += 1
    tabel = {}
    for (asli, tebak), n in sorted(pasangan.items()):
        tabel.setdefault(asli, {})[tebak] = n

    rendah = _proporsi(pasangan["rendah", "tinggi"],
                       sum(n for (a, _), n in pasangan.items() if a == "rendah"))
    tinggi = _proporsi(pasangan["tinggi", "tinggi"],
                       sum(n for (_, t), n in pasangan.items() if t == "tinggi"))
    ragu = _proporsi(sum(n for (_, t), n in pasangan.items() if t == "tidak_yakin"),
                     len(prediksi))
    return {"tabel": tabel, "rendah_jadi_tinggi": rendah, "presisi_tinggi": tinggi,
            "tidak_yakin": ragu,
            "memenuhi_batas": (rendah["n"] > 0 and tinggi["n"] > 0
                               and rendah["nilai"] <= BATAS_RENDAH_JADI_TINGGI
                               and tinggi["nilai"] >= BATAS_PRESISI_TINGGI)}


def pilih_ambang(prediksi):
    """Pilih ambang dari prediksi validasi antarisu, tidak pernah dari isu uji.

    1. Tiap ciri: ambang dengan F1 "ya" tertinggi; jika seri, ambil yang lebih tinggi.
    2. Naikkan ambang arah dan serang sampai kedua batas layak tayang tercapai dan
       hasil tidak yakin paling banyak 20%. Di antara yang lolos, ambil yang paling
       banyak menemukan "tinggi", lalu yang paling jarang tidak yakin.
    """
    def f1_ya(ciri, nilai):
        benar = sum(p.label[ciri] == 1 and p.peluang[ciri] >= nilai for p in prediksi)
        jumlah = sum((p.label[ciri] == 1) + (p.peluang[ciri] >= nilai) for p in prediksi)
        return _bagi(2 * benar, jumlah)

    dasar = {c: max(_PILIHAN_CIRI, key=lambda n: (f1_ya(c, n), n)) for c in CIRI}

    def nilai(ambang):
        r = ringkas_tingkat(prediksi, ambang)
        lebih = (max(0, r["rendah_jadi_tinggi"]["nilai"] - BATAS_RENDAH_JADI_TINGGI)
                 + max(0, BATAS_PRESISI_TINGGI - r["presisi_tinggi"]["nilai"])
                 + max(0, r["tidak_yakin"]["nilai"] - BATAS_TIDAK_YAKIN))
        return (-round(lebih, 9), r["presisi_tinggi"]["k"], -r["tidak_yakin"]["k"],
                ambang["serang"], ambang["arah"])

    return max(({**dasar, "arah": a, "serang": s}
                for a in _PILIHAN_ARAH for s in _PILIHAN_CIRI if s >= dasar["serang"]),
               key=nilai)
