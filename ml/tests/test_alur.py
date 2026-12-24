"""Alur utuh pada data karangan: periksa, validasi, ekspor, uji akhir."""

import json

import pytest

import karangan
from suryakanta_ml import alur
from suryakanta_ml.alur import Berhenti
from suryakanta_ml.data import baca
from suryakanta_ml.model_ringan import muat, peluang


@pytest.fixture(scope="module")
def folder(tmp_path_factory):
    f = tmp_path_factory.mktemp("data")
    karangan.tulis(f, *karangan.buat(130, jumlah_uji=500))
    return f


@pytest.fixture(scope="module")
def siap(folder, tmp_path_factory):
    """Hasil validasi dan ekspor; tes yang mengubahnya harus menyalin dulu."""
    ekspor = tmp_path_factory.mktemp("ekspor")
    data = baca(folder)
    validasi = alur.validasi(data, "isu_uji", seed=1, pilihan_c=(1.0, 4.0))
    alur.ekspor(data, "isu_uji", validasi, "karangan-1", ekspor)
    return data, validasi, ekspor


@pytest.fixture
def salinan(siap, tmp_path):
    data, validasi, ekspor = siap
    for f in ekspor.iterdir():
        (tmp_path / f.name).write_bytes(f.read_bytes())
    return data, validasi, tmp_path


def isi(jalur):
    return json.loads(jalur.read_text(encoding="utf-8"))


def test_validasi_hanya_memakai_isu_latih(siap):
    _, validasi, _ = siap
    assert set(validasi["per_isu"]) == {"isu_a", "isu_b", "isu_c"}
    assert "isu_uji" not in json.dumps({k: v for k, v in validasi.items() if k != "isu_uji"})
    assert validasi["c"] in (1.0, 4.0)


def test_label_isu_uji_tidak_memengaruhi_model(siap, tmp_path):
    _, _, ekspor = siap
    komentar, label = karangan.buat(130, jumlah_uji=500)
    for b in label:
        if b["id"].startswith("isu_uji"):
            b["arah"], b["serang"] = ("kontra", "pro")[b["arah"] == "kontra"], "1"
    karangan.tulis(tmp_path, komentar, label)
    data = baca(tmp_path)
    ulang = alur.validasi(data, "isu_uji", seed=1, pilihan_c=(1.0, 4.0))
    alur.ekspor(data, "isu_uji", ulang, "karangan-1", tmp_path)
    a, b = isi(ekspor / "model.json"), isi(tmp_path / "model.json")
    a.pop("dibuat"), b.pop("dibuat")
    assert a == b


def test_kata_yang_hanya_ada_di_isu_uji_tidak_masuk_model(siap):
    _, _, ekspor = siap
    m = isi(ekspor / "model.json")
    assert "isuuji" not in m["kata_dikenal"]
    assert "isuuji" not in m["kata"]["istilah"]
    assert "isua" in m["kata_dikenal"]


def test_kappa_rendah_menghentikan_pelatihan(tmp_path):
    karangan.tulis(tmp_path, *karangan.buat(130, salah=0.4))
    with pytest.raises(Berhenti, match="kappa serang"):
        alur.validasi(baca(tmp_path), "isu_uji", seed=1)


def test_contoh_kurang_perlu_persetujuan(tmp_path):
    karangan.tulis(tmp_path, *karangan.buat(30))
    data = baca(tmp_path)
    with pytest.raises(Berhenti, match="contoh"):
        alur.validasi(data, "isu_uji", seed=1, pilihan_c=(1.0,))
    alur.validasi(data, "isu_uji", seed=1, pilihan_c=(1.0,), setuju_contoh_kurang=True)


def test_ekspor_memenuhi_kontrak_k4(siap):
    _, _, ekspor = siap
    m = isi(ekspor / "model.json")
    assert {"versi", "dibuat", "mode", "praproses", "kata", "huruf", "kata_dikenal",
            "arah", "serang", "slogan", "pujian", "ambang"} == set(m)
    assert m["mode"] == "eksperimen"
    ukuran = len(m["kata"]["istilah"]) + len(m["huruf"]["istilah"])
    assert all(len(b) == ukuran for b in m["arah"]["bobot"])
    assert len(m["serang"]["bobot"]) == ukuran


def test_contoh_uji_cocok_dengan_model_yang_diekspor(siap):
    _, _, ekspor = siap
    m, contoh = muat(isi(ekspor / "model.json")), isi(ekspor / "contoh-uji.json")
    assert len({c["teks"] for c in contoh}) >= 200
    for c in contoh:
        assert peluang(m, c["teks"]) == c["peluang"]


def test_ekspor_tidak_memuat_teks_komentar(siap):
    data, _, ekspor = siap
    isi_semua = "".join(f.read_text(encoding="utf-8") for f in ekspor.iterdir())
    assert not any(b.teks in isi_semua for b in data.baris)


def test_uji_akhir_menulis_ringkasan_lalu_menolak_diulang(salinan):
    data, _, ekspor = salinan
    hasil = alur.uji_akhir(data, "isu_uji", "karangan-1", ekspor)
    assert hasil["sah"]
    r = isi(ekspor / "ringkasan-hasil.json")
    assert r["jumlah"]["isu_uji"]["total"] == 500
    assert set(r["label"]) == {"arah", "serang", "slogan", "pujian"}
    assert len(r["rendah_jadi_tinggi"]["rentang"]) == 2
    assert r["mode"] == isi(ekspor / "model.json")["mode"] == (
        "penuh" if r["memenuhi_batas"] else "eksperimen")
    with pytest.raises(Berhenti, match="sudah"):
        alur.uji_akhir(data, "isu_uji", "karangan-1", ekspor)


def test_uji_akhir_belum_sah_tidak_membuka_skor(salinan, tmp_path_factory):
    _, _, ekspor = salinan
    kecil = tmp_path_factory.mktemp("kecil")
    karangan.tulis(kecil, *karangan.buat(12))
    hasil = alur.uji_akhir(baca(kecil), "isu_uji", "karangan-1", ekspor)
    assert set(hasil) == {"sah", "kurang"}
    assert not hasil["sah"]
    assert not any(c.isdigit() for c in " ".join(hasil["kurang"]))
    assert not (ekspor / "ringkasan-hasil.json").exists()


def test_model_tidak_boleh_berubah_setelah_percobaan_uji(salinan, tmp_path_factory):
    data, _, ekspor = salinan
    kecil = tmp_path_factory.mktemp("kecil")
    karangan.tulis(kecil, *karangan.buat(12))
    alur.uji_akhir(baca(kecil), "isu_uji", "karangan-1", ekspor)
    m = isi(ekspor / "model.json")
    m["ambang"]["serang"] = 0.99
    (ekspor / "model.json").write_text(json.dumps(m), encoding="utf-8")
    with pytest.raises(Berhenti, match="berubah"):
        alur.uji_akhir(data, "isu_uji", "karangan-1", ekspor)


def test_ekspor_ulang_ditolak_setelah_uji_akhir_dimulai(salinan):
    data, validasi, ekspor = salinan
    alur.uji_akhir(data, "isu_uji", "karangan-1", ekspor)
    with pytest.raises(Berhenti, match="isu uji"):
        alur.ekspor(data, "isu_uji", validasi, "karangan-2", ekspor)


def test_uji_akhir_menolak_versi_atau_isu_yang_salah(salinan):
    data, _, ekspor = salinan
    with pytest.raises(Berhenti, match="versi"):
        alur.uji_akhir(data, "isu_uji", "lain", ekspor)
    with pytest.raises(Berhenti, match="isu uji"):
        alur.uji_akhir(data, "isu_a", "karangan-1", ekspor)


def test_indobert_menang_hanya_jika_unggul_lima_poin(siap):
    data, validasi, _ = siap
    bagi = alur.pembagian(data, "isu_uji")
    label = {b.id: b for b in data.latih("isu_uji")}

    def tebakan(benar):
        return {i: {"arah": {a: 1.0 if (a == label[i].arah) == benar else 0.0
                             for a in ("pro", "kontra", "netral")},
                    **{c: float(getattr(label[i], c) == benar)
                       for c in ("serang", "slogan", "pujian")}}
                for l in bagi["lipatan"] for i in l["validasi"]}

    rendah = validasi | {"macro_f1": validasi["macro_f1"] | {"rata": 0.94}}
    hasil = alur.bandingkan(data, "isu_uji", rendah,
                            {"sidik": bagi["sidik"], "peluang": tebakan(True)})
    assert hasil["indobert_menang"] and hasil["indobert"]["rata"] == 1.0
    hasil = alur.bandingkan(data, "isu_uji", rendah,
                            {"sidik": bagi["sidik"], "peluang": tebakan(False)})
    assert not hasil["indobert_menang"]


def test_perbandingan_menolak_pembagian_yang_berbeda(siap):
    data, validasi, _ = siap
    with pytest.raises(Berhenti, match="pembagian"):
        alur.bandingkan(data, "isu_uji", validasi, {"sidik": "lain", "peluang": {}})
