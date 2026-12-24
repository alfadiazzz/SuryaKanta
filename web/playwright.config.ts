import { defineConfig } from "@playwright/test";

const bangun = (folder: string, tambahan = "") =>
  `SURYAKANTA_KARANGAN=1 ${tambahan} SURYAKANTA_KELUARAN=dist-tes/${folder} npx astro build`;

export default defineConfig({
  testDir: "tes",
  testMatch: "*.spec.ts",
  fullyParallel: true,
  reporter: "list",
  use: { baseURL: "http://localhost:4401", trace: "retain-on-failure" },
  projects: [
    { name: "hp", use: { viewport: { width: 360, height: 740 }, hasTouch: true, isMobile: true } },
    { name: "desktop", use: { viewport: { width: 1280, height: 820 } } },
  ],
  webServer: {
    command: [
      bangun("karangan"),
      bangun("eksperimen", "SURYAKANTA_RINGKASAN_KARANGAN=tes/contoh/ringkasan-karangan.json"),
      "node tes/server.mjs",
    ].join(" && "),
    url: "http://localhost:4402",
    reuseExistingServer: false,
  },
});
