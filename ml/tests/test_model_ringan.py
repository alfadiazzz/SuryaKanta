import json
import math

import pytest

import karangan
from suryakanta_ml.data import Baris, baca
from suryakanta_ml.model_ringan import bulatkan, latih, muat, peluang, vektor_istilah


@pytest.fixture(scope="module")
def baris(tmp_path_factory):
    folder = tmp_path_factory.mktemp("data")
    karangan.tulis(folder, *karangan.buat(80))
    return baca(folder).latih("isu_uji")


@pytest.fixture(scope="module")
def model(baris):
    return latih(baris, c=2.0, seed=1)


def test_peluang_arah_berjumlah_satu(model):
    p = peluang(model, "saya dukung program ini, lanjutkan terus")
    assert set(p["arah"]) == {"pro", "kontra", "netral"}
    assert math.isclose(sum(p["arah"].values()), 1)
    assert all(0 <= p[c] <= 1 for c in ("serang", "slogan", "pujian"))


def test_model_mengenali_ciri_pada_data_karangan(model):
    p = peluang(model, "programnya memang benar adanya, yang kritik barisan sakit hati")
    assert max(p["arah"], key=p["arah"].get) == "pro"
    assert p["serang"] > 0.5 > p["slogan"]


def test_teks_tanpa_istilah_dikenal_tetap_bisa_dihitung(model):
    assert math.isclose(sum(peluang(model, "👍")["arah"].values()), 1)


def test_kosakata_minimal_tiga_komentar_dan_kata_dikenal_minimal_dua():
    def b(n, teks, arah, ciri):
        return Baris(str(n), "x", teks, "acak", "1", arah, ciri, ciri, ciri)
    data = [b(1, "satu dua tiga", "pro", 1), b(2, "satu dua empat", "kontra", 0),
            b(3, "satu satu lima", "netral", 1)]
    m = latih(data, c=1.0, seed=1)
    assert m["kata"]["istilah"] == ["satu"]
    assert m["kata_dikenal"] == ["dua", "satu"]


def test_nama_yang_dibuang_tidak_ikut_terbit(baris):
    m = latih(baris, c=1.0, seed=1, buang={"murid"})
    assert "murid" not in m["kata_dikenal"]
    assert not any("murid" in i.split() for i in m["kata"]["istilah"])
    assert " murid " not in m["huruf"]["istilah"]
    assert "murid" not in m["huruf"]["istilah"]


def test_vektor_tfidf_sesuai_hitungan_tangan():
    # a muncul 2 kali dengan idf 1, b muncul 1 kali dengan idf 2: panjang = akar(4+4).
    blok = {"istilah": ["a", "b"], "idf": [1.0, 2.0]}
    v = vektor_istilah(["a", "b", "a", "z"], blok)
    assert v == pytest.approx({0: 2 / math.sqrt(8), 1: 2 / math.sqrt(8)})


def test_hasil_sama_dengan_seed_sama(baris, model):
    assert latih(baris, c=2.0, seed=1) == model


def test_model_bulat_bertahan_lewat_json(model):
    bulat = bulatkan(model)
    kembali = muat(json.loads(json.dumps(bulat)))
    teks = "Hebat! Yang kritik cuma nyinyir #lanjutkan"
    assert peluang(kembali, teks) == peluang(bulat, teks)
