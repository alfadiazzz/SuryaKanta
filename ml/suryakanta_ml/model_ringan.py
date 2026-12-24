"""TF-IDF kata dan potongan huruf dengan regresi logistik.

Bentuk model sama dengan model.json (kontrak K4), jadi fungsi peluang() di sini
adalah acuan untuk mesin TypeScript. Rumusnya ditulis di ml/PRAPROSES.md.
"""

import math
from collections import Counter

import numpy as np
from scipy.sparse import csr_matrix
from sklearn.linear_model import LogisticRegression

from . import praproses
from .data import ARAH, CIRI, DataTidakSah

NGRAM_KATA = (1, 2)
NGRAM_HURUF = (3, 5)
MINIMAL_KOSAKATA = 3
MINIMAL_DIKENAL = 2
DESIMAL = 6


def _istilah(kata):
    return {"kata": praproses.ngram_kata(kata, *NGRAM_KATA),
            "huruf": praproses.ngram_huruf(kata, *NGRAM_HURUF)}


def _blok(dokumen, ngram):
    n = len(dokumen)
    muncul = Counter(i for d in dokumen for i in set(d))
    istilah = sorted(i for i, df in muncul.items() if df >= MINIMAL_KOSAKATA)
    return {"ngram": list(ngram), "istilah": istilah,
            "idf": [math.log((1 + n) / (1 + muncul[i])) + 1 for i in istilah]}


def vektor_istilah(istilah, blok, posisi=None):
    """TF-IDF satu blok, dinormalkan sehingga panjang vektornya 1."""
    posisi = posisi or {i: n for n, i in enumerate(blok["istilah"])}
    v = {posisi[i]: tf * blok["idf"][posisi[i]]
         for i, tf in Counter(istilah).items() if i in posisi}
    panjang = math.sqrt(sum(x * x for x in v.values()))
    return {i: x / panjang for i, x in v.items()} if panjang else {}


def muat(model):
    """Siapkan model untuk dipakai berulang: indeks istilah dihitung sekali."""
    return model | {"_posisi": {b: {i: n for n, i in enumerate(model[b]["istilah"])}
                                for b in ("kata", "huruf")}}


def vektor(model, kata):
    """Vektor gabungan: istilah kata dulu, lalu istilah huruf."""
    posisi = model.get("_posisi", {})
    istilah = _istilah(kata)
    awal = len(model["kata"]["istilah"])
    v = vektor_istilah(istilah["kata"], model["kata"], posisi.get("kata"))
    h = vektor_istilah(istilah["huruf"], model["huruf"], posisi.get("huruf"))
    return v | {awal + i: x for i, x in h.items()}


def latih(baris, c, seed, buang=frozenset()):
    """Latih satu pengklasifikasi untuk arah dan satu untuk tiap ciri.

    `buang` berisi nama pribadi yang tidak boleh masuk kosakata.
    """
    kata = [[k for k in praproses.kata(b.teks) if k not in buang] for b in baris]
    istilah = [_istilah(k) for k in kata]
    dikenal = Counter(k for d in kata for k in set(d))
    model = {"kata": _blok([i["kata"] for i in istilah], NGRAM_KATA),
             "huruf": _blok([i["huruf"] for i in istilah], NGRAM_HURUF),
             "kata_dikenal": sorted(k for k, n in dikenal.items() if n >= MINIMAL_DIKENAL)}

    siap = muat(model)
    vektor_ = [vektor(siap, k) for k in kata]
    ukuran = len(model["kata"]["istilah"]) + len(model["huruf"]["istilah"])
    x = csr_matrix((np.array([v for d in vektor_ for v in d.values()], dtype=float),
                    [i for d in vektor_ for i in d],
                    np.cumsum([0] + [len(d) for d in vektor_])), shape=(len(baris), ukuran))

    def cocokkan(label, kelas):
        if set(label) != set(kelas):
            raise DataTidakSah(f"data latih harus memuat semua nilai {kelas}")
        return LogisticRegression(alpha=1 / c, class_weight="balanced", max_iter=2000,
                                  random_state=seed).fit(x, label)

    arah = cocokkan([b.arah for b in baris], ARAH)
    model["arah"] = {"kelas": [str(k) for k in arah.classes_],
                     "bobot": arah.coef_.tolist(), "intercept": arah.intercept_.tolist()}
    for ciri in CIRI:
        m = cocokkan([getattr(b, ciri) for b in baris], (0, 1))
        model[ciri] = {"bobot": m.coef_[0].tolist(), "intercept": float(m.intercept_[0])}
    return model


def _skor(bobot, intercept, v):
    return intercept + sum(bobot[i] * x for i, x in v.items())


def peluang(model, teks):
    v = vektor(model, praproses.kata(teks))
    a = model["arah"]
    skor = [_skor(w, b, v) for w, b in zip(a["bobot"], a["intercept"], strict=True)]
    terbesar = max(skor)
    eksp = [math.exp(s - terbesar) for s in skor]
    hasil = {"arah": {k: e / sum(eksp) for k, e in zip(a["kelas"], eksp, strict=True)}}
    for ciri in CIRI:
        hasil[ciri] = 1 / (1 + math.exp(-_skor(model[ciri]["bobot"],
                                               model[ciri]["intercept"], v)))
    return hasil


def bulatkan(nilai):
    if isinstance(nilai, float):
        return round(nilai, DESIMAL)
    if isinstance(nilai, dict):
        return {k: bulatkan(v) for k, v in nilai.items() if k != "_posisi"}
    return [bulatkan(v) for v in nilai] if isinstance(nilai, list) else nilai
