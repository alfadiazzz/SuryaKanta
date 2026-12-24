"""Pembersihan dan pemecahan kata. Aturannya ditulis di ml/PRAPROSES.md.

Setiap perubahan di sini harus menaikkan VERSI dan disalin ke mesin TypeScript.
"""

import re
import unicodedata

VERSI = "1"

_AKSEN = re.compile("[\u0300-\u036f]")
_BERULANG = re.compile(r"([a-z])\1{2,}")
_KATA = re.compile(r"#[a-z0-9_]+|[a-z0-9]+")
_KE_HURUF_KECIL = {ord(b): ord(b) + 32 for b in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}


def normalkan(teks):
    """Samakan bentuk huruf: huruf hias jadi biasa, aksen hilang, huruf kecil."""
    teks = _AKSEN.sub("", unicodedata.normalize("NFKD", teks))
    return _BERULANG.sub(r"\1", teks.translate(_KE_HURUF_KECIL))


def kata(teks):
    """Daftar kata. Satu tagar menjadi satu kata yang diawali '#'."""
    return [k for k in _KATA.findall(normalkan(teks)) if k.strip("#_")]


def ngram_kata(daftar, awal, akhir):
    return [" ".join(daftar[i:i + n])
            for n in range(awal, akhir + 1)
            for i in range(len(daftar) - n + 1)]


def ngram_huruf(daftar, awal, akhir):
    """Potongan huruf per kata, dengan satu spasi sebagai penanda batas kata."""
    hasil = []
    for k in daftar:
        berbatas = f" {k} "
        for n in range(awal, akhir + 1):
            hasil += [berbatas[i:i + n] for i in range(len(berbatas) - n + 1)]
    return hasil
