import json

import pytest

import karangan
from suryakanta_ml.__main__ import main


@pytest.fixture
def akar(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "alat-data").mkdir()
    karangan.tulis(tmp_path / "data", *karangan.buat(130, jumlah_uji=500))
    (tmp_path / "alat-data" / "pengaturan.json").write_text('{"isu_uji": "isu_uji", "seed": 3}')
    return tmp_path


def test_semua_perintah_berurutan(akar, capsys):
    (akar / "data" / "nama-dibuang.txt").write_text("Murid\n", encoding="utf-8")
    for perintah in (["periksa-label"], ["bagi"], ["validasi"],
                     ["ekspor", "--versi", "k-1"], ["istilah"]):
        assert main(["--akar", str(akar), *perintah]) == 0, perintah
    keluaran = capsys.readouterr().out
    assert "murid" not in keluaran.split("\n")
    assert main(["--akar", str(akar), "uji-akhir", "--versi-disetujui", "k-1"]) == 0
    assert (akar / "ml" / "ekspor" / "ringkasan-hasil.json").exists()


def test_berhenti_jika_isu_uji_belum_ditetapkan(akar, capsys):
    (akar / "alat-data" / "pengaturan.json").write_text('{"isu_uji": null, "seed": 3}')
    assert main(["--akar", str(akar), "validasi"]) == 1
    assert "isu uji" in capsys.readouterr().err


def test_pembagian_hanya_memuat_id(akar):
    main(["--akar", str(akar), "bagi"])
    isi = json.loads((akar / "ml" / "keluaran" / "pembagian.json").read_text())
    assert set(isi) == {"isu_uji", "lipatan", "sidik"}
    assert all(" " not in i for l in isi["lipatan"] for i in l["latih"])
