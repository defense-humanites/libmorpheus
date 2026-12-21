// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * What the site takes from the repository, written before each build and left
 * out of Git: the project's marks (`docs/assets/`), the names of the codes, which
 * the WebAssembly package will have in its next version, and the reference
 * pages made from the sources (`generate_reference.mjs`).
 */
import { copyFile, mkdir, readFile, writeFile } from "node:fs/promises";
import { generateReference } from "./generate_reference.mjs";

const ASSETS = new URL("../../../docs/assets/", import.meta.url);
const PUBLIC = new URL("../content/public/", import.meta.url);

await mkdir(PUBLIC, { recursive: true });
for (
  const [from, to] of [
    ["libmorpheus-logo-clair.svg", "logo-light.svg"],
    ["libmorpheus-logo-sombre.svg", "logo-dark.svg"],
    ["libmorpheus-symbol.svg", "favicon.svg"],
    ["libmorpheus-social.png", "social.png"],
  ]
) {
  await copyFile(new URL(from, ASSETS), new URL(to, PUBLIC));
}
// To remove, with the section of `wasm/module-and-data` that gives it, once the
// site describes a version of the package that has `@libmorpheus/wasm/names`.
const WASM = new URL("../../../bindings/js/wasm/", import.meta.url);
await copyFile(new URL("names.mjs", WASM), new URL("names.mjs", PUBLIC));
await writeFile(
  new URL("names.d.mts", PUBLIC),
  (await readFile(new URL("names.d.ts", WASM), "utf8")).replace('"./index.d.ts"', '"@libmorpheus/wasm"'),
);
await generateReference();
