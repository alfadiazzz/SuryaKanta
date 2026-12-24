"""Uji alat label sebagai program yang berjalan sungguhan."""

import csv
import http.client
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

PROGRAM = Path(__file__).resolve().parent.parent / "label.py"
PRO = {"arah": "pro", "serang": True, "slogan": False, "pujian": False, "lewati": False}


@pytest.fixture
def folder(tmp_path):
    with open(tmp_path / "komentar.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "isu", "sumber", "teks", "asal"])
        w.writerows([f"k{i}", "mbg", "karangan", f"Komentar karangan nomor {i}", "acak"] for i in range(10))
    (tmp_path / "pengaturan.json").write_text('{"seed": 1, "isu_uji": "lain"}')
    return tmp_path


@pytest.fixture
def jalankan(folder):
    proses = []

    def mulai():
        p = subprocess.Popen(
            [sys.executable, str(PROGRAM), "--data", str(folder), "--port", "0", "--jangan-buka",
             "--pengaturan", str(folder / "pengaturan.json"), "--panduan", str(folder / "panduan.md")],
            stdout=subprocess.PIPE, text=True,
        )
        proses.append(p)
        return p, int(re.search(r":(\d+)/", p.stdout.readline()).group(1))

    yield mulai
    for p in proses:
        p.kill()
        p.wait()


def minta(port, metode, alamat, isi=None, **kepala):
    s = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    if isi is not None:
        kepala = {"Content-Type": "application/json", **kepala}
        isi = json.dumps(isi)
    s.request(metode, alamat, isi, kepala)
    j = s.getresponse()
    return j.status, j.read()


def test_label_tidak_hilang_saat_program_dimatikan_paksa(jalankan):
    proses, port = jalankan()
    for n in range(4):
        _, isi = minta(port, "GET", f"/api/komentar?putaran=1&posisi={n}")
        status, _ = minta(port, "POST", "/api/label", {"putaran": "1", "id": json.loads(isi)["id"], **PRO})
        assert status == 200
    proses.kill()
    proses.wait()
    _, port = jalankan()
    _, isi = minta(port, "GET", "/api/putaran?putaran=1")
    assert json.loads(isi)["selesai"] == 4
    assert json.loads(isi)["berikutnya"] == 4


def test_permintaan_dari_situs_lain_ditolak(jalankan):
    _, port = jalankan()
    label = {"putaran": "1", "id": "k0", **PRO}
    assert minta(port, "GET", "/api/putaran?putaran=1", Host="jahat.example")[0] == 403
    assert minta(port, "POST", "/api/label", label, Host="jahat.example")[0] == 403
    assert minta(port, "POST", "/api/label", label, **{"Content-Type": "text/plain"})[0] == 400


def test_galat_memberi_pesan(jalankan):
    _, port = jalankan()
    status, isi = minta(port, "GET", "/api/putaran?putaran=uji")
    assert status == 409 and "butuh 100" in json.loads(isi)["pesan"]
    status, isi = minta(port, "GET", "/api/panduan")
    assert status == 409 and "belum ada" in json.loads(isi)["pesan"]
    assert minta(port, "POST", "/api/label", {"x": 1})[0] == 400
    assert minta(port, "GET", "/api/komentar?putaran=1&posisi=99")[0] == 409


def test_halaman_tidak_memuat_apa_pun_dari_internet(jalankan):
    _, port = jalankan()
    for alamat in ("/", "/panduan", "/gaya.css", "/label.js", "/panduan.js"):
        status, isi = minta(port, "GET", alamat)
        assert status == 200
        assert b"http://" not in isi and b"https://" not in isi
