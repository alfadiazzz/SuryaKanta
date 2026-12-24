"""Membaca komentar, memilih isi tiap putaran, dan menyimpan label."""

import csv
import hashlib
import json
import os
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

KOLOM_LABEL = ["id", "putaran", "arah", "serang", "slogan", "pujian", "lewati", "waktu"]
ARAH = ("pro", "kontra", "netral")
CIRI = ("serang", "slogan", "pujian")
JEDA = timedelta(days=14)
# Jarak lebih lama dari ini dianggap istirahat, bukan waktu melabeli.
BATAS_ISTIRAHAT = 300


class Ditolak(Exception):
    """Permintaan tidak bisa dipenuhi; pesannya ditampilkan ke pelabel."""


class Penyimpanan:
    def __init__(self, folder, seed, isu_uji, jumlah_uji=100, jumlah_ulang=300, sekarang=None):
        self.folder = Path(folder)
        self.seed = seed
        self.isu_uji = isu_uji
        self.jumlah = {"uji": jumlah_uji, "2": jumlah_ulang}
        self._sekarang = sekarang or (lambda: datetime.now(timezone.utc))
        self._kunci = threading.RLock()
        self.komentar = {b["id"]: b for b in self._baca("komentar.csv")}
        if not self.komentar:
            raise Ditolak("data/komentar.csv belum ada atau kosong.")

    def _baca(self, nama):
        jalur = self.folder / nama
        if not jalur.exists():
            return []
        with open(jalur, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    def _tulis(self, nama, isi):
        """Mengganti berkas sekaligus, supaya label lama aman jika proses terhenti."""
        jalur = self.folder / nama
        sementara = jalur.with_name(jalur.name + ".tmp")
        with open(sementara, "w", encoding="utf-8", newline="") as f:
            isi(f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(sementara, jalur)

    def label(self, putaran):
        return {b["id"]: b for b in self._baca("label.csv") if b["putaran"] == putaran}

    def _urut(self, putaran, daftar_id):
        def acak(id_):
            return hashlib.sha256(f"{self.seed}:{putaran}:{id_}".encode()).digest()

        return sorted(daftar_id, key=acak)

    def _pilihan(self):
        jalur = self.folder / "pilihan-putaran.json"
        return json.loads(jalur.read_text(encoding="utf-8")) if jalur.exists() else {}

    def _pilih_sekali(self, putaran, calon):
        """Memilih komentar satu kali lalu mencatatnya, supaya isinya tidak berubah
        ketika komentar.csv bertambah."""
        n = self.jumlah[putaran]
        if len(calon) < n:
            raise Ditolak(f"Putaran {putaran} butuh {n} komentar, baru tersedia {len(calon)}.")
        pilihan = self._pilihan()
        pilihan[putaran] = self._urut(putaran, calon)[:n]
        self._tulis("pilihan-putaran.json", lambda f: json.dump(pilihan, f, indent=1))
        return pilihan[putaran]

    def daftar(self, putaran):
        """Urutan id komentar pada satu putaran."""
        with self._kunci:
            if putaran not in ("uji", "1", "2"):
                raise Ditolak("Putaran tidak dikenal.")
            pilihan = self._pilihan()
            if putaran == "1":
                # Label pertama tidak boleh terlihat lagi setelah putaran 2 dibuka.
                terkunci = set(pilihan.get("2", []))
                return [i for i in self._urut("1", self.komentar) if i not in terkunci]
            if putaran in pilihan:
                return [i for i in pilihan[putaran] if i in self.komentar]
            if putaran == "uji":
                return self._pilih_sekali("uji", self._calon_uji())
            return self._pilih_sekali("2", self._calon_ulang())

    def _calon_uji(self):
        if not self.isu_uji:
            raise Ditolak(
                "Isu uji belum ditetapkan di alat-data/pengaturan.json. "
                "Uji coba tidak boleh memakai komentar dari isu itu."
            )
        return [
            i for i, b in self.komentar.items() if b["isu"] != self.isu_uji and b["asal"] == "acak"
        ]

    def _calon_ulang(self):
        pertama = self.label("1")
        sisa = len(self.komentar.keys() - pertama.keys())
        if sisa:
            raise Ditolak(f"Putaran 1 belum selesai, tersisa {sisa} komentar.")
        boleh = max(datetime.fromisoformat(b["waktu"]) for b in pertama.values()) + JEDA
        if self._sekarang() < boleh:
            raise Ditolak(f"Putaran 2 baru bisa dibuka pada {boleh.astimezone():%d-%m-%Y %H:%M}.")
        return [i for i, b in pertama.items() if b["lewati"] == "0" and i in self.komentar]

    def ringkasan(self, putaran):
        with self._kunci:
            daftar = self.daftar(putaran)
            label = self.label(putaran)
            belum = [n for n, i in enumerate(daftar) if i not in label]
            return {
                "jumlah": len(daftar),
                "selesai": len(daftar) - len(belum),
                "berikutnya": belum[0] if belum else None,
                "rata_detik": self._rata_detik(label.values()),
            }

    @staticmethod
    def _rata_detik(label):
        waktu = sorted(datetime.fromisoformat(b["waktu"]) for b in label)
        jarak = [(b - a).total_seconds() for a, b in zip(waktu, waktu[1:])]
        jarak = [j for j in jarak if j <= BATAS_ISTIRAHAT]
        return round(sum(jarak) / len(jarak), 1) if jarak else None

    def ambil(self, putaran, posisi):
        with self._kunci:
            daftar = self.daftar(putaran)
            if not 0 <= posisi < len(daftar):
                raise Ditolak("Posisi komentar di luar daftar.")
            b = self.komentar[daftar[posisi]]
            label = self.label(putaran).get(b["id"])
            if label:
                label = {k: label[k] for k in ("arah", *CIRI, "lewati")}
            return {"id": b["id"], "isu": b["isu"], "teks": b["teks"], "label": label}

    def simpan(self, putaran, id_, isi):
        baris = {"id": id_, "putaran": putaran, **self._periksa(isi)}
        with self._kunci:
            if id_ not in self.daftar(putaran):
                raise Ditolak("Komentar ini tidak ada di putaran ini.")
            baris["waktu"] = self._sekarang().isoformat(timespec="milliseconds")
            semua = self._baca("label.csv")
            for n, lama in enumerate(semua):
                if lama["id"] == id_ and lama["putaran"] == putaran:
                    semua[n] = baris
                    break
            else:
                semua.append(baris)

            def isi_csv(f):
                penulis = csv.DictWriter(f, KOLOM_LABEL, lineterminator="\n")
                penulis.writeheader()
                penulis.writerows(semua)

            self._tulis("label.csv", isi_csv)

    @staticmethod
    def _periksa(isi):
        if isi.get("lewati") is True:
            return {"arah": "", "serang": "", "slogan": "", "pujian": "", "lewati": "1"}
        if isi.get("arah") not in ARAH:
            raise Ditolak("Arah belum dipilih.")
        if any(not isinstance(isi.get(c), bool) for c in CIRI):
            raise Ditolak("Ciri harus bernilai ya atau tidak.")
        return {"arah": isi["arah"], **{c: str(int(isi[c])) for c in CIRI}, "lewati": "0"}
