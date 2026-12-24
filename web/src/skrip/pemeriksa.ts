import {
  type Alasan,
  type Hasil,
  MAKS_KARAKTER,
  type Model,
  muatModel,
  periksa,
  TeksTidakValid,
} from "suryakanta-mesin";
import { bagiTeks } from "../lib/sorot.ts";
import { ALASAN, JUDUL, penjelasan, PESAN } from "../lib/teks.ts";
import { type Lensa, pasangLensa } from "./lensa.ts";

const ambil = <T extends HTMLElement = HTMLElement>(id: string) =>
  document.getElementById(id) as T;

const tulis = ambil("tulis");
const kolom = ambil<HTMLTextAreaElement>("komentar");
const jumlah = ambil("jumlah");
const galat = ambil("galat");
const cobaLagi = ambil<HTMLButtonElement>("coba-lagi");
const tombol = ambil<HTMLButtonElement>("periksa");
const tampilan = ambil("hasil");
const judulHasil = ambil("judul-hasil");
const panggung = ambil("panggung-komentar");
const teksHasil = ambil("teks-hasil");
const saklar = ambil<HTMLButtonElement>("saklar-lensa");
const daftarAlasan = ambil("alasan");

const bulat = (n: number) => n.toLocaleString("id-ID");

let model: Model | undefined;
let menungguModel = false;
let lensa: Lensa | undefined;

function tunjukkanGalat(pesan: string, salahTeks = false) {
  galat.textContent = pesan;
  kolom.toggleAttribute("aria-invalid", salahTeks);
  if (salahTeks) kolom.setAttribute("aria-invalid", "true");
}

function hitung() {
  const n = kolom.value.length;
  const lebih = n - MAKS_KARAKTER;
  jumlah.textContent =
    `${bulat(n)} dari ${bulat(MAKS_KARAKTER)} karakter` +
    (lebih > 0 ? `, kelebihan ${bulat(lebih)}` : "");
  jumlah.classList.toggle("lebih", lebih > 0);
}

async function siapkanModel() {
  cobaLagi.hidden = true;
  tunjukkanGalat("");
  tombol.textContent = "Menyiapkan…";
  try {
    model = await muatModel("/model.json");
  } catch {
    tombol.textContent = "Periksa";
    menungguModel = false;
    tunjukkanGalat(
      "Alat pemeriksanya gagal dimuat. Cek sambungan internet, lalu coba lagi. Komentarmu tetap ada di kolom.",
    );
    cobaLagi.hidden = false;
    return;
  }
  tombol.textContent = "Periksa";
  if (menungguModel) {
    menungguModel = false;
    jalankan();
  }
}

function jalankan() {
  const teks = kolom.value;
  if (teks.trim() === "") {
    tunjukkanGalat("Kolomnya masih kosong. Tempelkan komentar dulu, lalu tekan Periksa.", true);
    kolom.focus();
    return;
  }
  if (!model) {
    // Saat gagal dimuat, tombol "Coba muat lagi" yang memulai ulang.
    if (cobaLagi.hidden) menungguModel = true;
    else cobaLagi.focus();
    return;
  }
  try {
    tampilkan(teks, periksa(teks, model));
  } catch (e) {
    if (!(e instanceof TeksTidakValid)) throw e;
    const lebih = teks.length - MAKS_KARAKTER;
    tunjukkanGalat(
      `Komentarnya kelebihan ${bulat(lebih)} karakter. Pendekkan dulu, lalu tekan Periksa.`,
      true,
    );
    kolom.focus();
  }
}

function buatAlasan(teks: string, { ciri, potongan }: Alasan): HTMLLIElement {
  const butir = document.createElement("li");
  butir.dataset.ciri = ciri;
  const judul = document.createElement("p");
  judul.className = "nama-alasan";
  judul.textContent = ALASAN[ciri];
  butir.append(judul);

  if (potongan.length === 0) {
    const catatan = document.createElement("p");
    catatan.textContent =
      ciri === "pujian" ? "Tidak ada kata khusus yang ditandai." : "Kata pemicunya tidak jelas.";
    butir.append(catatan);
    return butir;
  }

  const kutipan = document.createElement("ul");
  kutipan.className = "kutipan";
  for (const { awal, akhir } of potongan) {
    const tunjuk = document.createElement("button");
    tunjuk.type = "button";
    tunjuk.textContent = `“${teks.slice(awal, akhir)}”`;
    tunjuk.setAttribute("translate", "no");
    tunjuk.addEventListener("click", () => {
      const sasaran = teksHasil.querySelector(`[data-awal="${awal}"]`);
      if (!sasaran) return;
      aturLensa(true);
      lensa?.ke(sasaran);
      const { top, bottom } = sasaran.getBoundingClientRect();
      if (top < 0 || bottom > window.innerHeight) panggung.scrollIntoView({ block: "start" });
    });
    const baris = document.createElement("li");
    baris.append(tunjuk);
    kutipan.append(baris);
  }
  butir.append(kutipan);
  return butir;
}

function aturLensa(ya: boolean) {
  lensa?.tampil(ya);
  panggung.classList.toggle("tanpa-lensa", !ya);
  saklar.textContent = ya ? "Sembunyikan lensa" : "Tampilkan lensa";
}

function tampilkan(teks: string, hasil: Hasil) {
  tunjukkanGalat("");
  judulHasil.textContent = JUDUL[hasil.tingkat];
  ambil("penjelasan").textContent = penjelasan(hasil);

  let awal = 0;
  teksHasil.replaceChildren(
    ...bagiTeks(teks, hasil.alasan).map((bagian) => {
      const simpul = document.createElement(bagian.ciri.length ? "mark" : "span");
      if (bagian.ciri.length) simpul.dataset.ciri = bagian.ciri.join(" ");
      simpul.dataset.awal = String(awal);
      simpul.textContent = bagian.teks;
      awal += bagian.teks.length;
      return simpul;
    }),
  );
  teksHasil.dataset.ukuran =
    teks.length <= 100 ? "besar" : teks.length <= 260 ? "sedang" : teks.length <= 520 ? "kecil" : "mungil";

  daftarAlasan.replaceChildren(...hasil.alasan.map((a) => buatAlasan(teks, a)));
  ambil("bagian-alasan").hidden = hasil.alasan.length === 0;

  const [utama, lanjut] = PESAN[hasil.tingkat];
  ambil("pesan-utama").textContent = utama;
  ambil("pesan-lanjut").textContent = lanjut;
  ambil("pita").classList.toggle("kuat", hasil.tingkat === "sedang" || hasil.tingkat === "tinggi");

  tulis.hidden = true;
  tampilan.hidden = false;
  window.scrollTo(0, 0);
  // Fokus ke judul membuat pembaca layar langsung membacakan hasilnya.
  judulHasil.focus({ preventScroll: true });

  const tanda = teksHasil.querySelector("mark");
  saklar.hidden = !tanda;
  if (tanda) {
    lensa = pasangLensa(panggung, teksHasil, tanda);
    aturLensa(true);
  } else {
    panggung.classList.add("tanpa-lensa");
  }
}

/** Hasil lama dihapus, bukan hanya disembunyikan, supaya tidak keliru dibaca. */
function kembali(kosongkan: boolean) {
  lensa?.buang();
  lensa = undefined;
  teksHasil.replaceChildren();
  daftarAlasan.replaceChildren();
  tampilan.hidden = true;
  tulis.hidden = false;
  if (kosongkan) kolom.value = "";
  hitung();
  window.scrollTo(0, 0);
  kolom.focus({ preventScroll: true });
}

kolom.addEventListener("input", () => {
  hitung();
  if (kolom.hasAttribute("aria-invalid")) tunjukkanGalat("");
});
tombol.addEventListener("click", jalankan);
cobaLagi.addEventListener("click", () => {
  kolom.focus();
  void siapkanModel();
});
saklar.addEventListener("click", () => aturLensa(panggung.classList.contains("tanpa-lensa")));
ambil("baru").addEventListener("click", () => kembali(true));
ambil("ubah").addEventListener("click", () => kembali(false));
for (const contoh of document.querySelectorAll<HTMLButtonElement>(".pilih-contoh")) {
  contoh.disabled = false;
  contoh.addEventListener("click", () => {
    kolom.value = contoh.textContent;
    hitung();
    tunjukkanGalat("");
    jalankan();
  });
}

tombol.disabled = false;
hitung();

const tagline = document.querySelector<HTMLElement>(".tagline")!;
const akhir = document.createElement("span");
akhir.textContent = "percaya.";
tagline.replaceChildren(tagline.textContent.trim().replace(/percaya\.$/, ""), akhir);
void document.fonts.ready.then(() => pasangLensa(ambil("panggung-judul"), tagline, akhir));

void siapkanModel();
