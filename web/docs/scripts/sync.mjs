// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * What the site takes from the repository, written before each build and left
 * out of Git: the project's marks (`docs/assets/`), and the reference pages
 * made from the sources (`generate_reference.mjs`).
 */
import { copyFile, mkdir } from "node:fs/promises";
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
await generateReference();
