import json
from pathlib import Path

import pytest

from suryakanta_ml.tingkat import tingkat, tingkat_dari_label

LIMA = ["a", "b", "c", "d", "e"]
AMBANG = {"arah": 0.5, "serang": 0.5, "slogan": 0.5, "pujian": 0.5}


def peluang(pro=0.0, kontra=0.0, netral=0.0, serang=0.0, slogan=0.0, pujian=0.0):
    return {"arah": {"pro": pro, "kontra": kontra, "netral": netral},
            "serang": serang, "slogan": slogan, "pujian": pujian}


KASUS = json.loads((Path(__file__).parents[2] / "kontrak" / "kasus-tingkat.json")
                   .read_text(encoding="utf-8"))


def test_kontrak_memuat_24_kombinasi_berbeda():
    assert len({(k["arah"], k["serang"], k["slogan"], k["pujian"]) for k in KASUS}) == 24


@pytest.mark.parametrize("kasus", KASUS)
def test_kasus_kontrak_k5(kasus):
    hasil = tingkat_dari_label(kasus["arah"], kasus["serang"], kasus["slogan"], kasus["pujian"])
    assert hasil == kasus["tingkat"]


def test_kurang_dari_lima_kata_tidak_yakin():
    assert tingkat(LIMA[:4], set(LIMA), peluang(pro=1), AMBANG) == (
        "tidak_yakin", "terlalu_pendek")


def test_tepat_separuh_kata_asing_masih_dinilai():
    kata = LIMA + ["f"]
    assert tingkat(kata, {"a", "b", "c"}, peluang(pro=1), AMBANG) == ("rendah", None)


def test_lebih_dari_separuh_kata_asing_tidak_yakin():
    assert tingkat(LIMA, {"a", "b"}, peluang(pro=1), AMBANG) == (
        "tidak_yakin", "kata_asing")


def test_peluang_arah_di_bawah_ambang_tidak_yakin():
    p = peluang(pro=0.49, kontra=0.3, netral=0.21)
    assert tingkat(LIMA, set(LIMA), p, AMBANG) == ("tidak_yakin", "arah_ragu")


def test_peluang_tepat_di_ambang_dihitung_ya():
    p = peluang(pro=0.5, kontra=0.3, netral=0.2, serang=0.5, slogan=0.5)
    assert tingkat(LIMA, set(LIMA), p, AMBANG) == ("tinggi", None)


def test_mode_eksperimen_menurunkan_tinggi():
    p = peluang(pro=1, serang=1, slogan=1)
    assert tingkat(LIMA, set(LIMA), p, AMBANG, mode="eksperimen") == ("sedang", None)
