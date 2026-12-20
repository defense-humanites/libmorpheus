// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * Prepares `.examples/`, where `check_examples.mjs` runs the examples, with
 * the commands that the documentation gives: the published packages at the
 * versions it describes, the native release that they declare, the Alpheios
 * data with the generation index, and the Latin of the Perseids data. It needs
 * Linux or macOS, Python 3.11 or later, and a C compiler.
 */
import { execFileSync } from "node:child_process";
import { mkdir, rm, symlink } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { VERSIONS } from "./versions.mjs";

const ROOT = fileURLToPath(new URL("../", import.meta.url));
const DIRECTORY = `${ROOT}.examples`;
const run = (command, ...args) =>
  execFileSync(command, args, { cwd: DIRECTORY, stdio: "inherit" });

await rm(DIRECTORY, { recursive: true, force: true });
await mkdir(DIRECTORY);
await symlink(`${ROOT}node_modules`, `${DIRECTORY}/node_modules`);
run("python3", "-m", "venv", ".venv");
run(".venv/bin/python", "-m", "pip", "install", "--quiet", `libmorpheus==${VERSIONS.python}`, "greek-conversion==1.0.0");
run(".venv/bin/libmorpheus-native", "--output", "morpheus-native");
if (process.platform === "darwin") {
  // The examples name the library as on Linux.
  await symlink("libmorpheus.dylib", `${DIRECTORY}/morpheus-native/lib/libmorpheus.so`);
}
run("npx", "libmorpheus-data", "--dataset", "alpheios", "--with-gener", "--manifest", "--output", "morpheus-data");
run("npx", "libmorpheus-data", "--dataset", "perseids", "--subset", "runtime", "--languages", "lat", "--with-gener", "--output", "latin-data");
