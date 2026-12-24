"""Jumlah label dan Cohen's kappa antara putaran 1 dan 2."""

from collections import Counter

from .data import ARAH, CIRI, LABEL

KAPPA_MINIMAL = 0.60
CONTOH_MINIMAL = 150


def kappa(a, b):
    """Kesepakatan dua putaran setelah dikurangi kesepakatan karena kebetulan."""
    n = len(a)
    if n == 0:
        return float("nan")
    sepakat = sum(x == y for x, y in zip(a, b, strict=True)) / n
    ca, cb = Counter(a), Counter(b)
    kebetulan = sum(ca[k] * cb[k] for k in ca) / n**2
    return float("nan") if kebetulan == 1 else (sepakat - kebetulan) / (1 - kebetulan)


def periksa(data, isu_uji):
    """Rincian label isu uji sengaja tidak ditampilkan sebelum pengujian akhir."""
    latih = data.latih(isu_uji)
    jumlah = {}
    for isu in sorted({b.isu for b in data.putaran("1")}):
        baris = [b for b in data.putaran("1") if b.isu == isu]
        jumlah[isu] = {"total": len(baris)}
        if isu != isu_uji:
            jumlah[isu] |= {a: sum(b.arah == a for b in baris) for a in ARAH}
            jumlah[isu] |= {c: sum(getattr(b, c) for b in baris) for c in CIRI}

    masalah = []
    for c in CIRI:
        banyak = sum(getattr(b, c) for b in latih)
        if banyak < CONTOH_MINIMAL:
            masalah.append(f"contoh {c} baru {banyak}, minimal {CONTOH_MINIMAL}")

    pertama = {b.id: b for b in data.putaran("1")}
    pasangan = [(pertama[b.id], b) for b in data.putaran("2") if b.id in pertama]
    if not pasangan:
        masalah.append("putaran 2 belum ada, kappa belum bisa dihitung")
    hasil_kappa = {}
    for l in LABEL:
        nilai = kappa([getattr(x, l) for x, _ in pasangan],
                      [getattr(y, l) for _, y in pasangan])
        hasil_kappa[l] = {"nilai": None if nilai != nilai else nilai, "n": len(pasangan)}
        if pasangan and not nilai >= KAPPA_MINIMAL:
            masalah.append(f"kappa {l} {nilai:.2f}, minimal {KAPPA_MINIMAL:.2f}")

    return {"jumlah": jumlah, "lewati": len({i for i, p in data.lewati if p == "1"}),
            "kappa": hasil_kappa, "masalah": masalah}
