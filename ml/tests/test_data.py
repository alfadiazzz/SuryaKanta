import pytest

import karangan
from suryakanta_ml.data import DataTidakSah, baca


@pytest.fixture
def isi():
    return karangan.buat(8)


def baca_dari(tmp_path, isi):
    karangan.tulis(tmp_path, *isi)
    return baca(tmp_path)


def test_baca_menggabungkan_komentar_dan_label_putaran_1(tmp_path, isi):
    data = baca_dari(tmp_path, isi)
    baris = data.latih("isu_uji")
    assert len(baris) == 24
    assert baris[0].teks == isi[0][0]["teks"]
    assert baris[0].arah in {"pro", "kontra", "netral"}
    assert baris[0].serang in {0, 1}


def test_latih_tidak_pernah_memuat_isu_uji(tmp_path, isi):
    data = baca_dari(tmp_path, isi)
    assert {b.isu for b in data.latih("isu_uji")} == {"isu_a", "isu_b", "isu_c"}
    assert {b.isu for b in data.uji("isu_uji")} == {"isu_uji"}


def test_isu_uji_wajib_ada_di_data(tmp_path, isi):
    data = baca_dari(tmp_path, isi)
    with pytest.raises(DataTidakSah, match="isu uji"):
        data.latih("salah_ketik")
    with pytest.raises(DataTidakSah, match="isu uji"):
        data.latih(None)


def test_komentar_lewati_dibuang(tmp_path, isi):
    komentar, label = isi
    label[0].update(lewati="1", arah="", serang="", slogan="", pujian="")
    data = baca_dari(tmp_path, isi)
    assert label[0]["id"] not in {b.id for b in data.latih("isu_uji")}


def test_isu_uji_dengan_kata_kunci_ditolak(tmp_path, isi):
    isi[0][-1]["asal"] = "kata_kunci"
    data = baca_dari(tmp_path, isi)
    with pytest.raises(DataTidakSah, match="kata_kunci"):
        data.uji("isu_uji")


def test_uji_coba_memuat_isu_uji_ditolak(tmp_path, isi):
    isi[1].append({**isi[1][-1], "putaran": "uji"})
    data = baca_dari(tmp_path, isi)
    with pytest.raises(DataTidakSah, match="uji coba"):
        data.latih("isu_uji")


@pytest.mark.parametrize("kolom, nilai", [
    ("arah", "mendukung"), ("serang", ""), ("putaran", "3"), ("id", "tidak-ada")])
def test_label_rusak_ditolak(tmp_path, isi, kolom, nilai):
    isi[1][0][kolom] = nilai
    with pytest.raises(DataTidakSah):
        baca_dari(tmp_path, isi)


def test_label_ganda_ditolak(tmp_path, isi):
    isi[1].append(dict(isi[1][0]))
    with pytest.raises(DataTidakSah, match="ganda"):
        baca_dari(tmp_path, isi)


def test_pesan_kesalahan_tidak_memuat_teks_komentar(tmp_path, isi):
    isi[1][0]["arah"] = "mendukung"
    with pytest.raises(DataTidakSah) as galat:
        baca_dari(tmp_path, isi)
    assert isi[0][0]["teks"] not in str(galat.value)
