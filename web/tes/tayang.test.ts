import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { test } from "node:test";

test("build di Vercel gagal selama modelnya karangan", () => {
  const { status, stdout, stderr } = spawnSync("npx", ["astro", "build"], {
    encoding: "utf8",
    env: {
      ...process.env,
      VERCEL: "1",
      SURYAKANTA_KARANGAN: "1",
      SURYAKANTA_KELUARAN: "dist-tes/vercel",
    },
  });
  assert.notEqual(status, 0);
  assert.match(stdout + stderr, /Belum boleh tayang/);
});
