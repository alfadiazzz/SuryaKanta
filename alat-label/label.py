"""Alat label lokal. Jalankan: python alat-label/label.py

Hanya bisa dibuka dari komputer ini dan tidak membutuhkan internet.
"""

import argparse
import json
import os
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from penyimpanan import Ditolak, Penyimpanan

DI_SINI = Path(__file__).resolve().parent
AKAR = DI_SINI.parent
HALAMAN = {
    "/": ("halaman.html", "text/html; charset=utf-8"),
    "/panduan": ("panduan.html", "text/html; charset=utf-8"),
    "/gaya.css": ("gaya.css", "text/css; charset=utf-8"),
    "/label.js": ("label.js", "text/javascript; charset=utf-8"),
    "/panduan.js": ("panduan.js", "text/javascript; charset=utf-8"),
}


class Peladen(ThreadingHTTPServer):
    # Di Windows, opsi ini membuat dua alat label bisa memakai port yang sama.
    allow_reuse_address = os.name != "nt"
    daemon_threads = True

    def __init__(self, port, penyimpanan, panduan):
        super().__init__(("127.0.0.1", port), Penangan)
        self.penyimpanan = penyimpanan
        self.panduan = Path(panduan)
        nomor = self.server_address[1]
        self.host_sah = {f"127.0.0.1:{nomor}", f"localhost:{nomor}"}


class Penangan(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def _kirim(self, status, isi, jenis="application/json; charset=utf-8"):
        if not isinstance(isi, bytes):
            isi = json.dumps(isi, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", jenis)
        self.send_header("Content-Length", str(len(isi)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
            "base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(isi)

    def _jalankan(self, kerja):
        """Menolak permintaan dari situs lain, lalu mengubah galat menjadi pesan."""
        if self.headers.get("Host") not in self.server.host_sah:
            return self._kirim(403, {"pesan": "Alamat tidak dikenal."})
        try:
            kerja()
        except Ditolak as e:
            self._kirim(409, {"pesan": str(e)})
        except (ValueError, KeyError, TypeError, AttributeError):
            self._kirim(400, {"pesan": "Permintaan tidak sah."})
        except OSError as e:
            self._kirim(
                500,
                {"pesan": f"Berkas gagal dibaca atau ditulis ({e.strerror}). Tutup label.csv jika sedang dibuka di Excel."},
            )

    def do_GET(self):
        self._jalankan(self._get)

    def do_POST(self):
        self._jalankan(self._post)

    def _get(self):
        url = urlsplit(self.path)
        simpanan = self.server.penyimpanan
        tanya = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path in HALAMAN:
            nama, jenis = HALAMAN[url.path]
            self._kirim(200, (DI_SINI / nama).read_bytes(), jenis)
        elif url.path == "/api/panduan":
            if not self.server.panduan.exists():
                raise Ditolak("docs/panduan-label.md belum ada.")
            self._kirim(200, {"isi": self.server.panduan.read_text(encoding="utf-8")})
        elif url.path == "/api/putaran":
            self._kirim(200, simpanan.ringkasan(tanya["putaran"]))
        elif url.path == "/api/komentar":
            self._kirim(200, simpanan.ambil(tanya["putaran"], int(tanya["posisi"])))
        else:
            self._kirim(404, {"pesan": "Tidak ditemukan."})

    def _post(self):
        jenis = self.headers.get("Content-Type", "").split(";")[0]
        if self.path != "/api/label" or jenis != "application/json":
            return self._kirim(400, {"pesan": "Permintaan tidak sah."})
        panjang = int(self.headers.get("Content-Length", 0))
        if not 0 < panjang <= 10_000:
            return self._kirim(400, {"pesan": "Permintaan tidak sah."})
        isi = json.loads(self.rfile.read(panjang))
        self.server.penyimpanan.simpan(isi["putaran"], isi["id"], isi)
        self._kirim(200, self.server.penyimpanan.ringkasan(isi["putaran"]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=AKAR / "data")
    p.add_argument("--pengaturan", type=Path, default=AKAR / "alat-data" / "pengaturan.json")
    p.add_argument("--panduan", type=Path, default=AKAR / "docs" / "panduan-label.md")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--jangan-buka", action="store_true", help="jangan buka browser otomatis")
    a = p.parse_args()
    atur = json.loads(a.pengaturan.read_text(encoding="utf-8"))
    try:
        peladen = Peladen(a.port, Penyimpanan(a.data, atur["seed"], atur["isu_uji"]), a.panduan)
    except Ditolak as e:
        sys.exit(str(e))
    except OSError:
        sys.exit(f"Port {a.port} sedang dipakai. Mungkin alat label sudah terbuka.")
    alamat = f"http://127.0.0.1:{peladen.server_address[1]}/"
    print(f"Alat label: {alamat} (tekan Ctrl+C untuk berhenti)", flush=True)
    if not a.jangan_buka:
        webbrowser.open(alamat)
    try:
        peladen.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
