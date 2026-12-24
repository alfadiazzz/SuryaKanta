import { readFileSync } from "node:fs";

import { type Model, siapkanModel } from "../src/model.ts";

export function bacaJson(jalur: string): any {
  return JSON.parse(readFileSync(new URL(jalur, import.meta.url), "utf8"));
}

/** Model kecil yang dilatih dari data karangan. */
export const model: Model = siapkanModel(bacaJson("./contoh/model.json"));
