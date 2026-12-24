import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";

const TINGGI = "Program ini luar biasa! Yang kritik cuma barisan sakit hati. #LanjutkanTerus";
const BUKAN_BUKTI =
  "Ini bukan bukti bahwa penulisnya buzzer. Pendukung yang tulus juga bisa menulis begini.";

// Teks karangan yang memberi tiap hasil pada model karangan di mesin/tes/contoh.
const HASIL = [
  { nama: "tinggi", teks: TINGGI, judul: "Kemiripan tinggi", isi: "Ada beberapa pola", kuat: true },
  {
    nama: "sedang",
    teks: "Program ini harus jalan terus, yang kritik cuma barisan sakit hati",
    judul: "Kemiripan sedang",
    isi: "Ada pola yang sering",
    kuat: true,
  },
  {
    nama: "rendah",
    teks: "Program ini harus jalan terus, luar biasa, memang hebat sekali!",
    judul: "Kemiripan rendah",
    isi: "hampir tidak menunjukkan pola",
    kuat: false,
  },
  {
    nama: "luar lingkup",
    teks: "Hentikan saja program itu #MBG",
    judul: "Di luar lingkup",
    isi: "tampak mengkritik pemerintah",
    kuat: false,
  },
  {
    nama: "tanpa pola",
    teks: "Kapan sekolah di desa saya dapat?",
    judul: "Tidak terlihat pola pro-pemerintah",
    isi: "netral atau arahnya tidak jelas",
    kuat: false,
  },
  {
    nama: "terlalu pendek",
    teks: "Mantap, Pak!",
    judul: "Tidak yakin",
    isi: "terlalu pendek",
    kuat: false,
  },
  {
    nama: "kata asing",
    teks: "aaaa bbbb cccc dddd eeee",
    judul: "Tidak yakin",
    isi: "Banyak kata yang tidak dikenali",
    kuat: false,
  },
  {
    nama: "arah ragu",
    teks: "hebat hebat hebat hebat hebat hebat",
    judul: "Tidak yakin",
    isi: "Arah komentarnya tidak jelas",
    kuat: false,
  },
];

const kolom = (page: Page) => page.getByLabel("Tempel satu komentar");
const periksa = (page: Page) => page.getByRole("button", { name: "Periksa", exact: true });

async function cek(page: Page, teks: string) {
  await kolom(page).fill(teks);
  await periksa(page).click();
}

async function aksesibel(page: Page) {
  const { violations } = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "best-practice"])
    .analyze();
  expect(violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target).join(", ")}`)).toEqual([]);
}

async function tidakGeserKeSamping(page: Page) {
  const [isi, layar] = await page.evaluate(() => [
    document.documentElement.scrollWidth,
    document.documentElement.clientWidth,
  ]);
  expect(isi).toBeLessThanOrEqual(layar!);
}

let galatKonsol: string[] = [];
test.beforeEach(({ page }) => {
  galatKonsol = [];
  page.on("pageerror", (e) => galatKonsol.push(e.message));
  page.on("console", (p) => {
    if (p.type() === "error" && !p.text().includes("model.json")) galatKonsol.push(p.text());
  });
});
test.afterEach(() => expect(galatKonsol.filter((g) => !g.includes("Failed to load"))).toEqual([]));

for (const { nama, teks, judul, isi, kuat } of HASIL) {
  test(`hasil ${nama}`, async ({ page }) => {
    await page.goto("/periksa");
    await cek(page, teks);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(judul);
    await expect(page.getByRole("heading", { level: 1 })).toBeFocused();
    await expect(page.locator("#penjelasan")).toContainText(isi);
    await expect(page.locator("#teks-hasil")).toHaveText(teks);
    await expect(page.getByText("Apakah akunnya baru dibuat?")).toBeVisible();
    if (kuat) await expect(page.locator(".pesan")).toHaveText(BUKAN_BUKTI);
    else await expect(page.locator(".pesan")).not.toContainText("bukan bukti");
    expect(await page.locator("#hasil").innerText()).not.toMatch(/%|skor/i);
    await tidakGeserKeSamping(page);
    await aksesibel(page);
  });
}

test("alasan mengutip kata yang disorot, dan lensa bergerak ke sana", async ({ page }) => {
  await page.goto("/periksa");
  await cek(page, TINGGI);
  await expect(page.locator("#teks-hasil mark")).toHaveText(["Yang kritik cuma barisan sakit hati"]);
  await expect(page.locator(".nama-alasan")).toHaveText([
    "Menyerang orang yang mengkritik, bukan membahas kritiknya",
    "Memuji tanpa contoh atau data",
  ]);
  const lensa = page.locator("#panggung-komentar .lensa");
  await expect(lensa).toBeVisible();
  await page.getByRole("button", { name: "Sembunyikan lensa" }).click();
  await expect(lensa).toBeHidden();
  await page.getByRole("button", { name: "“Yang kritik cuma barisan sakit hati”" }).click();
  await expect(lensa).toBeVisible();
});

for (const ulang of [1, 3, 6, 12]) {
  test(`isi lensa sama susunannya dengan teks asli, ${ulang} kali panjang`, async ({ page }) => {
    await page.goto("/periksa");
    await cek(page, "program ini luar biasa, yang kritik cuma barisan sakit hati. ".repeat(ulang));
    const ukuran = (e: HTMLElement) => [e.offsetWidth, e.offsetHeight];
    const asli = await page.locator("#teks-hasil").evaluate(ukuran);
    expect(await page.locator("#panggung-komentar .lensa-salinan").evaluate(ukuran)).toEqual(asli);
  });
}

test("lensa tidak tertarik ke kursor yang diam", async ({ page }) => {
  await page.goto("/periksa");
  await cek(page, TINGGI);
  await page.waitForTimeout(1000);
  const tengah = (letak: { x: number; y: number; width: number; height: number } | null) => ({
    x: letak!.x + letak!.width / 2,
    y: letak!.y + letak!.height / 2,
  });
  const lensa = tengah(await page.locator("#panggung-komentar .lensa").boundingBox());
  const tanda = (await page.locator("#teks-hasil mark").boundingBox())!;
  expect(lensa.y).toBeGreaterThan(tanda.y);
  expect(lensa.y).toBeLessThan(tanda.y + tanda.height);
});

test("sorotan tepat pada emoji dan baris baru", async ({ page }) => {
  const teks = "👨‍👩‍👧 Program ini luar biasa!\n\nYang kritik cuma barisan sakit hati 😡\n👏";
  await page.goto("/periksa");
  await cek(page, teks);
  await expect(page.locator("#teks-hasil mark")).toHaveText(["Yang kritik cuma barisan sakit hati"]);
  expect(await page.locator("#teks-hasil").evaluate((e) => e.textContent)).toBe(teks);
});

test("HTML dalam komentar tampil sebagai tulisan biasa", async ({ page }) => {
  const teks = `<img src=x onerror="document.title='bocor'"> <b>program ini hebat sekali</b>`;
  await page.goto("/periksa");
  await cek(page, teks);
  await expect(page.locator("#teks-hasil")).toHaveText(teks);
  await expect(page.locator("#hasil img, #hasil b")).toHaveCount(0);
  expect(await page.title()).not.toBe("bocor");
});

test("komentar tidak masuk jaringan, URL, atau penyimpanan", async ({ page, context }) => {
  const minta: string[] = [];
  page.on("request", (r) => minta.push(`${r.method()} ${r.url()} ${r.postData() ?? ""}`));
  await page.goto("/periksa");
  await expect(periksa(page)).toBeEnabled();
  await page.waitForLoadState("networkidle");
  const sebelum = minta.length;
  await cek(page, TINGGI);
  await expect(page.locator("#hasil")).toBeVisible();
  await page.waitForTimeout(300);
  expect(minta.slice(sebelum)).toEqual([]);
  expect(minta.every((m) => m.startsWith("GET http://localhost:4401/"))).toBe(true);
  expect(page.url()).toBe("http://localhost:4401/periksa");
  expect(await page.evaluate(() => localStorage.length + sessionStorage.length)).toBe(0);
  expect(await context.cookies()).toEqual([]);
});

test("kolom kosong", async ({ page }) => {
  await page.goto("/periksa");
  await cek(page, "  \n ");
  await expect(page.getByRole("alert")).toContainText("masih kosong");
  await expect(kolom(page)).toBeFocused();
  await expect(page.locator("#hasil")).toBeHidden();
  await aksesibel(page);
});

test("lebih dari 1.000 karakter tidak dipotong", async ({ page }) => {
  const teks = "program ".repeat(128);
  await page.goto("/periksa");
  await cek(page, teks);
  await expect(page.locator("#jumlah")).toHaveText("1.024 dari 1.000 karakter, kelebihan 24");
  await expect(page.getByRole("alert")).toContainText("kelebihan 24 karakter");
  await expect(kolom(page)).toHaveValue(teks);
  await expect(page.locator("#hasil")).toBeHidden();
  await aksesibel(page);
});

test("komentar terpanjang tetap rapi", async ({ page }) => {
  const teks = `${"x".repeat(180)} ${"yang kritik cuma barisan sakit hati, program ini luar biasa hebat ".repeat(12)}`;
  await page.goto("/periksa");
  await cek(page, teks.slice(0, 1000));
  await expect(page.locator("#hasil")).toBeVisible();
  await tidakGeserKeSamping(page);
});

test("tekan Periksa saat model masih dimuat", async ({ page }) => {
  let lepas = () => {};
  const tahan = new Promise<void>((r) => (lepas = r));
  await page.route("**/model.json", async (r) => {
    await tahan;
    await r.continue();
  });
  await page.goto("/periksa");
  const tombol = page.getByRole("button", { name: "Menyiapkan…" });
  await kolom(page).fill(TINGGI);
  await tombol.click();
  await expect(page.locator("#hasil")).toBeHidden();
  lepas();
  await expect(page.locator("#judul-hasil")).toHaveText("Kemiripan tinggi");
});

for (const [nama, jawaban] of [
  ["tidak bisa diunduh", { status: 500, body: "" }],
  ["rusak", { status: 200, contentType: "application/json", body: "{}" }],
] as const) {
  test(`model ${nama}, lalu coba lagi`, async ({ page }) => {
    await page.route("**/model.json", (r) => r.fulfill(jawaban));
    await page.goto("/periksa");
    await kolom(page).fill(TINGGI);
    await expect(page.getByRole("alert")).toContainText("gagal dimuat");
    await aksesibel(page);
    await page.unroute("**/model.json");
    await page.getByRole("button", { name: "Coba muat lagi" }).click();
    await expect(kolom(page)).toHaveValue(TINGGI);
    await expect(page.getByRole("alert")).toBeEmpty();
    await periksa(page).click();
    await expect(page.locator("#judul-hasil")).toHaveText("Kemiripan tinggi");
  });
}

test("hasil lama hilang saat teks diubah atau diganti", async ({ page }) => {
  await page.goto("/periksa");
  await cek(page, TINGGI);
  await page.getByRole("button", { name: "Ubah teks" }).click();
  await expect(page.locator("#hasil")).toBeHidden();
  await expect(kolom(page)).toHaveValue(TINGGI);
  await expect(kolom(page)).toBeFocused();
  await periksa(page).click();
  await page.getByRole("button", { name: "Periksa komentar lain" }).click();
  await expect(kolom(page)).toHaveValue("");
  await expect(page.locator("#teks-hasil")).toBeEmpty();
});

test("contoh karangan langsung diperiksa", async ({ page }) => {
  await page.goto("/periksa");
  await page.getByRole("button", { name: TINGGI }).click();
  await expect(page.locator("#judul-hasil")).toHaveText("Kemiripan tinggi");
});

test("alur utama dengan keyboard saja", async ({ page }) => {
  await page.goto("/periksa");
  await expect(periksa(page)).toBeEnabled();
  const tekanSampai = async (nama: string) => {
    for (let i = 0; i < 25; i++) {
      await page.keyboard.press("Tab");
      const kini = await page.evaluate(() => {
        const e = document.activeElement as HTMLElement;
        return { nama: e.id || e.textContent.trim(), garis: getComputedStyle(e).outlineStyle };
      });
      if (kini.nama === nama) {
        expect(kini.garis).toBe("solid");
        return;
      }
    }
    throw new Error(`tidak sampai ke ${nama}`);
  };
  await tekanSampai("komentar");
  await page.keyboard.type(TINGGI);
  await tekanSampai("periksa");
  await page.keyboard.press("Enter");
  await expect(page.locator("#judul-hasil")).toBeFocused();
  await tekanSampai("“Yang kritik cuma barisan sakit hati”");
  await page.keyboard.press("Enter");
  await tekanSampai("ubah");
  await page.keyboard.press("Space");
  await expect(kolom(page)).toBeFocused();
});

test("gerakan mati saat pengguna memintanya", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/periksa");
  await cek(page, TINGGI);
  const lama = await page
    .locator("#panggung-komentar .lensa")
    .evaluate((e) => getComputedStyle(e).transitionDuration);
  expect(lama).toBe("0s");
});

test.describe("tanpa JavaScript", () => {
  test.use({ javaScriptEnabled: false });
  test("ada penjelasannya", async ({ page }) => {
    await page.goto("/periksa");
    await expect(page.locator("noscript .galat")).toBeVisible();
    await expect(periksa(page)).toBeDisabled();
  });
});

test("halaman awal muat di layar dan mengantar ke pemeriksa", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("#panggung-sampul .lensa")).toBeVisible();
  await tidakGeserKeSamping(page);
  await aksesibel(page);
  await expect(page.getByText("Versi percobaan")).toBeVisible();
  await expect(page.getByText("Kemiripan tinggi")).toBeVisible();

  // Pada desain awal versi HP ikon penutup pernah menimpa tombolnya.
  const tombol = (await page.locator(".penutup .tombol").boundingBox())!;
  const ikon = (await page.locator(".penutup svg").boundingBox())!;
  expect(ikon.x >= tombol.x + tombol.width || ikon.y >= tombol.y + tombol.height).toBe(true);

  await page.getByRole("link", { name: "Periksa komentar" }).first().click();
  await expect(kolom(page)).toBeVisible();
});

test("contoh di halaman awal mengikuti mode eksperimen", async ({ page }) => {
  await page.goto("http://localhost:4402/");
  await expect(page.getByText("Kemiripan sedang")).toBeVisible();
  await expect(page.getByText("Kemiripan tinggi")).toHaveCount(0);
});

test("halaman pemeriksa muat di layar", async ({ page }) => {
  await page.goto("/periksa");
  await tidakGeserKeSamping(page);
  await aksesibel(page);
});

for (const [nama, alamat] of [
  ["belum diuji", "http://localhost:4401/cara-kerja"],
  ["sudah diuji", "http://localhost:4402/cara-kerja"],
] as const) {
  test(`halaman cara kerja, ${nama}`, async ({ page }) => {
    await page.goto(alamat);
    await tidakGeserKeSamping(page);
    await aksesibel(page);
    await expect(page.getByText("Semua label dibuat satu orang.")).toBeVisible();
    if (nama === "belum diuji") {
      await expect(page.getByText("Model aslinya belum diuji")).toBeVisible();
      await expect(page.locator("table")).toHaveCount(0);
    } else {
      await expect(page.getByText("62,0% (62 dari 100)")).toBeVisible();
      await expect(page.getByText("Batas kelayakan belum terpenuhi")).toBeVisible();
      await expect(page.getByText("tidak bisa dihitung")).toBeVisible();
    }
  });
}
