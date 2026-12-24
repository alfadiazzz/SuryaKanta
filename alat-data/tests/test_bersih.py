"""Semua teks di sini karangan."""

import sys
from pathlib import Path

import pytest

import bersih


@pytest.mark.parametrize(
    "mentah, hasil",
    [
        ("Setuju @budi_99 programnya bagus", "Setuju programnya bagus"),
        ("＠budi.santoso setuju", "setuju"),
        ("kirim ke contoh.nama+a@surel.co.id ya", "kirim ke ya"),
        ("lihat https://contoh.com/a?b=1 dulu", "lihat dulu"),
        ("cek WWW.contoh.net sekarang", "cek sekarang"),
        ("cek contoh.go.id sekarang", "cek sekarang"),
        ("chat wa.me/6281200001111 ya", "chat ya"),
        ("hubungi 0812-0000-1111 segera", "hubungi segera"),
        ("hubungi +62 812 0000 1111 segera", "hubungi segera"),
        ("hubungi (021) 5550-1234 segera", "hubungi segera"),
        ("wa 81200001111 ya", "wa ya"),
        ("nik 3174000000000001 saya", "nik saya"),
        ("setuju @  budi ya", "setuju ya"),
        ("setuju @ \n budi ya", "setuju ya"),
        ("RT @orang_1: program ini bagus", "program ini bagus"),
        ("A &amp; B", "A & B"),
        ("081\u200b200001111 nomor", "nomor"),
    ],
)
def test_data_pribadi_dihapus(mentah, hasil):
    assert bersih.bersihkan(mentah) == hasil
    assert bersih.cari_data_pribadi(hasil) == []


@pytest.mark.parametrize(
    "teks",
    [
        "MANTAP!!! #LanjutkanTerus 👍🏽 ???",
        "Keluarga 👨‍👩‍👧 senang",
        "Anggarannya 71.000.000.000.000 rupiah",
        "Dana 8.000.000.000 dan 15000 per porsi",
        "Jam 07.00-12.00 dan 13.00-15.00",
        "Tahun 2024-2025, tanggal 24-12-2026",
        "Sudah bagus.Tapi telat.to the point saja",
        "baris satu\nbaris dua",
    ],
)
def test_teks_biasa_tidak_berubah(teks):
    assert bersih.bersihkan(teks) == teks
    assert bersih.cari_data_pribadi(teks) == []


def test_pemeriksaan_menemukan_data_pribadi():
    assert bersih.cari_data_pribadi("a@b.com") == ["email", "mention"]
    assert "telepon" in bersih.cari_data_pribadi("0812 0000 1111")
    assert "tautan" in bersih.cari_data_pribadi("http://x.y")


def test_nama_akun_khas_dihapus_kata_biasa_tidak():
    akun = bersih.pola_akun(["warga_01", "indonesia", "@siti.a", "2024", ""])
    assert bersih.bersihkan("Kata Warga_01 dan siti.a, indonesia maju 2024", akun) == (
        "Kata dan , indonesia maju 2024"
    )
    assert bersih.pola_akun(["indonesia"]) is None


def test_jumlah_kata():
    assert bersih.jumlah_kata("Bagus!!! 👍 #LanjutkanTerus ya...") == 3
    assert bersih.jumlah_kata("👍👍") == 0
    assert bersih.jumlah_kata("anak-anak 𝗵𝗲𝗯𝗮𝘁 программа ## #___") == 3


def test_jumlah_kata_sama_dengan_ml():
    ml = Path(__file__).resolve().parents[2] / "ml"
    sys.path.insert(0, str(ml))
    try:
        from suryakanta_ml import contoh_uji, praproses
    finally:
        sys.path.remove(str(ml))
    for teks in contoh_uji.teks_contoh():
        assert bersih.jumlah_kata(teks) == len(praproses.kata(teks)), repr(teks[:60])
