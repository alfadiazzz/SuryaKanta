import { defineConfig } from "astro/config";

export default defineConfig({
  output: "static",
  outDir: process.env.SURYAKANTA_KELUARAN ?? "dist",
  devToolbar: { enabled: false },
  // Skrip dan gaya selalu jadi berkas sendiri supaya lolos aturan CSP di vercel.json.
  build: { inlineStylesheets: "never" },
  vite: {
    build: { assetsInlineLimit: 0 },
    server: { fs: { allow: [".."] } },
  },
});
