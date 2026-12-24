from dataclasses import replace

import pytest

import karangan
from suryakanta_ml.data import baca
from suryakanta_ml.pembagian import buang_kembar, lipatan


@pytest.fixture
def data(tmp_path):
    karangan.tulis(tmp_path, *karangan.buat(40))
    return baca(tmp_path)


def test_tiap_isu_latih_disisihkan_satu_kali(data):
    hasil = lipatan(data, "isu_uji")
    assert [l.isu for l in hasil] == ["isu_a", "isu_b", "isu_c"]
    for l in hasil:
        assert {b.isu for b in l.validasi} == {l.isu}
        assert l.isu not in {b.isu for b in l.latih}


def test_tidak_ada_isu_uji_di_lipatan_mana_pun(data):
    for l in lipatan(data, "isu_uji"):
        assert "isu_uji" not in {b.isu for b in l.latih + l.validasi}


def test_komentar_hampir_kembar_dibuang_dari_sisi_latih():
    from suryakanta_ml.data import Baris
    asal = Baris("1", "isu_a", "Program makan gratis ini sangat membantu anak sekolah di desa kami",
                 "acak", "1", "pro", 0, 0, 0)
    kembar = replace(asal, id="2", isu="isu_b",
                     teks="program makan gratis ini sangat membantu anak sekolah di desa kamiii!!!")
    beda = replace(asal, id="3", isu="isu_b", teks="Kapan jadwal pembagian menu minggu depan diumumkan")
    assert [b.id for b in buang_kembar([kembar, beda], [asal])] == ["3"]


def test_kembar_antar_isu_tidak_berada_di_dua_sisi(tmp_path):
    komentar, label = karangan.buat(40)
    komentar[0]["teks"] = komentar[40]["teks"] + " !!"
    karangan.tulis(tmp_path, komentar, label)
    for l in lipatan(baca(tmp_path), "isu_uji"):
        id_ = {b.id for b in l.latih}, {b.id for b in l.validasi}
        for sisi, lain in (id_, id_[::-1]):
            assert not (komentar[0]["id"] in sisi and komentar[40]["id"] in lain)
