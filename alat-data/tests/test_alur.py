"""Alur impor, sampel, dan pemeriksaan dengan komentar karangan."""

import csv
import random

import pytest

import berkas
import impor
import periksa
import sampel

KATA = (
    "program sekolah anak makan bagus telat dana menteri dukung kritik menu sayur nasi "
    "guru desa kota pagi siang murid orang tua sehat cepat lambat rapi lauk piring antre "
    "dapur petugas jadwal kantin porsi buah susu telur ikan pasar petani harga"
).split()
PENGATURAN = {"seed": 7, "isu_uji": "b"}


def karang(n, benih):
    acak = random.Random(benih)
    return [" ".join(acak.sample(KATA, 10)) for _ in range(n)]


def buat_mentah(jalur, teks):
    with open(jalur, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["akun", "komentar"])
        w.writerows([f"warga_{i}", t] for i, t in enumerate(teks))


def impor_isu(tmp_path, isu, teks):
    mentah = tmp_path / f"{isu}-mentah.csv"
    buat_mentah(mentah, teks)
    impor.main(
        [str(mentah), "--isu", isu, "--sumber", "karangan", "--kolom-teks", "komentar", "--kolom-akun", "akun"],
        folder_data=tmp_path / "data",
    )


def komentar(tmp_path):
    return berkas.baca_csv(tmp_path / "data" / "komentar.csv")


def ambil(tmp_path, *argumen):
    sampel.main(list(argumen), folder_data=tmp_path / "data", pengaturan=PENGATURAN)


def test_impor_menyaring_dan_tidak_menampilkan_isi(tmp_path, capsys):
    unik = karang(5, 1)
    impor_isu(tmp_path, "a", unik + [unik[0] + "!!", "terlalu pendek", "", "kata " * 300, "@warga_1"])
    keluar = capsys.readouterr().out
    assert "disimpan: 5" in keluar
    assert "kembar: 1" in keluar
    assert "kurang_dari_5_kata: 1" in keluar
    assert "kosong: 2" in keluar
    assert "lebih_dari_1000_karakter: 1" in keluar
    assert not any(t in keluar for t in unik)


def test_kolom_salah_ditolak(tmp_path):
    mentah = tmp_path / "m.csv"
    buat_mentah(mentah, karang(2, 1))
    with pytest.raises(SystemExit):
        impor.main([str(mentah), "--isu", "a", "--sumber", "x", "--kolom-teks", "salah"], folder_data=tmp_path)


def test_sampel_tetap_dan_hanya_bertambah(tmp_path):
    impor_isu(tmp_path, "a", karang(60, 1))
    ambil(tmp_path, "--jumlah", "20")
    pertama = komentar(tmp_path)
    assert list(pertama[0]) == berkas.KOLOM_KOMENTAR
    assert len(pertama) == 20

    ambil(tmp_path, "--jumlah", "20")
    assert komentar(tmp_path) == pertama

    impor_isu(tmp_path, "b", karang(60, 2))
    ambil(tmp_path, "--jumlah", "30")
    kedua = komentar(tmp_path)
    assert kedua[:20] == pertama
    assert sum(b["isu"] == "a" for b in kedua) == 30
    assert sum(b["isu"] == "b" for b in kedua) == 30


def test_kembar_antarisu_dibuang(tmp_path):
    sama = karang(10, 3)
    impor_isu(tmp_path, "a", sama)
    impor_isu(tmp_path, "b", [t.upper() + "!" for t in sama])
    ambil(tmp_path, "--jumlah", "100")
    assert len(komentar(tmp_path)) == 10


def test_kata_kunci(tmp_path):
    impor_isu(tmp_path, "a", karang(80, 1))
    impor_isu(tmp_path, "b", karang(80, 2))
    ambil(tmp_path, "--jumlah", "10")
    ambil(tmp_path, "--isu", "a", "--kata-kunci", "Dukung", "--jumlah", "5")
    tambahan = [b for b in komentar(tmp_path) if b["asal"] == "kata_kunci"]
    assert len(tambahan) == 5
    assert all("dukung" in b["teks"] and b["isu"] == "a" for b in tambahan)
    with pytest.raises(SystemExit, match="Isu uji hanya"):
        ambil(tmp_path, "--isu", "b", "--kata-kunci", "dukung")


def test_kata_kunci_ditolak_sebelum_isu_uji_ditetapkan():
    with pytest.raises(ValueError, match="belum ditetapkan"):
        sampel.sampel_kata_kunci([], [], ["x"], "a", 5, 1, None)


def test_periksa(tmp_path, capsys):
    impor_isu(tmp_path, "a", karang(130, 1))
    ambil(tmp_path)
    periksa.main(tmp_path / "data", seed=1)
    assert "masalah: 0" in capsys.readouterr().out
    assert (tmp_path / "data" / "periksa-100.txt").read_text(encoding="utf-8").count("[") == 100

    baris = komentar(tmp_path)
    baris[0]["teks"] += " @orang"
    berkas.tulis_csv(tmp_path / "data" / "komentar.csv", berkas.KOLOM_KOMENTAR, baris)
    with pytest.raises(SystemExit):
        periksa.main(tmp_path / "data", seed=1)
    keluar = capsys.readouterr().out
    assert f"{baris[0]['id']}: mention" in keluar
    assert "@orang" not in keluar
