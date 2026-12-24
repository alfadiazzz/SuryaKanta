/**
 * Kaca pembesar di atas sebuah teks. Isinya salinan teks yang diperbesar dan
 * disembunyikan dari pembaca layar; teks aslinya tetap utuh di bawahnya.
 */
export interface Lensa {
  /** Menggeser lensa ke sebuah elemen di dalam panggung. */
  ke(sasaran: Element): void;
  tampil(ya: boolean): void;
  buang(): void;
}

export function pasangLensa(panggung: HTMLElement, isi: HTMLElement, sasaranAwal: Element): Lensa {
  const lensa = document.createElement("div");
  lensa.className = "lensa";
  lensa.setAttribute("aria-hidden", "true");
  const gagang = document.createElement("div");
  gagang.className = "lensa-gagang";
  const bingkai = document.createElement("div");
  bingkai.className = "lensa-bingkai";
  const kaca = document.createElement("div");
  kaca.className = "lensa-kaca";
  const salinan = document.createElement("div");
  salinan.className = `lensa-salinan ${isi.className}`;
  Object.assign(salinan.dataset, isi.dataset);
  salinan.append(...[...isi.childNodes].map((n) => n.cloneNode(true)));
  kaca.append(salinan);
  lensa.append(gagang, bingkai, kaca);
  panggung.append(lensa);

  let sasaran: Element | undefined = sasaranAwal;

  const taruh = (x: number, y: number) => {
    lensa.style.setProperty("--x", `${x}px`);
    lensa.style.setProperty("--y", `${y}px`);
  };

  const keSasaran = () => {
    salinan.style.width = `${isi.offsetWidth}px`;
    // Untuk potongan yang terbagi beberapa baris, pilih baris terpanjangnya.
    const [kotak] = [...(sasaran?.getClientRects() ?? [])].sort((a, b) => b.width - a.width);
    if (!kotak) return;
    const tempat = panggung.getBoundingClientRect();
    const jari = lensa.offsetWidth / 2;
    // Diam di ujung kanan potongan supaya awal katanya tetap terbaca.
    const x = kotak.right - tempat.left - Math.min(kotak.width / 2, jari * 0.75);
    taruh(Math.min(x, tempat.width - jari * 0.6), kotak.top - tempat.top + kotak.height / 2);
  };

  const gerak = (e: PointerEvent) => {
    // Browser juga mengirim pointermove saat halaman berubah di bawah kursor yang diam.
    if (e.type === "pointermove" && e.movementX === 0 && e.movementY === 0) return;
    const tempat = panggung.getBoundingClientRect();
    sasaran = undefined;
    lensa.classList.add("ikut");
    taruh(e.clientX - tempat.left, e.clientY - tempat.top);
  };
  panggung.addEventListener("pointermove", gerak);
  panggung.addEventListener("pointerdown", gerak);

  const pengamat = new ResizeObserver(keSasaran);
  pengamat.observe(isi);
  keSasaran();

  return {
    ke(tujuan) {
      sasaran = tujuan;
      lensa.classList.remove("ikut");
      keSasaran();
    },
    tampil(ya) {
      lensa.hidden = !ya;
      if (ya) keSasaran();
    },
    buang() {
      pengamat.disconnect();
      panggung.removeEventListener("pointermove", gerak);
      panggung.removeEventListener("pointerdown", gerak);
      lensa.remove();
    },
  };
}
