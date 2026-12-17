// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * The versions this documentation describes: those that the site's own
 * `package.json` pins, the published packages with which every example is run
 * (`check_examples.mjs`), and the native release that they declare. They move
 * when a release is out, not when the tree prepares it.
 */
import { readFileSync } from "node:fs";

const manifest = JSON.parse(readFileSync(new URL("../package.json", import.meta.url), "utf8"));
const pinned = manifest.devDependencies;

export const VERSIONS = {
  native: manifest.documents.native,
  abi: manifest.documents.abi,
  python: manifest.documents.python,
  node: pinned["@libmorpheus/node"],
  wasm: pinned["@libmorpheus/wasm"],
  data: pinned["@libmorpheus/data"],
};
