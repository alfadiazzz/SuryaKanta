"""Pembagian data antarisu, tanpa komentar hampir kembar di dua sisi."""

from collections import defaultdict
from dataclasses import dataclass

from .praproses import kata, ngram_huruf

KEMIRIPAN_KEMBAR = 0.8


@dataclass(frozen=True)
class Lipatan:
    isu: str
    latih: list
    validasi: list


def _sidik(teks):
    return frozenset(ngram_huruf(kata(teks), 4, 4)) or frozenset([teks.strip()])


def buang_kembar(baris, acuan):
    """Buang baris yang hampir kembar dengan salah satu acuan (Jaccard 4-huruf)."""
    sidik_acuan = [_sidik(a.teks) for a in acuan]
    letak = defaultdict(list)
    for i, s in enumerate(sidik_acuan):
        for potongan in s:
            letak[potongan].append(i)

    def kembar(b):
        s = _sidik(b.teks)
        sama = defaultdict(int)
        for potongan in s:
            for i in letak.get(potongan, ()):
                sama[i] += 1
        return any(n / (len(s) + len(sidik_acuan[i]) - n) >= KEMIRIPAN_KEMBAR
                   for i, n in sama.items())

    return [b for b in baris if not kembar(b)]


def latih_bersih(data, isu_uji):
    """Semua data latih, tanpa yang hampir kembar dengan komentar isu uji."""
    return buang_kembar(data.latih(isu_uji), data.uji(isu_uji))


def lipatan(data, isu_uji):
    """Satu isu latih disisihkan bergantian."""
    baris = latih_bersih(data, isu_uji)
    hasil = []
    for isu in sorted({b.isu for b in baris}):
        validasi = [b for b in baris if b.isu == isu]
        sisanya = [b for b in baris if b.isu != isu]
        hasil.append(Lipatan(isu, buang_kembar(sisanya, validasi), validasi))
    return hasil
