// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * Runs every Python, JavaScript, and C example of the site with the published
 * packages, and compares what it prints with the documented output, so that
 * an example cannot drift from the library. The output of an example is in
 * its comments that begin with an arrow, in the order in which it is printed:
 *
 *     print(greek.analyze("e)/lusa")[0].lemma)  # → lu/w
 *
 *     for (const analysis of await greek.analyze("lu/omen")) {
 *       console.log(analysis.tense);
 *     }
 *     // → present
 *     // → present
 *
 * An example that opens a library is a whole program. The others go on from
 * Getting started: they find the contexts `greek` and `latin` open, over the
 * data in `morpheus-data` and `latin-data`. An example that cannot run here,
 * as one for a browser, has `no-run` after its language, and no arrow.
 *
 * No line of a code block is wider than the column of text (76 columns).
 *
 * The examples run in `.examples/`, which `setup_examples.mjs` prepares, or in
 * the directory that `MORPHEUS_DOCS_EXAMPLES` gives. Give words to check only
 * the pages whose path has one of them.
 */
import { execFile } from "node:child_process";
import { access, mkdir, rm, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { FLAG_EXAMPLES } from "./flag_examples.mjs";
import { fences, readPages } from "./pages.mjs";

const DIRECTORY = process.env.MORPHEUS_DOCS_EXAMPLES ??
  fileURLToPath(new URL("../.examples", import.meta.url));
const PYTHON = join(DIRECTORY, ".venv", "bin", "python");
const COLUMNS = 76;

const PRELUDES = {
  python: `
from libmorpheus import Language as _Language, Library as _Library
library = _Library("morpheus-native/lib/libmorpheus.so")
greek = library.context("morpheus-data", _Language.GREEK)
latin = library.context("latin-data", _Language.LATIN)
`,
  node: `
import * as _binding from "@libmorpheus/node";
import { nativeLibraryPath as _path } from "@libmorpheus/node/native";
const library = new _binding.MorpheusLibrary(_path("morpheus-native"));
const greek = library.createContext("morpheus-data", 0);
const latin = library.createContext("latin-data", 1);
`,
  wasm: `
import * as _binding from "@libmorpheus/wasm";
const morpheus = await _binding.createMorpheus();
const greek = morpheus.open({ stemlib: morpheus.mountDirectory("morpheus-data", "/greek"), language: 0 });
const latin = morpheus.open({ stemlib: morpheus.mountDirectory("latin-data", "/latin"), language: 1 });
`,
};
const C_HEAD = `#include <morpheus/morpheus.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
`;
const C_OPEN = `
int main(void) {
  morpheus_context *greek = NULL, *latin = NULL;
  if (morpheus_open_path(MORPHEUS_ABI_VERSION, (const uint8_t *)"morpheus-data", 13, MORPHEUS_LANGUAGE_GREEK, &greek) ||
      morpheus_open_path(MORPHEUS_ABI_VERSION, (const uint8_t *)"latin-data", 10, MORPHEUS_LANGUAGE_LATIN, &latin)) return 99;
`;

function run(command, args) {
  return new Promise((resolve) => {
    execFile(command, args, { cwd: DIRECTORY, timeout: 120_000, maxBuffer: 1 << 26 }, (error, stdout, stderr) =>
      resolve({ ok: error === null, stdout, stderr: stderr || String(error ?? "") }));
  });
}

/** The variant of a block that runs: `js [wasm]` is `wasm`. */
function variantsOf(info) {
  const [language] = info.split(/\s/);
  const label = info.match(/\[(\w+)\]/)?.[1];
  if (language === "python") return ["python"];
  if (language === "c") return ["c"];
  if (language === "js") return label === undefined ? ["node", "wasm"] : [label];
  return [];
}

function expected(code) {
  return code.split("\n").flatMap((line) => line.match(/(?:#|\/\/) → ?(.*)$/)?.[1] ?? []);
}

async function execute(variant, code, name) {
  const base = join(DIRECTORY, "run", name);
  if (variant === "python") {
    const whole = /\bLibrary\(/.test(code);
    await writeFile(`${base}.py`, `${whole ? "" : PRELUDES.python}${code}\n`);
    return run(PYTHON, [`${base}.py`]);
  }
  if (variant === "c") {
    const whole = /\bint main\(/.test(code);
    // The functions that an example defines stay before main.
    const at = code.search(/^\/\* In main\(\)/m);
    const source = whole
      ? code
      : `${C_HEAD}${at > 0 ? code.slice(0, at) : ""}${C_OPEN}${at > 0 ? code.slice(at) : code}\n  return 0;\n}\n`;
    await writeFile(`${base}.c`, source);
    const built = await run("cc", [
      "-std=c17", "-D_POSIX_C_SOURCE=200809L", "-Wall", "-Wextra", "-Werror", "-Wno-unused-variable",
      "-Wno-unused-but-set-variable",
      `${base}.c`, "-o", base, "-Imorpheus-native/include", "-Lmorpheus-native/lib", "-lmorpheus", "-lpthread",
      `-Wl,-rpath,${join(DIRECTORY, "morpheus-native/lib")}`,
    ]);
    return built.ok ? run(base, []) : built;
  }
  const whole = /\b(new MorpheusLibrary|createMorpheus)\(/.test(code);
  await writeFile(`${base}.mjs`, `${whole ? "" : PRELUDES[variant]}${code}\n`);
  return run(process.execPath, [`${base}.mjs`]);
}

await access(join(DIRECTORY, "morpheus-data")).catch(() => {
  console.error(`No examples directory at ${DIRECTORY}: run node scripts/setup_examples.mjs first.`);
  process.exit(2);
});
await rm(join(DIRECTORY, "run"), { recursive: true, force: true });
await mkdir(join(DIRECTORY, "run"));

const words = process.argv.slice(2);
const failures = [];
const jobs = [];
for (const { path, text } of await readPages()) {
  if (words.length > 0 && !words.some((word) => path.includes(word))) continue;
  for (const { info, line, code } of fences(text)) {
    const place = `${path}:${line}`;
    if (path !== "c/api.md") {
      code.split("\n").forEach((content, index) => {
        const columns = [...content.replace(/\p{M}/gu, "")].length;
        if (columns > COLUMNS) failures.push(`${path}:${line + 1 + index}: ${columns} columns`);
      });
    }
    if (path === "c/api.md" || info.includes("no-run")) {
      if (path !== "c/api.md" && expected(code).length > 0) {
        failures.push(`${place}: an example that does not run gives an output`);
      }
      continue;
    }
    for (const variant of variantsOf(info)) {
      jobs.push({ place, variant, code, name: `${path.replace(/\W/g, "_")}_${line}_${variant}` });
    }
  }
}
const counts = {};
let next = 0;
await Promise.all(Array.from({ length: 2 }, async () => {
  while (next < jobs.length) {
    const { place, variant, code, name } = jobs[next++];
    const wanted = expected(code).join("\n").trimEnd();
    const { ok, stdout, stderr } = await execute(variant, code, name);
    counts[variant] = (counts[variant] ?? 0) + 1;
    if (!ok) failures.push(`${place} (${variant}) fails:\n${stdout}${stderr}`);
    else if (stdout.trimEnd() !== wanted) {
      failures.push(`${place} (${variant}) prints:\n${stdout}\ninstead of:\n${wanted}`);
    }
  }
}));

// The examples of the morphology flags.
if (words.length === 0) {
  const { ok, stdout, stderr } = await execute(
    "python",
    `import json
for flag, (form, lemma) in json.loads(r'''${JSON.stringify(FLAG_EXAMPLES)}''').items():
    if not any(a.lemma == lemma and flag in a.morph_flags for a in greek.analyze(form)):
        print(flag, form, [(a.lemma, a.morph_flags) for a in greek.analyze(form)])`,
    "flags",
  );
  if (!ok || stdout !== "") failures.push(`morphology flags:\n${stdout}${ok ? "" : stderr}`);
}

if (failures.length > 0) {
  console.error(failures.join("\n\n"));
  console.error(`\n${failures.length} failures.`);
  process.exit(1);
}
console.log(`Examples run: ${Object.entries(counts).map(([variant, n]) => `${n} ${variant}`).join(", ")}.`);
