"""IndoBERT sebagai pembanding, memakai pembagian data yang sama dengan model ringan.

Dijalankan lewat ml/indobert.ipynb di layanan ber-GPU. Pengaturan pelatihannya
ditetapkan di awal dan tidak dicari-cari lagi pada data validasi.
"""

import torch
from torch import nn
from transformers import AutoModel, AutoTokenizer, set_seed

from .alur import pembagian
from .data import ARAH, CIRI

NAMA_MODEL = "indobenchmark/indobert-base-p1"
EPOCH = 4
BATCH = 16
LAJU = 2e-5
PANJANG = 192


class EmpatLabel(nn.Module):
    """Satu IndoBERT dengan 3 keluaran untuk arah dan 1 untuk tiap ciri."""

    def __init__(self, nama_model):
        super().__init__()
        self.bert = AutoModel.from_pretrained(nama_model)
        self.buang_acak = nn.Dropout(0.1)
        self.keluaran = nn.Linear(self.bert.config.hidden_size, len(ARAH) + len(CIRI))

    def forward(self, **masukan):
        cls = self.bert(**masukan).last_hidden_state[:, 0]
        skor = self.keluaran(self.buang_acak(cls))
        return skor[:, :len(ARAH)], skor[:, len(ARAH):]


def _sandi(tokenizer, baris, alat):
    return tokenizer([b.teks for b in baris], padding=True, truncation=True,
                     max_length=PANJANG, return_tensors="pt").to(alat)


def latih_dan_tebak(latih, validasi, seed, nama_model=NAMA_MODEL, epoch=EPOCH):
    """Latih dari awal pada `latih`, lalu kembalikan peluang untuk `validasi`."""
    set_seed(seed)
    alat = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(nama_model)
    model = EmpatLabel(nama_model).to(alat)

    arah = torch.tensor([ARAH.index(b.arah) for b in latih])
    ciri = torch.tensor([[getattr(b, c) for c in CIRI] for b in latih], dtype=torch.float)
    # Bobot seimbang, sama seperti class_weight="balanced" pada model ringan.
    jumlah = torch.bincount(arah, minlength=len(ARAH)).clamp(min=1)
    rugi_arah = nn.CrossEntropyLoss(weight=(len(latih) / (len(ARAH) * jumlah)).to(alat))
    ya = ciri.sum(0).clamp(min=1)
    rugi_ciri = nn.BCEWithLogitsLoss(pos_weight=((len(latih) - ya) / ya).to(alat))

    langkah = epoch * -(-len(latih) // BATCH)
    pengoptimal = torch.optim.AdamW(model.parameters(), lr=LAJU, weight_decay=0.01)
    jadwal = torch.optim.lr_scheduler.LambdaLR(
        pengoptimal, lambda n: min((n + 1) / max(1, langkah // 10), (langkah - n) / langkah))
    model.train()
    for _ in range(epoch):
        for i in torch.randperm(len(latih)).split(BATCH):
            skor_arah, skor_ciri = model(**_sandi(tokenizer, [latih[n] for n in i], alat))
            rugi = (rugi_arah(skor_arah, arah[i].to(alat))
                    + rugi_ciri(skor_ciri, ciri[i].to(alat)))
            rugi.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            pengoptimal.step()
            jadwal.step()
            pengoptimal.zero_grad()

    model.eval()
    hasil = {}
    with torch.no_grad():
        for awal in range(0, len(validasi), BATCH):
            isi = validasi[awal:awal + BATCH]
            skor_arah, skor_ciri = model(**_sandi(tokenizer, isi, alat))
            for b, pa, pc in zip(isi, skor_arah.double().softmax(1).tolist(),
                                 skor_ciri.double().sigmoid().tolist(), strict=True):
                hasil[b.id] = {"arah": dict(zip(ARAH, pa)), **dict(zip(CIRI, pc))}
    return hasil


def prediksi_antarisu(data, isu_uji, seed, nama_model=NAMA_MODEL, epoch=EPOCH):
    """Prediksi untuk tiap isu latih yang disisihkan bergantian.

    Teks isu uji hanya dipakai untuk membuang komentar latih yang hampir kembar.
    """
    bagi = pembagian(data, isu_uji)
    baris = {b.id: b for b in data.latih(isu_uji)}
    peluang = {}
    for l in bagi["lipatan"]:
        print(f"isu {l['isu']}: latih {len(l['latih'])}, validasi {len(l['validasi'])}")
        peluang |= latih_dan_tebak([baris[i] for i in l["latih"]],
                                   [baris[i] for i in l["validasi"]], seed, nama_model, epoch)
    return {"sidik": bagi["sidik"], "model": nama_model, "seed": seed, "epoch": epoch,
            "pustaka": {"torch": torch.__version__,
                        "transformers": __import__("transformers").__version__},
            "peluang": peluang}
