"""Semua komentar di sini karangan."""

import csv
from datetime import datetime, timedelta, timezone

import pytest

from penyimpanan import KOLOM_LABEL, Ditolak, Penyimpanan

AWAL = datetime(2027, 1, 1, tzinfo=timezone.utc)
PRO = {"arah": "pro", "serang": True, "slogan": False, "pujian": False, "lewati": False}
LEWATI = {"arah": "pro", "serang": True, "slogan": True, "pujian": True, "lewati": True}


class Jam:
    def __init__(self):
        self.kini = AWAL

    def __call__(self):
        self.kini += timedelta(seconds=10)
        return self.kini


def tulis_komentar(folder, n, isu=("mbg", "uji")):
    with open(folder / "komentar.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "isu", "sumber", "teks", "asal"])
        for i in range(n):
            w.writerow([f"k{i}", isu[i % len(isu)], "karangan", f"Komentar karangan nomor {i}\n👍", "acak"])


@pytest.fixture
def alat(tmp_path):
    tulis_komentar(tmp_path, 20)
    jam = Jam()

    def buat(isu_uji="uji"):
        return Penyimpanan(tmp_path, 1, isu_uji, jumlah_uji=5, jumlah_ulang=6, sekarang=jam)

    buat.jam = jam
    buat.folder = tmp_path
    return buat


def labeli_semua(p, putaran, isi=PRO):
    for i in p.daftar(putaran):
        p.simpan(putaran, i, isi)


def test_format_k2(alat):
    p = alat()
    a, b = p.daftar("1")[:2]
    p.simpan("1", a, PRO)
    p.simpan("1", b, LEWATI)
    with open(alat.folder / "label.csv", encoding="utf-8", newline="") as f:
        baris = list(csv.reader(f))
    assert baris[0] == KOLOM_LABEL
    assert baris[1][:7] == [a, "1", "pro", "1", "0", "0", "0"]
    assert baris[2][:7] == [b, "1", "", "", "", "", "1"]
    assert datetime.fromisoformat(baris[1][7]) > AWAL


def test_label_bertahan_dan_bisa_diperbaiki(alat):
    p = alat()
    a, b = p.daftar("1")[:2]
    p.simpan("1", a, PRO)
    p.simpan("1", b, PRO)
    p = alat()
    assert p.ringkasan("1")["berikutnya"] == 2
    p.simpan("1", a, {**PRO, "arah": "kontra"})
    assert p.label("1")[a]["arah"] == "kontra"
    assert p.ringkasan("1")["selesai"] == 2


@pytest.mark.parametrize("isi", [{**PRO, "arah": "x"}, {**PRO, "arah": None}, {**PRO, "slogan": "1"}, {}])
def test_isian_tidak_sah_ditolak(alat, isi):
    p = alat()
    with pytest.raises(Ditolak):
        p.simpan("1", "k0", isi)
    assert p.label("1") == {}


def test_uji_coba_tanpa_isu_uji(alat):
    with pytest.raises(Ditolak, match="Isu uji belum"):
        alat(isu_uji=None).daftar("uji")
    p = alat()
    pilihan = p.daftar("uji")
    assert len(pilihan) == 5
    assert all(p.komentar[i]["isu"] == "mbg" for i in pilihan)


def test_isi_uji_coba_tetap_saat_komentar_bertambah(alat):
    pilihan = alat().daftar("uji")
    tulis_komentar(alat.folder, 60)
    assert alat().daftar("uji") == pilihan


def test_label_uji_tidak_terlihat_di_putaran_1(alat):
    p = alat()
    labeli_semua(p, "uji")
    assert p.ringkasan("1")["selesai"] == 0
    assert p.ambil("1", 0)["label"] is None


def test_putaran_2(alat):
    p = alat()
    urutan = p.daftar("1")
    for i in urutan[:-1]:
        p.simpan("1", i, PRO)
    with pytest.raises(Ditolak, match="belum selesai, tersisa 1"):
        p.daftar("2")
    p.simpan("1", urutan[-1], LEWATI)
    selesai = alat.jam.kini

    alat.jam.kini = selesai + timedelta(days=14, seconds=-20)
    with pytest.raises(Ditolak, match="baru bisa dibuka"):
        p.daftar("2")
    alat.jam.kini = selesai + timedelta(days=14)
    ulang = p.daftar("2")
    assert len(ulang) == 6
    assert urutan[-1] not in ulang
    assert all(p.ambil("2", n)["label"] is None for n in range(6))
    assert set(p.ambil("2", 0)) == {"id", "isu", "teks", "label"}

    # Label pertama dari komentar yang sama tidak bisa dilihat lagi.
    assert not set(ulang) & set(p.daftar("1"))
    with pytest.raises(Ditolak):
        p.simpan("1", ulang[0], PRO)
    p.simpan("2", ulang[0], {**PRO, "arah": "netral"})
    assert p.label("1")[ulang[0]]["arah"] == "pro"


def test_rata_detik_mengabaikan_istirahat(alat):
    p = alat()
    urutan = p.daftar("1")
    assert p.ringkasan("1")["rata_detik"] is None
    p.simpan("1", urutan[0], PRO)
    p.simpan("1", urutan[1], PRO)
    alat.jam.kini += timedelta(hours=3)
    p.simpan("1", urutan[2], PRO)
    assert p.ringkasan("1")["rata_detik"] == 10.0


def test_gagal_menulis_tidak_merusak_label_lama(alat, monkeypatch):
    p = alat()
    p.simpan("1", "k0", PRO)
    lama = (alat.folder / "label.csv").read_bytes()

    def gagal(*_):
        raise PermissionError(13, "ditolak")

    monkeypatch.setattr("penyimpanan.os.replace", gagal)
    with pytest.raises(PermissionError):
        p.simpan("1", "k1", PRO)
    assert (alat.folder / "label.csv").read_bytes() == lama
