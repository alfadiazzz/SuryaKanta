"""Aturan tingkat dari docs/prd-backend.md bagian 5."""

MINIMAL_KATA = 5
CIRI = ("serang", "slogan", "pujian")


def tingkat_dari_label(arah, serang, slogan, pujian):
    if arah == "kontra":
        return "luar_lingkup"
    if arah == "netral":
        return "tanpa_pola"
    if arah != "pro":
        raise ValueError(f"arah tidak dikenal: {arah!r}")
    if serang and (slogan or pujian):
        return "tinggi"
    if serang or slogan:
        return "sedang"
    return "rendah"


def sebab_teks(kata, kata_dikenal):
    """Aturan 1 dan 2, yang hanya bergantung pada teks. None jika teks bisa dinilai."""
    if len(kata) < MINIMAL_KATA:
        return "terlalu_pendek"
    if 2 * sum(k not in kata_dikenal for k in kata) > len(kata):
        return "kata_asing"
    return None


def tingkat_dari_peluang(peluang, ambang, mode="penuh"):
    """Aturan 3 sampai 8. Kembalikan (tingkat, sebab)."""
    arah = max(peluang["arah"], key=peluang["arah"].get)
    if peluang["arah"][arah] < ambang["arah"]:
        return "tidak_yakin", "arah_ragu"
    hasil = tingkat_dari_label(arah, *(peluang[c] >= ambang[c] for c in CIRI))
    if hasil == "tinggi" and mode == "eksperimen":
        hasil = "sedang"
    return hasil, None


def tingkat(kata, kata_dikenal, peluang, ambang, mode="penuh"):
    """Kembalikan (tingkat, sebab). Sebab hanya terisi untuk tidak_yakin."""
    sebab = sebab_teks(kata, kata_dikenal)
    return ("tidak_yakin", sebab) if sebab else tingkat_dari_peluang(peluang, ambang, mode)
