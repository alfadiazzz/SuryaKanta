"""Membuat model kecil dari data karangan untuk menguji mesin. Bukan model sungguhan.

Jalankan dengan lingkungan Python milik ml/: python mesin/tes/contoh/buat.py
"""

import json
import sys
import tempfile
from pathlib import Path

DI_SINI = Path(__file__).resolve().parent
ML = Path(sys.argv[1]) if len(sys.argv) > 1 else DI_SINI.parents[2] / "ml"
sys.path[:0] = [str(ML), str(ML / "tests")]

import karangan  # noqa: E402
from suryakanta_ml import praproses  # noqa: E402
from suryakanta_ml.contoh_uji import teks_contoh  # noqa: E402
from suryakanta_ml.data import baca  # noqa: E402
from suryakanta_ml.model_ringan import bulatkan, latih, muat, peluang  # noqa: E402

with tempfile.TemporaryDirectory() as folder:
    karangan.tulis(Path(folder), *karangan.buat(40))
    baris = baca(Path(folder)).latih("isu_uji")

model = {
    "versi": "karangan",
    "dibuat": "2026-12-25T00:00:00+07:00",
    "mode": "penuh",
    "praproses": praproses.VERSI,
    **bulatkan(latih(baris, c=2.0, seed=1)),
    "ambang": {"arah": 0.5, "serang": 0.5, "slogan": 0.5, "pujian": 0.5},
}
siap = muat(model)
contoh = [
    {"teks": t, "kata": praproses.kata(t), "peluang": peluang(siap, t)}
    for t in teks_contoh() + [b.teks for b in baris[:40]]
]


def tulis(nama, isi):
    teks = json.dumps(isi, ensure_ascii=False, separators=(",", ":"))
    (DI_SINI / nama).write_text(teks + "\n", encoding="utf-8")


tulis("model.json", model)
tulis("contoh-uji.json", contoh)
