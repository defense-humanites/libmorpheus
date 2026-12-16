// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * Checks the names that the pages give in each language, `:n[…]`, against
 * the sources: an identifier that a binding or the C headers do not have
 * fails. `generate_reference.mjs` checks those of the generated pages.
 */
import { readdir, readFile } from "node:fs/promises";
import { readPages } from "./pages.mjs";

const ROOT = new URL("../../../", import.meta.url);

async function sources(...paths) {
  const texts = await Promise.all(paths.map(async (path) => {
    const url = new URL(path, ROOT);
    if (!path.endsWith("/")) return readFile(url, "utf8");
    const files = (await readdir(url)).filter((file) => /\.(py|d\.ts|h)$/.test(file));
    return (await Promise.all(files.map((file) => readFile(new URL(file, url), "utf8")))).join("\n");
  }));
  return new Set(texts.join("\n").match(/\w+/g));
}

const known = {
  python: await sources("bindings/python/src/libmorpheus/", "bindings/python/pyproject.toml"),
  node: await sources("bindings/js/node/", "bindings/js/node/package.json"),
  wasm: await sources("bindings/js/wasm/", "bindings/js/data/package.json"),
  c: await sources("include/morpheus/", "bindings/js/data/package.json"),
};
/** The command npx, and the values that stand for a name. */
const PLAIN = /^(npx|medio|passive|Attic|\d+)$/;

const failures = [];
let count = 0;
for (const { path, text } of await readPages()) {
  for (const [whole, list] of text.matchAll(/:n\[((?:[^\[\]]|\[[^\[\]]*\])+)\]/g)) {
    const parts = list.split(" / ");
    const [python, node, wasm, c] = parts.length === 3 ? [parts[0], parts[1], parts[1], parts[2]] : parts;
    for (const [language, name] of Object.entries({ python, node, wasm, c })) {
      for (const word of name.match(/\w+/g) ?? []) {
        count++;
        if (!known[language].has(word) && !PLAIN.test(word)) {
          failures.push(`${path}: ${word} is not in the sources (${language}), in ${whole}`);
        }
      }
    }
  }
}
if (failures.length > 0) {
  console.error(failures.join("\n"));
  process.exit(1);
}
console.log(`${count} names checked.`);
