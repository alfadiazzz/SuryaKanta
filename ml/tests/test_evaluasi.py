import pytest

from suryakanta_ml.evaluasi import (Prediksi, macro_f1, pilih_ambang, rentang,
                                    ringkas_label, ringkas_tingkat)

AMBANG = {"arah": 0.5, "serang": 0.5, "slogan": 0.5, "pujian": 0.5}


def pred(arah="pro", ciri=(0, 0, 0), p_pro=0.9, p_ciri=(0.1, 0.1, 0.1), sebab=None, n=0):
    return Prediksi(id=str(n), isu="x", sebab=sebab,
                    label=dict(zip(("arah", "serang", "slogan", "pujian"), (arah, *ciri))),
                    peluang={"arah": {"pro": p_pro, "kontra": (1 - p_pro) * 0.6,
                                      "netral": (1 - p_pro) * 0.4},
                             **dict(zip(("serang", "slogan", "pujian"), p_ciri))})


def test_rentang_clopper_pearson():
    assert rentang(2, 50) == pytest.approx((0.005, 0.137), abs=5e-4)
    assert rentang(0, 50)[0] == 0
    assert rentang(0, 0) == (0.0, 1.0)


def test_ringkas_label_menghitung_precision_recall_f1():
    data = [pred(ciri=(1, 0, 0), p_ciri=(0.9, 0, 0)), pred(ciri=(1, 0, 0)),
            pred(p_ciri=(0.9, 0, 0)), pred()]
    ya = ringkas_label(data, AMBANG)["serang"]["kelas"]["1"]
    assert (ya["precision"], ya["recall"], ya["f1"], ya["jumlah"]) == (0.5, 0.5, 0.5, 2)


def test_macro_f1_sempurna():
    data = [pred("pro", (1, 1, 1), 0.9, (0.9, 0.9, 0.9)), pred("kontra", p_pro=0.1),
            pred("netral", p_pro=0.0)]
    data[2].peluang["arah"] = {"pro": 0.1, "kontra": 0.1, "netral": 0.8}
    assert macro_f1(data)["rata"] == 1.0


def test_ringkas_tingkat_menghitung_dua_batas_layak_tayang():
    salah = (0.9, 0.9, 0.1)
    data = ([pred()] * 9 + [pred(p_ciri=salah)]
            + [pred(ciri=(1, 1, 0), p_ciri=salah)] * 4)
    r = ringkas_tingkat(data, AMBANG)
    assert (r["rendah_jadi_tinggi"]["k"], r["rendah_jadi_tinggi"]["n"]) == (1, 10)
    assert (r["presisi_tinggi"]["k"], r["presisi_tinggi"]["n"]) == (4, 5)
    assert not r["memenuhi_batas"]


def test_teks_terlalu_pendek_tidak_yakin_di_kedua_sisi():
    r = ringkas_tingkat([pred(sebab="terlalu_pendek")], AMBANG)
    assert r["tabel"] == {"tidak_yakin": {"tidak_yakin": 1}}
    assert r["rendah_jadi_tinggi"]["n"] == 0


def test_pilih_ambang_menaikkan_serang_untuk_melindungi_pendukung_biasa():
    data = ([pred(ciri=(1, 1, 0), p_ciri=(0.9, 0.9, 0.1))] * 40
            + [pred(p_ciri=(0.62, 0.9, 0.1))] * 10 + [pred()] * 50
            + [pred(ciri=(0, 0, 1), p_ciri=(0.1, 0.1, 0.9))] * 5)
    ambang = pilih_ambang(data)
    assert ambang["serang"] > 0.62
    assert ringkas_tingkat(data, ambang)["memenuhi_batas"]


def test_pilih_ambang_tetap_memberi_nilai_jika_batas_tidak_tercapai():
    data = [pred(p_ciri=(0.99, 0.99, 0.1))] * 20 + [pred(ciri=(1, 1, 1))] * 20
    ambang = pilih_ambang(data)
    assert set(ambang) == {"arah", "serang", "slogan", "pujian"}
    assert not ringkas_tingkat(data, ambang)["memenuhi_batas"]
