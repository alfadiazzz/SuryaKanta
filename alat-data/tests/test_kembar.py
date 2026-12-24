import random

import kembar


def test_kembar_dan_hampir_kembar_dibuang():
    teks = [
        "Program ini bagus sekali untuk anak sekolah",
        "PROGRAM INI BAGUSSS sekali untuk anak sekolah!!! 👍",
        "Program ini bagus sekali untuk anak sekolahan",
        "Menunya kurang sayur, tolong diperbaiki",
    ]
    assert kembar.buang_kembar(teks) == [0, 3]


def test_angka_berbeda_bukan_huruf_berulang():
    assert kembar.kunci("1000") != kembar.kunci("10")


def test_sama_dengan_perbandingan_semua_pasangan():
    acak = random.Random(1)
    kata = "program makan sekolah anak bagus telat dana menteri dukung kritik".split()
    teks = []
    for _ in range(150):
        isi = acak.choices(kata, k=12)
        teks.append(" ".join(isi))
        isi[acak.randrange(12)] = acak.choice(kata)
        teks.append(" ".join(isi))
    harapan = []
    himpunan = [kembar._potongan(t) for t in teks]
    for i, h in enumerate(himpunan):
        if not any(len(h & himpunan[j]) / len(h | himpunan[j]) >= 0.85 for j in harapan):
            harapan.append(i)
    hasil = kembar.buang_kembar(teks)
    assert hasil == harapan
    assert len(hasil) < len(teks)
