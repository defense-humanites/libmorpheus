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
 * The examples of a page are then run again one after the other, in one
 * program, as a reader who follows the page runs them: the first goes on from
 * Getting started, with `greek` alone, or is a whole program, and each sees
 * what those before it defined, opened, and closed. One that cannot run
 * without those before it has `goes-on` after its language, and runs there
 * alone.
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
import { FLAGS } from "./flags.mjs";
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

/** Whether an example opens the library by itself. */
function isWhole(variant, code) {
  if (variant === "c") return /\bint main\(/.test(code);
  if (variant === "python") return /\bLibrary\(/.test(code);
  return /\b(new MorpheusLibrary|createMorpheus)\(/.test(code);
}

/**
 * The examples of a page in one program: in Python, one after the other; in
 * JavaScript and C, each in a block inside that of the one before, whose
 * names it sees and may take for its own. The imports of JavaScript go first.
 */
function chain(variant, codes) {
  if (variant === "python") return codes.join("\n");
  const heads = new Set();
  const bodies = codes.map((code) => {
    if (variant === "c") {
      const at = code.search(/^\/\* In main\(\)/m);
      if (at > 0) heads.add(code.slice(0, at));
      return at > 0 ? code.slice(at) : code;
    }
    return code.replace(/^import [\s\S]*? from ".+";\n/gm, (line) => {
      for (const [, names, from] of line.matchAll(/^import \{([\s\S]*)\} from (".+");/g)) {
        for (const name of names.split(",").map((part) => part.trim()).filter(Boolean)) {
          heads.add(`import { ${name} } from ${from};`);
        }
      }
      return "";
    });
  });
  const last = bodies.length - 1;
  return {
    head: [...heads].join("\n"),
    body: bodies.map((body, i) => i === 0 ? body : `{\n${body}`).join("\n") + "\n}".repeat(last),
  };
}

function expected(code) {
  return code.split("\n").flatMap((line) => line.match(/(?:#|\/\/) → ?(.*)$/)?.[1] ?? []);
}

async function execute(variant, code, name, { alone = true, head = "" } = {}) {
  const base = join(DIRECTORY, "run", name);
  const whole = isWhole(variant, code);
  // `latin` is open for an example that uses it without opening it. A page
  // opens its own before it uses it.
  const latin = alone && /\blatin\b/.test(code) && !/(^|const |\*)latin = /m.test(code);
  const prelude = (text) => latin ? text : text.replace(/^.*\blatin = .*\n/m, "");
  if (variant === "python") {
    await writeFile(`${base}.py`, `${whole ? "" : prelude(PRELUDES.python)}${code}\n`);
    return run(PYTHON, [`${base}.py`]);
  }
  if (variant === "c") {
    // The functions that an example defines stay before main.
    const at = alone ? code.search(/^\/\* In main\(\)/m) : 0;
    const source = whole
      ? code
      : `${C_HEAD}${head}${at > 0 ? code.slice(0, at) : ""}${latin ? C_OPEN : C_OPEN.replace("*latin", "*unopened").replace("&latin", "&unopened")}${at > 0 ? code.slice(at) : code}\n  return 0;\n}\n`;
    await writeFile(`${base}.c`, source);
    const built = await run("cc", [
      "-std=c17", "-D_POSIX_C_SOURCE=200809L", "-Wall", "-Wextra", "-Werror", "-Wno-unused-variable",
      "-Wno-unused-but-set-variable",
      `${base}.c`, "-o", base, "-Imorpheus-native/include", "-Lmorpheus-native/lib", "-lmorpheus", "-lpthread",
      `-Wl,-rpath,${join(DIRECTORY, "morpheus-native/lib")}`,
    ]);
    return built.ok ? run(base, []) : built;
  }
  await writeFile(`${base}.mjs`, `${head}${whole ? "" : prelude(PRELUDES[variant])}${code}\n`);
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
const pages = new Map();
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
      if (!info.includes("goes-on")) {
        jobs.push({ place, variant, code, name: `${path.replace(/\W/g, "_")}_${line}_${variant}` });
      }
      const key = `${path} ${variant}`;
      if (!pages.has(key)) pages.set(key, [[]]);
      const chains = pages.get(key);
      // A whole program begins again; in C, nothing goes on from one.
      if (isWhole(variant, code)) chains.push([]);
      if (variant !== "c" || !isWhole(variant, code)) chains.at(-1).push(code);
    }
  }
}
const alone = jobs.length;
for (const [key, chains] of pages) {
  const [path, variant] = key.split(" ");
  chains.filter((codes) => codes.length > 1).forEach((codes, index) => {
    const made = chain(variant, codes);
    jobs.push({
      place: `${path}, its examples one after the other`,
      variant,
      code: variant === "python" ? made : made.body,
      options: { alone: false, head: variant === "python" ? "" : `${made.head}\n` },
      wanted: codes.flatMap(expected).join("\n"),
      name: `${path.replace(/\W/g, "_")}_page${index}_${variant}`,
    });
  });
}
const counts = {};
// Two at a time, but never two of one page: its Python and JavaScript examples
// can write the same file.
const waiting = [...jobs];
const busy = new Set();
const pageOf = ({ place }) => place.split(/[:,]/)[0];
await Promise.all(Array.from({ length: 2 }, async () => {
  while (waiting.length > 0) {
    const at = waiting.findIndex((job) => !busy.has(pageOf(job)));
    if (at < 0) {
      await new Promise((resolve) => setTimeout(resolve, 20));
      continue;
    }
    const [job] = waiting.splice(at, 1);
    const page = pageOf(job);
    busy.add(page);
    const { place, variant, code, name, options, wanted: whole } = job;
    const wanted = (whole ?? expected(code).join("\n")).trimEnd();
    const { ok, stdout, stderr } = await execute(variant, code, name, options);
    if (options === undefined) counts[variant] = (counts[variant] ?? 0) + 1;
    if (!ok) failures.push(`${place} (${variant}) fails:\n${stdout}${stderr}`);
    else if (stdout.trimEnd() !== wanted) {
      failures.push(`${place} (${variant}) prints:\n${stdout}\ninstead of:\n${wanted}`);
    }
    busy.delete(page);
  }
}));

// The examples of the morphology flags.
if (words.length === 0) {
  const { ok, stdout, stderr } = await execute(
    "python",
    `import json
for flag, (meaning, *example) in json.loads(r'''${JSON.stringify(FLAGS)}''').items():
    if not example: continue
    form, lemma, *language = example
    analyses = (latin if language else greek).analyze(form)
    if not any(a.lemma == lemma and flag in a.morph_flags for a in analyses):
        print(flag, form, [(a.lemma, a.morph_flags) for a in analyses])`,
    "flags",
  );
  if (!ok || stdout !== "") failures.push(`morphology flags:\n${stdout}${ok ? "" : stderr}`);
}

if (failures.length > 0) {
  console.error(failures.join("\n\n"));
  console.error(`\n${failures.length} failures.`);
  process.exit(1);
}
console.log(`Examples run: ${Object.entries(counts).map(([variant, n]) => `${n} ${variant}`).join(", ")}; pages run in one program: ${jobs.length - alone}.`);
