// Server statis untuk tes, dengan header yang sama seperti di vercel.json.
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, join, normalize } from "node:path";

const JENIS = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript",
  ".css": "text/css",
  ".json": "application/json",
  ".svg": "image/svg+xml",
  ".woff2": "font/woff2",
};
const { headers } = JSON.parse(await readFile("vercel.json", "utf8"));
const tetap = Object.fromEntries(headers[0].headers.map((h) => [h.key, h.value]));

for (const [folder, port] of [
  ["dist-tes/karangan", 4401],
  ["dist-tes/eksperimen", 4402],
]) {
  createServer(async (minta, jawab) => {
    const jalur = normalize(new URL(minta.url, "http://x").pathname);
    const berkas = extname(jalur) ? jalur : join(jalur, "index.html");
    try {
      const isi = await readFile(join(folder, berkas));
      jawab.writeHead(200, { ...tetap, "Content-Type": JENIS[extname(berkas)] }).end(isi);
    } catch {
      jawab.writeHead(404, tetap).end();
    }
  }).listen(port);
}
