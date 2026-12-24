"""Teks karangan untuk contoh-uji.json. Tidak ada komentar asli orang di sini."""

KHUSUS = [
    "", " ", "ya", "ok 👍", "👍👍👍", "!!!", "#", "##", "#___", "#a#b", "a#b", "@", "...",
    "Program INI bagus BANGET!!!", "PROGRAM TERBAIK SEPANJANG MASA",
    "bangeeeeet kerennnnn mantaaaap", "Maaf, saya kurang setuju.", "1000 porsi, 15.000 rupiah",
    "aaaa bbbb cccc dddd eeee", "111111 222222", "hebat hebat hebat hebat hebat hebat",
    "lanjutkan lanjutkan lanjutkan lanjutkan!", "baris satu\nbaris dua\nbaris tiga",
    "baris satu\r\nbaris dua\r\n\r\nbaris tiga", "tab\tdi\ttengah\tkalimat ini",
    "spasi\u00a0tak\u00a0putus di antara kata", "nol\u200blebar di\u200dtengah kata",
    "anak-anak senang, guru-guru juga", "jum'at depan katanya dibagikan lagi",
    "snake_case dan #tagar_bawah_ yang panjang", "#LanjutkanTerus #MajuBersama #2024",
    "ayo dukung!#lanjutkan sampai tuntas", "keluarga 👨‍👩‍👧‍👦 kami ikut senang sekali",
    "bendera 🇮🇩🇮🇩 berkibar di sekolah kami", "jempol 👍🏽 untuk semua petugas dapur",
    "❤️❤️❤️ terharu melihat anak-anak makan", "𝗵𝗲𝗯𝗮𝘁 𝘀𝗲𝗸𝗮𝗹𝗶 programnya kawan semua",
    "𝓛𝓪𝓷𝓳𝓾𝓽𝓴𝓪𝓷 terus sampai tuntas ya", "ＭＡＪＵ terus pantang mundur kawan",
    "café dan re\u0301sume\u0301 di kantin sekolah", "ﬁlm dokumenter soal gizi anak",
    "İstanbul ISTANBUL ıstanbul straße STRASSE", "ΣΑΣ σας ς bukan bahasa kita",
    "программа хорошая untuk anak sekolah semua", "هذا البرنامج bagus untuk anak sekolah",
    "这个项目 bagus untuk anak sekolah semua", "ini H₂O dan x² serta ½ porsi saja",
    "Ⅳ kali sudah dibagikan ① ② ③ minggu ini", "K dan Å adalah lambang satuan ukur",
    "this program is absolutely amazing for everyone", "programnya so good, proud banget sumpah",
    "lorem ipsum dolor sit amet consectetur", "qwrt zxcv plkj mnbv ghtr",
    "matur nuwun nggih programipun sae sanget", "\"kutip\" 'tunggal' \\garis\\ /miring/ <b>tebal</b>",
    "koma,tanpa,spasi,di,antara,kata", "titik.dua:koma;semua|bercampur+jadi=satu",
    "Kapan sekolah di desa saya dapat?", "a b c d e", "x" * 1000,
    "program ini bagus sekali " * 40, "🎉" * 300,
]

_PEMBUKA = ["Program ini harus jalan terus", "Saya mendukung kebijakan ini",
            "Hentikan saja program itu", "Anggaran segini mending buat guru",
            "Kapan jadwal pembagian berikutnya", "Menu hari ini apa ya",
            "Menterinya tidak becus mengurus ini", "Pemerintah sudah bekerja keras"]
_CIRI = ["", "yang kritik cuma barisan sakit hati", "ayo kita dukung bersama #LanjutkanTerus",
         "luar biasa, memang hebat sekali!", "Yang PROTES pasti kurang piknik 😂",
         "anak saya jadi mau sarapan"]
_PENUTUP = ["", "👏👏👏", "\nsemoga lancar yaaaa", "#MBG"]


def teks_contoh():
    kombinasi = [", ".join(b for b in (a, c) if b) + (" " + p if p else "")
                 for a in _PEMBUKA for c in _CIRI for p in _PENUTUP]
    return KHUSUS + kombinasi
