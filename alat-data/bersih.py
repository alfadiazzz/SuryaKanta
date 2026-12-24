"""Pembersihan teks komentar dan pemeriksaan data pribadi."""

import html
import re

MIN_KATA = 5
MAKS_KARAKTER = 1000

_TAK_TERLIHAT = re.compile("[\u200b\u2060\ufeff\u00ad\x00]")
_EMAIL = re.compile(r"[\w.+-]+\s?[@＠]\s?[\w-]+(?:\.[\w-]+)+")
_TAUTAN = re.compile(
    r"(?:https?://|www\.)\S+"
    r"|(?<![\w@])(?:[\w-]+\.)+(?:com|net|org|id|io|xyz)(?![\w-])(?:[/?:]\S*)?"
    # Akhiran ini juga kata biasa, jadi hanya dianggap tautan jika diikuti garis miring.
    r"|(?<![\w@])(?:[\w-]+\.)+[a-z]{2,8}/\S+",
    re.IGNORECASE,
)
_MENTION = re.compile(r"[@＠]\s?[\w.\-]+")
_DERET_ANGKA = re.compile(r"(?<!\w)\(?\+?\d(?:[ \t().\-]*\d){7,}(?!\w)")
_UANG = re.compile(r"\d{1,3}(?:[.,]\d{3})+")
_KATA = re.compile(r"#?\w+")


def _nomor_pribadi(potongan):
    """Nomor telepon Indonesia, nomor internasional dengan +, atau NIK."""
    isi = potongan.strip()
    if _UANG.fullmatch(isi):
        return False
    angka = re.sub(r"\D", "", isi)
    if len(angka) == 16:
        return True
    if not 9 <= len(angka) <= 15:
        return False
    if isi.lstrip("(").startswith("+"):
        return True
    if re.match(r"(?:0|62)8[1-9]", angka) or re.match(r"(?:0|62)[2-79][1-9]", angka):
        return True
    return isi.isdigit() and re.match(r"8[1-9]", angka) is not None and len(angka) >= 10


def cari_data_pribadi(teks):
    """Mengembalikan jenis data pribadi yang masih ada di dalam teks."""
    jenis = []
    if _EMAIL.search(teks):
        jenis.append("email")
    if _TAUTAN.search(teks):
        jenis.append("tautan")
    if _MENTION.search(teks):
        jenis.append("mention")
    if any(_nomor_pribadi(m.group()) for m in _DERET_ANGKA.finditer(teks)):
        jenis.append("telepon")
    return jenis


def pola_akun(nama_akun):
    """Pola untuk nama akun yang bentuknya khas (berisi angka, titik, atau garis bawah).

    Nama yang bentuknya seperti kata biasa dilewati, supaya kata umum tidak ikut terhapus.
    """
    khas = {
        n.strip().lstrip("@")
        for n in nama_akun
        if len(n.strip().lstrip("@")) >= 4 and re.search(r"[^\W\d]", n) and re.search(r"[\d_.]", n)
    }
    if not khas:
        return None
    urut = sorted(khas, key=len, reverse=True)
    return re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, urut)) + r")(?!\w)", re.IGNORECASE)


def bersihkan(teks, akun=None):
    """Menghapus data pribadi. Tagar, emoji, huruf besar, dan tanda baca dipertahankan."""
    teks = html.unescape(teks).replace("\r\n", "\n").replace("\r", "\n")
    teks = _TAK_TERLIHAT.sub("", teks)
    while True:
        lama = teks
        teks = _EMAIL.sub(" ", teks)
        teks = _TAUTAN.sub(" ", teks)
        teks = _MENTION.sub(" ", teks)
        if akun is not None:
            teks = akun.sub(" ", teks)
        teks = _DERET_ANGKA.sub(lambda m: " " if _nomor_pribadi(m.group()) else m.group(), teks)
        if teks == lama:
            break
    teks = re.sub(r"[ \t\u00a0]+", " ", teks)
    return re.sub(r" ?\n\s*", "\n", teks).strip()


def jumlah_kata(teks):
    """Satu tagar dihitung satu kata; emoji dan tanda baca tidak dihitung.

    Aturan sementara. Samakan dengan ml/PRAPROSES.md setelah berkas itu ada.
    """
    return len(_KATA.findall(teks))
