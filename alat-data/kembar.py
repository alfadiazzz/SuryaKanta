"""Pencarian komentar kembar dan hampir kembar."""

import math
import re
import unicodedata
from collections import Counter, defaultdict

BATAS_KEMIRIPAN = 0.85


def kunci(teks):
    """Bentuk ringkas untuk membandingkan: tanpa tanda baca, emoji, dan huruf berulang."""
    teks = unicodedata.normalize("NFKC", teks).casefold()
    teks = re.sub(r"[\W_]+", " ", teks).strip()
    return re.sub(r"(\D)\1+", r"\1", teks)


def _potongan(teks):
    isi = f" {kunci(teks)} "
    return {isi[i : i + 3] for i in range(max(1, len(isi) - 2))}


def buang_kembar(daftar_teks, batas=BATAS_KEMIRIPAN):
    """Mengembalikan indeks teks yang dipertahankan. Teks yang lebih awal didahulukan.

    Kemiripan adalah indeks Jaccard dari potongan tiga huruf. Tiap teks hanya
    dibandingkan dengan teks yang berbagi potongan langka, dan hasilnya tetap eksak.
    """
    himpunan = [_potongan(t) for t in daftar_teks]
    frekuensi = Counter(p for h in himpunan for p in h)
    indeks = defaultdict(list)
    simpan = []
    for i, isi in enumerate(himpunan):
        urut = sorted(isi, key=lambda p: (frekuensi[p], p))
        awalan = urut[: len(urut) - math.ceil(batas * len(urut) - 1e-9) + 1]
        calon = {j for p in awalan for j in indeks[p]}
        if any(_mirip(isi, himpunan[j], batas) for j in calon):
            continue
        simpan.append(i)
        for p in awalan:
            indeks[p].append(i)
    return simpan


def _mirip(a, b, batas):
    if min(len(a), len(b)) < batas * max(len(a), len(b)):
        return False
    irisan = len(a & b)
    return irisan >= batas * (len(a) + len(b) - irisan)
