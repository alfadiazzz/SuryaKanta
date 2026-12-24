import math

import pytest

import karangan
from suryakanta_ml.data import baca
from suryakanta_ml.periksa_label import kappa, periksa


def test_kappa_dihitung_dari_kesepakatan_di_atas_kebetulan():
    # Sepakat 7 dari 10; peluang kebetulan 0,5*0,6 + 0,5*0,4 = 0,5.
    a = [1] * 5 + [0] * 5
    b = [1, 1, 1, 1, 0, 1, 1, 0, 0, 0]
    assert kappa(a, b) == pytest.approx((0.7 - 0.5) / 0.5)


def test_kappa_tidak_terdefinisi_jika_semua_label_sama():
    assert math.isnan(kappa([0, 0, 0], [0, 0, 0]))


def laporan(tmp_path, isi):
    karangan.tulis(tmp_path, *isi)
    return periksa(baca(tmp_path), "isu_uji")


def test_label_konsisten_lolos(tmp_path):
    hasil = laporan(tmp_path, karangan.buat(400))
    assert hasil["kappa"]["serang"]["nilai"] == 1.0
    assert hasil["masalah"] == []


def test_label_tidak_konsisten_dilaporkan(tmp_path):
    hasil = laporan(tmp_path, karangan.buat(400, salah=0.4))
    assert hasil["kappa"]["serang"]["nilai"] < 0.6
    assert any("kappa serang" in m for m in hasil["masalah"])


def test_ciri_kurang_dari_150_contoh_dilaporkan(tmp_path):
    hasil = laporan(tmp_path, karangan.buat(60))
    assert any("contoh serang" in m for m in hasil["masalah"])


def test_tanpa_putaran_2_dilaporkan(tmp_path):
    komentar, label = karangan.buat(400)
    hasil = laporan(tmp_path, (komentar, [b for b in label if b["putaran"] == "1"]))
    assert any("putaran 2" in m for m in hasil["masalah"])


def test_rincian_label_isu_uji_disembunyikan(tmp_path):
    hasil = laporan(tmp_path, karangan.buat(60))
    assert hasil["jumlah"]["isu_uji"] == {"total": 60}
    assert hasil["jumlah"]["isu_a"]["total"] == 60
    assert "pro" in hasil["jumlah"]["isu_a"]
