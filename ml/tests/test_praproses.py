import pytest

from suryakanta_ml.praproses import kata, ngram_huruf, ngram_kata


@pytest.mark.parametrize("teks, harapan", [
    ("Program INI bagus", ["program", "ini", "bagus"]),
    ("anak-anak senang", ["anak", "anak", "senang"]),
    ("bagus,\nmantap!", ["bagus", "mantap"]),
    ("keren 👍🏽 banget", ["keren", "banget"]),
    ("👍👍 !!!", []),
    ("", []),
])
def test_teks_dipecah_menjadi_kata_huruf_kecil(teks, harapan):
    assert kata(teks) == harapan


@pytest.mark.parametrize("teks, harapan", [
    ("#LanjutkanTerus!", ["#lanjutkanterus"]),
    ("#dukung_program ini", ["#dukung_program", "ini"]),
    ("#satu#dua", ["#satu", "#dua"]),
    ("nomor # satu", ["nomor", "satu"]),
    ("snake_case", ["snake", "case"]),
    ("a#b", ["a", "#b"]),
    ("#___", []),
])
def test_satu_tagar_menjadi_satu_kata(teks, harapan):
    assert kata(teks) == harapan


@pytest.mark.parametrize("teks, harapan", [
    ("bangeeeet", ["banget"]),
    ("BANGEEEt", ["banget"]),
    ("maaf", ["maaf"]),
    ("1000 porsi", ["1000", "porsi"]),
    ("#Majuuuu", ["#maju"]),
])
def test_huruf_berulang_tiga_kali_atau_lebih_diringkas(teks, harapan):
    assert kata(teks) == harapan


@pytest.mark.parametrize("teks, harapan", [
    ("𝗵𝗲𝗯𝗮𝘁", ["hebat"]),
    ("café", ["cafe"]),
    ("cafe\u0301", ["cafe"]),
    ("ＭＡＪＵ", ["maju"]),
    ("слава maju", ["maju"]),
])
def test_huruf_hias_dan_aksen_disamakan(teks, harapan):
    assert kata(teks) == harapan


def test_ngram_kata_memuat_satu_dan_dua_kata():
    assert ngram_kata(["barisan", "sakit", "hati"], 1, 2) == [
        "barisan", "sakit", "hati", "barisan sakit", "sakit hati"]


def test_ngram_huruf_tidak_melintasi_batas_kata():
    assert ngram_huruf(["ya", "ok"], 3, 4) == [
        " ya", "ya ", " ya ", " ok", "ok ", " ok "]
