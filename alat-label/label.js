"use strict";

const el = (id) => document.getElementById(id);
const tombolArah = [...document.querySelectorAll("[data-arah]")];
const tombolCiri = [...document.querySelectorAll("[data-ciri]")];

let putaran = "uji";
let ringkasan = null;
let posisi = 0;
let komentar = null;
let isian = null;
let berubah = false;
let sibuk = false;

async function minta(alamat, pilihan) {
  let jawaban;
  try {
    jawaban = await fetch(alamat, pilihan);
  } catch {
    throw new Error("Alat label tidak berjalan. Label ini BELUM tersimpan. Jalankan lagi programnya.");
  }
  const isi = await jawaban.json();
  if (!jawaban.ok) throw new Error(isi.pesan);
  return isi;
}

// Satu pekerjaan pada satu waktu, supaya tombol yang ditekan cepat tidak salah komentar.
async function kerjakan(tugas) {
  if (sibuk) return;
  sibuk = true;
  try {
    el("pesan").textContent = "";
    await tugas();
  } catch (galat) {
    el("pesan").textContent = galat.message;
  } finally {
    sibuk = false;
    gambar();
  }
}

async function bukaPutaran() {
  putaran = el("putaran").value;
  komentar = null;
  ringkasan = await minta(`/api/putaran?putaran=${putaran}`);
  if (ringkasan.jumlah === 0) throw new Error("Tidak ada komentar di putaran ini.");
  await bukaKomentar(ringkasan.berikutnya ?? ringkasan.jumlah - 1);
}

async function bukaKomentar(tujuan) {
  komentar = await minta(`/api/komentar?putaran=${putaran}&posisi=${tujuan}`);
  posisi = tujuan;
  muatIsian();
}

function muatIsian() {
  const l = komentar.label;
  isian = {
    arah: l?.arah || null,
    serang: l?.serang === "1",
    slogan: l?.slogan === "1",
    pujian: l?.pujian === "1",
    lewati: l?.lewati === "1",
  };
  berubah = false;
}

async function simpan() {
  if (!isian.lewati && !isian.arah) throw new Error("Pilih arah dulu (1, 2, atau 3), atau tekan L untuk lewati.");
  ringkasan = await minta("/api/label", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ putaran, id: komentar.id, ...isian }),
  });
  const memperbaiki = komentar.label !== null;
  komentar.label = {};
  berubah = false;
  if (memperbaiki && posisi + 1 < ringkasan.jumlah) await bukaKomentar(posisi + 1);
  else if (ringkasan.berikutnya !== null) await bukaKomentar(ringkasan.berikutnya);
  else {
    await bukaKomentar(posisi);
    el("pesan").textContent = "Semua komentar di putaran ini sudah dilabeli.";
  }
}

async function pindah(langkah) {
  if (berubah) throw new Error("Ada perubahan yang belum disimpan. Tekan Enter untuk menyimpan atau Esc untuk membatalkan.");
  const tujuan = posisi + langkah;
  if (tujuan >= 0 && tujuan < ringkasan.jumlah) await bukaKomentar(tujuan);
}

function ubah(nama, nilai) {
  if (sibuk || !komentar) return;
  isian[nama] = nilai;
  if (nama !== "lewati") isian.lewati = false;
  berubah = true;
  gambar();
}

function gambar() {
  el("kartu").hidden = !komentar;
  el("putaran").disabled = berubah;
  if (ringkasan) {
    const rata = ringkasan.rata_detik === null ? "" : ` · rata-rata ${ringkasan.rata_detik} detik per komentar`;
    el("kemajuan").textContent = `Selesai ${ringkasan.selesai} dari ${ringkasan.jumlah}${rata}`;
  }
  if (!komentar) {
    el("kemajuan").textContent = "";
    return;
  }
  el("isu").textContent = komentar.isu;
  el("urutan").textContent = `Komentar ${posisi + 1}`;
  el("status").textContent = berubah ? "belum disimpan" : komentar.label ? "tersimpan" : "belum dilabeli";
  el("teks").textContent = komentar.teks;
  for (const t of tombolArah) t.setAttribute("aria-pressed", String(!isian.lewati && isian.arah === t.dataset.arah));
  for (const t of tombolCiri) {
    const ya = !isian.lewati && isian[t.dataset.ciri];
    t.setAttribute("aria-pressed", String(ya));
    t.querySelector("b").textContent = ya ? "ya" : "tidak";
  }
  el("lewati").setAttribute("aria-pressed", String(isian.lewati));
  el("lewati").querySelector("b").textContent = isian.lewati ? "ya" : "tidak";
}

for (const t of tombolArah) t.onclick = () => ubah("arah", t.dataset.arah);
for (const t of tombolCiri) t.onclick = () => ubah(t.dataset.ciri, !isian[t.dataset.ciri]);
el("lewati").onclick = () => ubah("lewati", !isian.lewati);
el("simpan").onclick = () => kerjakan(simpan);
el("mundur").onclick = () => kerjakan(() => pindah(-1));
el("maju").onclick = () => kerjakan(() => pindah(1));
el("batal").onclick = () => kerjakan(async () => muatIsian());
el("putaran").onchange = () => {
  el("putaran").blur();
  kerjakan(bukaPutaran);
};

const tombol = {
  1: () => ubah("arah", "pro"),
  2: () => ubah("arah", "kontra"),
  3: () => ubah("arah", "netral"),
  a: () => ubah("serang", !isian.serang),
  s: () => ubah("slogan", !isian.slogan),
  d: () => ubah("pujian", !isian.pujian),
  l: () => ubah("lewati", !isian.lewati),
  enter: () => kerjakan(simpan),
  arrowleft: () => kerjakan(() => pindah(-1)),
  arrowright: () => kerjakan(() => pindah(1)),
  escape: () => kerjakan(async () => muatIsian()),
};

document.addEventListener("keydown", (e) => {
  if (!komentar || e.repeat || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.target.closest("select, a")) return;
  const aksi = tombol[e.key.toLowerCase()];
  if (!aksi) return;
  e.preventDefault();
  aksi();
});

window.addEventListener("beforeunload", (e) => {
  if (berubah) e.preventDefault();
});

kerjakan(bukaPutaran);
