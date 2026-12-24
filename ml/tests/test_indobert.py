"""Uji asap dengan model BERT mungil berbobot acak, tanpa mengunduh apa pun."""

import pytest

import karangan
from suryakanta_ml.alur import pembagian
from suryakanta_ml.data import baca

pytest.importorskip("torch")
transformers = pytest.importorskip("transformers")


@pytest.fixture
def model_mungil(tmp_path):
    folder = tmp_path / "mungil"
    folder.mkdir()
    huruf = "abcdefghijklmnopqrstuvwxyz0123456789#,"
    (folder / "vocab.txt").write_text("\n".join(
        ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]", *huruf, *("##" + h for h in huruf)]))
    transformers.BertTokenizer(str(folder / "vocab.txt")).save_pretrained(folder)
    transformers.BertModel(transformers.BertConfig(
        vocab_size=81, hidden_size=16, num_hidden_layers=1, num_attention_heads=2,
        intermediate_size=16)).save_pretrained(folder)
    return str(folder)


def test_prediksi_lengkap_untuk_semua_validasi_dan_bisa_diulang(tmp_path, model_mungil):
    from suryakanta_ml.indobert import prediksi_antarisu
    karangan.tulis(tmp_path, *karangan.buat(12))
    data = baca(tmp_path)
    a = prediksi_antarisu(data, "isu_uji", seed=1, nama_model=model_mungil, epoch=1)
    bagi = pembagian(data, "isu_uji")
    assert a["sidik"] == bagi["sidik"]
    assert set(a["peluang"]) == {i for l in bagi["lipatan"] for i in l["validasi"]}
    for p in a["peluang"].values():
        assert sum(p["arah"].values()) == pytest.approx(1, abs=1e-5)
        assert all(0 <= p[c] <= 1 for c in ("serang", "slogan", "pujian"))
    b = prediksi_antarisu(data, "isu_uji", seed=1, nama_model=model_mungil, epoch=1)
    assert a["peluang"] == b["peluang"]
