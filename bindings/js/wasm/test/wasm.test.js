// SPDX-License-Identifier: AGPL-3.0-or-later
//
// Smoke tests for the WebAssembly facade. They need a built module and a
// stemlib checkout:
//
//   MORPHEUS_WASM_MODULE=build/wasm/wasm/morpheus.mjs \
//   MORPHEUS_STEMLIB=stemlib node --test bindings/js/wasm/test/*.test.js
//
// MORPHEUS_GENER_STEMLIB may name a prepared Greek directory holding
// gener.index to exercise generation as well, and
// MORPHEUS_LATIN_GENER_STEMLIB a Latin one holding Latin/gener.index.

import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { join, relative, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import process from "node:process";
import test from "node:test";

import {
  ABI_VERSION,
  Morpheus,
  MorpheusAnalysisOption,
  MorpheusCompatFlag,
  MorpheusError,
  MorpheusLanguage,
  MorpheusMeter,
  MorpheusOption,
  MorpheusSyllableFlag,
  MorpheusWeight,
  MorpheusStatus,
  createMorpheus,
} from "../index.mjs";

const moduleUrl = pathToFileURL(
  resolve(process.env.MORPHEUS_WASM_MODULE ?? "build/wasm/wasm/morpheus.mjs"),
);
const stemlibRoot = resolve(process.env.MORPHEUS_STEMLIB ?? "stemlib");
const generationRoot = process.env.MORPHEUS_GENER_STEMLIB
  ? resolve(process.env.MORPHEUS_GENER_STEMLIB)
  : null;
const latinGenerationRoot = process.env.MORPHEUS_LATIN_GENER_STEMLIB
  ? resolve(process.env.MORPHEUS_LATIN_GENER_STEMLIB)
  : null;

function listFiles(directory) {
  const files = [];
  const walk = (current) => {
    for (const entry of readdirSync(current)) {
      const path = join(current, entry);
      if (statSync(path).isDirectory()) walk(path);
      else files.push(path);
    }
  };
  walk(directory);
  return files;
}

test("the former name of the analysis options is kept", () => {
  assert.equal(MorpheusOption, MorpheusAnalysisOption);
});

test("module reports the expected ABI and layouts", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  assert.equal(morpheus.abiVersion, ABI_VERSION);
  assert.match(morpheus.version, /^\d+\.\d+\.\d+/);
  assert.equal(morpheus.statusMessage(MorpheusStatus.Ok).length > 0, true);
});

test("a module that cannot be instantiated rejects the promise", { timeout: 10_000 }, async () => {
  // (module (import "x" "y" (func))): an import that no loader supplies
  const wasmModule = new WebAssembly.Module(new Uint8Array([
    0, 97, 115, 109, 1, 0, 0, 0, 1, 4, 1, 96, 0, 0, 2, 7, 1, 1, 120, 1, 121, 0, 0,
  ]));
  await assert.rejects(createMorpheus({ moduleUrl, wasmModule }));
});

test("the default module is found when a bundler has renamed its files", async () => {
  // What a bundler makes of the facade: the address of the page's script, and
  // the names that it gives to the files that it finds in literal addresses.
  const directory = mkdtempSync(join(tmpdir(), "libmorpheus-wasm-bundle-"));
  const requests = [];
  const server = createServer((request, response) => {
    requests.push(request.url);
    if (request.url === "/assets/morpheus-1a2b3c.wasm") {
      response.writeHead(200, { "content-type": "application/wasm" });
      response.end(readFileSync(new URL("./morpheus.wasm", moduleUrl)));
    } else {
      response.writeHead(404).end();
    }
  });
  await new Promise((ready) => server.listen(0, "127.0.0.1", ready));
  try {
    const script = `http://127.0.0.1:${server.address().port}/assets/index-4d5e6f.js`;
    const facade = readFileSync(new URL("../index.mjs", import.meta.url), "utf8")
      .replace("./internal/version.mjs", new URL("../internal/version.mjs", import.meta.url).href)
      .replace(/new URL\(\s*"\.\/dist\/morpheus\.(\w+)",\s*import\.meta\.url,?\s*\)/g,
        (_, extension) => `new URL("/assets/morpheus-1a2b3c.${extension}", import.meta.url)`)
      .replace('import("./dist/morpheus.mjs")', `import(${JSON.stringify(moduleUrl.href)})`)
      .replaceAll("import.meta.url", JSON.stringify(script));
    const bundled = join(directory, "index.mjs");
    writeFileSync(bundled, facade);
    const { createMorpheus: createBundled } = await import(pathToFileURL(bundled).href);
    const morpheus = await createBundled();
    assert.equal(morpheus.abiVersion, ABI_VERSION);
    assert.deepEqual(requests, ["/assets/morpheus-1a2b3c.wasm"]);
  } finally {
    server.closeAllConnections();
    await new Promise((closed) => server.close(closed));
    rmSync(directory, { recursive: true, force: true });
  }
});

test("a loader without an address of its own takes a compiled module", async () => {
  const wasmModule = await WebAssembly.compile(
    readFileSync(new URL("./morpheus.wasm", moduleUrl)),
  );
  // The loader itself would look for its directory, which a data: URL lacks.
  const loader = `export { default } from ${JSON.stringify(moduleUrl.href)};`;
  const morpheus = await createMorpheus({
    moduleUrl: `data:text/javascript,${encodeURIComponent(loader)}`,
    wasmModule,
  });
  assert.equal(morpheus.abiVersion, ABI_VERSION);
});

test("mounting a missing or an occupied directory says so", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const failure = (reason) => (error) =>
    error instanceof MorpheusError && error.status === MorpheusStatus.StemlibError &&
    error.message.includes(reason);
  assert.throws(() => morpheus.mountDirectory("/nonexistent-morpheus"), failure("no such directory"));
  morpheus.mountDirectory(stemlibRoot);
  assert.throws(() => morpheus.mountDirectory(stemlibRoot), failure("already mounted"));
});

test("writeStemlib takes any iterable of entries", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const entries = new Map([["Latin/a", "a"], ["Latin/b", "b"]]);
  const given = {
    map: entries,
    iterator: entries.entries(),
    generator: (function* () { yield* entries; })(),
    array: [...entries],
    object: Object.fromEntries(entries),
  };
  for (const [name, value] of Object.entries(given)) {
    const root = morpheus.writeStemlib(value, `/${name}`);
    assert.equal(morpheus.fs.readFile(`${root}/Latin/b`, { encoding: "utf8" }), "b", name);
  }
});

test("fetchStemlib resolves a relative address against the page", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const requested = [];
  const options = {
    fetch: async (url) => {
      requested.push(String(url));
      return new Response("a");
    },
  };
  await assert.rejects(morpheus.fetchStemlib("./stemlib/", ["Latin/a"], options), TypeError);
  globalThis.location = { href: "https://example.org/app/page.html" };
  try {
    await morpheus.fetchStemlib("./stemlib", ["Latin/a"], options);
  } finally {
    delete globalThis.location;
  }
  assert.deepEqual(requested, ["https://example.org/app/stemlib/Latin/a"]);
});

test("a stemlib path cannot leave the root", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const requested = [];
  const options = {
    fetch: async (url) => {
      requested.push(String(url));
      return new Response("a");
    },
  };
  for (const path of [
    "../secret", "Latin/../../secret", "Latin\\a", "Latin/\0", "%2e%2e/secret",
    "https://example.net/a", "//example.net/a", "/a", "data:text/plain,a", "\t../secret", ".\t./secret",
  ]) {
    await assert.rejects(
      morpheus.fetchStemlib("https://example.org/stemlib", ["Latin/a", path], { ...options, concurrency: 1 }),
      /unsafe stemlib path/,
      path,
    );
  }
  assert.deepEqual([...new Set(requested)], ["https://example.org/stemlib/Latin/a"]);
  for (const path of ["../secret", "Latin/../../secret", "Latin\\a"]) {
    assert.throws(() => morpheus.writeStemlib([[path, "a"]]), /unsafe stemlib path/, path);
  }
  assert.throws(() => morpheus.fs.readFile("/secret"));
  // The names that the data have.
  await morpheus.fetchStemlib(new URL("https://example.org/stemlib/"), ["Greek/endtables/out/a_hs.out"], options);
  assert.equal(requested.at(-1), "https://example.org/stemlib/Greek/endtables/out/a_hs.out");
  // Those that `find .` gives, and an address with a query of its own.
  await morpheus.fetchStemlib("https://example.org/stemlib?v=1#top", ["./Latin/b"], options);
  assert.equal(requested.at(-1), "https://example.org/stemlib/Latin/b");
  assert.equal(morpheus.fs.readFile("/stemlib/Latin/b", { encoding: "utf8" }), "a");
  // A scheme without an origin, as an application has for its own pages.
  for (const path of ["app://evil/s/a", "//evil/s/a"]) {
    await assert.rejects(morpheus.fetchStemlib("app://local/s", [path], options), /unsafe stemlib path/, path);
  }
});

test("generate() refuses a filter that is not a number", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const context = morpheus.open({
    stemlib: morpheus.mountDirectory(stemlibRoot),
    language: MorpheusLanguage.Greek,
  });
  try {
    for (const tense of ["present", Number.NaN, 1.5, -1]) {
      assert.throws(() => context.generate("lu/w", { tense }), /^TypeError: tense must be/);
    }
  } finally {
    context.close();
  }
});

test("a precompiled WebAssembly.Module is instantiated without fetching", async () => {
  const wasmModule = await WebAssembly.compile(
    readFileSync(new URL("./morpheus.wasm", moduleUrl)),
  );
  const { default: factory } = await import(moduleUrl.href);
  const morpheus = await createMorpheus({
    factory,
    wasmModule,
    moduleOptions: {
      locateFile: () => {
        throw new Error("the loader must not look for morpheus.wasm");
      },
    },
  });
  assert.equal(morpheus.abiVersion, ABI_VERSION);
  const root = morpheus.mountDirectory(stemlibRoot);
  const context = morpheus.open({ stemlib: root, language: MorpheusLanguage.Latin });
  try {
    assert.equal(context.analyze("lupus")[0].lemma, "lupus#1");
  } finally {
    context.close();
  }
});

test("a module whose import names a registry rewrote still instantiates", async () => {
  // JSR rewrites .wasm import module names into relative specifiers
  // ("./env"); the facade must map them back onto the loader's imports.
  const directory = mkdtempSync(join(tmpdir(), "libmorpheus-wasm-imports-"));
  try {
    const rewritten = join(directory, "morpheus.wasm");
    execFileSync("python3", [
      "-I",
      new URL("./rewrite-wasm-imports.py", import.meta.url).pathname,
      new URL("./morpheus.wasm", moduleUrl).pathname,
      rewritten,
    ]);
    const wasmModule = await WebAssembly.compile(readFileSync(rewritten));
    assert.deepEqual(
      [...new Set(WebAssembly.Module.imports(wasmModule).map((entry) => entry.module))],
      ["./env", "./wasi_snapshot_preview1"],
    );
    const { default: factory } = await import(moduleUrl.href);
    const morpheus = await createMorpheus({ factory, wasmModule });
    const root = morpheus.mountDirectory(stemlibRoot);
    const context = morpheus.open({ stemlib: root, language: MorpheusLanguage.Latin });
    try {
      assert.equal(context.analyze("amavimus")[0].lemma, "amo");
    } finally {
      context.close();
    }
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

test("Latin analysis over a mounted host directory", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const root = morpheus.mountDirectory(stemlibRoot);
  const context = morpheus.open({ stemlib: root, language: MorpheusLanguage.Latin });
  try {
    const analyses = context.analyze("amavimus");
    assert.equal(analyses.length, 1);
    assert.equal(analyses[0].lemma, "amo");
    assert.equal(analyses[0].structSize, 852);
    assert.equal(analyses[0].truncatedFields, 0);
    assert.ok(analyses[0].morphFlags instanceof Uint8Array);

    const none = context.analyze("xyzzyq");
    assert.deepEqual(none, []);

    const compat = context.analyzeCompat(
      "lupus",
      MorpheusCompatFlag.PerseusFormat | MorpheusCompatFlag.StrictCase,
    );
    assert.equal(compat.analysisCount, 1);
    assert.match(compat.text, /lupus/);
    for (const flags of [2 ** 32, Number.NaN, 1.5, "x"]) {
      assert.throws(() => context.analyzeCompat("lupus", flags), /^RangeError: flags must be/);
    }
  } finally {
    context.close();
  }
  assert.equal(context.closed, true);
  assert.throws(() => context.analyze("lupus"), MorpheusError);
});

test("Greek analysis with option object and dialect filter", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const root = morpheus.mountDirectory(stemlibRoot);
  const context = morpheus.open({ stemlib: root, language: MorpheusLanguage.Greek });
  try {
    const strict = context.analyze("e)/dwken", { strictCase: true });
    assert.equal(strict.length, 1);
    assert.equal(strict[0].lemma, "di/dwmi");
    const viaMask = context.analyze("e)/dwken", MorpheusAnalysisOption.StrictCase);
    assert.deepEqual(viaMask, strict);
    // The module would take them for 0, or for every option.
    for (const options of [1n << 64n, -1n, -1]) {
      assert.throws(() => context.analyze("e)/dwken", options), /^RangeError: analyze options exceed uint64/);
    }
    for (const options of [Number.NaN, 1.5]) {
      assert.throws(() => context.analyze("e)/dwken", options), RangeError);
    }
    const attic = context.analyze("lo/gos", { dialects: ["Attic"] });
    assert.equal(attic.length >= 1, true);
    assert.equal(attic[0].lemma, "lo/gos");
  } finally {
    context.close();
  }
});

test("a capitalized word is also read in lowercase unless strictCase is set", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const root = morpheus.mountDirectory(stemlibRoot);
  const greek = morpheus.open({ stemlib: root, language: MorpheusLanguage.Greek });
  const latin = morpheus.open({ stemlib: root, language: MorpheusLanguage.Latin });
  try {
    for (const [context, word, lemma] of [[greek, "*lo/gos", "lo/gos"], [latin, "Rosa", "rosa"]]) {
      const byDefault = context.analyze(word);
      assert.ok(byDefault.some((analysis) => analysis.lemma === lemma), word);
      assert.deepEqual(context.analyze(word, 0n), byDefault, word);
      assert.deepEqual(context.analyze(word, {}), byDefault, word);
      assert.deepEqual(context.analyze(word, { strictCase: false }), byDefault, word);
      const strict = context.analyze(word, { strictCase: true });
      assert.ok(!strict.some((analysis) => analysis.lemma === lemma), word);
      assert.deepEqual(context.analyze(word, MorpheusAnalysisOption.StrictCase), strict, word);
    }
  } finally {
    greek.close();
    latin.close();
  }
});

test("in-memory stemlib written from host bytes", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const latinDirectory = join(stemlibRoot, "Latin");
  const entries = listFiles(latinDirectory)
    .filter((path) =>
      /\/(rule_files|steminds|endtables\/(indices|out)|derivs\/indices)\//.test(path) ||
      /\/stemsrc\/vbs\.cmp\.ml$/.test(path)
    )
    .map((path) => [`Latin/${relative(latinDirectory, path)}`, readFileSync(path)]);
  const root = morpheus.writeStemlib(entries, "/memory-stemlib");
  for (const required of Morpheus.requiredFiles(MorpheusLanguage.Latin)) {
    assert.equal(morpheus.fs.analyzePath(`${root}/${required}`).exists, true, required);
  }
  const context = morpheus.open({ stemlib: root, language: MorpheusLanguage.Latin });
  try {
    // The participle of rodo and the noun; the former is a fourth-
    // principal-part stem, which the module once dropped (issue #37).
    assert.deepEqual(context.analyze("rosarum").map((analysis) => analysis.lemma).sort(), ["rodo", "rosa"]);
    assert.deepEqual(context.analyze("amatus").map((analysis) => analysis.lemma), ["amo"]);
  } finally {
    context.close();
  }
});

test("in-memory and mounted stemlibs give identical analyses", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const latinDirectory = join(stemlibRoot, "Latin");
  const entries = listFiles(latinDirectory)
    .filter((path) =>
      /\/(rule_files|steminds|endtables\/(indices|out)|derivs\/indices)\//.test(path) ||
      /\/stemsrc\/vbs\.cmp\.ml$/.test(path)
    )
    .map((path) => [`Latin/${relative(latinDirectory, path)}`, readFileSync(path)]);
  const memory = morpheus.open({
    stemlib: morpheus.writeStemlib(entries, "/identical-memory"),
    language: MorpheusLanguage.Latin,
  });
  const mounted = morpheus.open({
    stemlib: morpheus.mountDirectory(stemlibRoot, "/identical-host"),
    language: MorpheusLanguage.Latin,
  });
  try {
    for (const word of ["rosarum", "amaverint", "ferre", "quibus", "dum"]) {
      assert.deepEqual(memory.analyze(word), mounted.analyze(word), word);
    }
  } finally {
    memory.close();
    mounted.close();
  }
});

test("writeStemlib adopts the caller's bytes and never writes into them", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const plain = new Uint8Array([104, 101, 108, 108, 111]);
  const buffer = Buffer.from("hello");
  const shared = new Uint8Array(new ArrayBuffer(5));
  shared.set(plain);
  morpheus.writeStemlib(
    [["a/plain", plain], ["a/buffer", buffer], ["a/shared", shared.buffer]],
    "/adopted",
  );
  // The file system holds the arrays themselves, whatever their type.
  plain[0] = 72;
  buffer[0] = 72;
  shared[0] = 72;
  for (const name of ["plain", "buffer", "shared"]) {
    assert.equal(Buffer.from(morpheus.fs.readFile(`/adopted/a/${name}`)).toString(), "Hello", name);
  }
  // A later write to the same path replaces the contents; the adopted array
  // is released untouched, even when the new contents are shorter.
  morpheus.writeStemlib({ "a/plain": "yo" }, "/adopted");
  assert.equal(Buffer.from(morpheus.fs.readFile("/adopted/a/plain")).toString(), "yo");
  assert.equal(Buffer.from(plain).toString(), "Hello");
});

test("opening an incomplete stemlib reports MORPHEUS_STEMLIB_ERROR", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  morpheus.writeStemlib({ "Latin/rule_files/stemtypes.table": "x" }, "/partial");
  assert.throws(
    () => morpheus.open({ stemlib: "/partial", language: MorpheusLanguage.Latin }),
    (error) =>
      error instanceof MorpheusError &&
      error.status === MorpheusStatus.StemlibError &&
      error.message.startsWith("opening /partial for Latin failed: "),
  );
});

test("independent contexts in one module do not interfere", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const root = morpheus.mountDirectory(stemlibRoot);
  const greek = morpheus.open({ stemlib: root, language: MorpheusLanguage.Greek });
  const latin = morpheus.open({ stemlib: root, language: MorpheusLanguage.Latin });
  try {
    for (let round = 0; round < 3; round++) {
      assert.equal(greek.analyze("lo/gos")[0].lemma, "lo/gos");
      assert.equal(latin.analyze("lupus")[0].lemma, "lupus#1");
    }
  } finally {
    morpheus.closeAll();
  }
  assert.equal(greek.closed && latin.closed, true);
});

test(
  "Latin generation from a prepared Latin/gener.index",
  { skip: latinGenerationRoot ? false : "MORPHEUS_LATIN_GENER_STEMLIB is not set" },
  async () => {
    const morpheus = await createMorpheus({ moduleUrl });
    const root = morpheus.mountDirectory(latinGenerationRoot);
    const context = morpheus.open({ stemlib: root, language: MorpheusLanguage.Latin });
    const letters = (form) => form.surface.replaceAll(/[-_^+]/g, "");
    try {
      const forms = context.generate("dico");
      assert.deepEqual([...new Set(forms.map((form) => form.lemma))].sort(), ["dico#1", "dico#2"]);
      for (const form of ["dicit", "dicat", "dixit", "dicavit"]) {
        assert.equal(forms.some((item) => letters(item) === form), true, form);
      }
      assert.equal(context.generate("affero").some((item) => letters(item) === "adfert"), true);
      assert.equal(
        context.generate("affero", { excludePreverbVariants: true }).some((item) => letters(item) === "adfert"),
        false,
      );
      assert.equal(context.generate("missing").length, 0);
    } finally {
      context.close();
    }
  },
);

test(
  "Greek generation from a prepared gener.index",
  { skip: generationRoot ? false : "MORPHEUS_GENER_STEMLIB is not set" },
  async () => {
    const morpheus = await createMorpheus({ moduleUrl });
    const root = morpheus.mountDirectory(generationRoot);
    const context = morpheus.open({ stemlib: root, language: MorpheusLanguage.Greek });
    try {
      const forms = context.generate("lo/gos", { excludeDuals: true });
      assert.equal(forms.length > 0, true);
      assert.equal(forms.every((form) => form.lemma === "lo/gos"), true);
      assert.equal(forms.some((form) => form.surface === "lo/gos"), true);
      assert.equal(forms.skippedRecords, 0);
      // The public generation fixture's "partial" lemma has one record the
      // engine cannot generate: it is skipped and counted.
      const partial = context.generate("partial");
      assert.equal(partial.length, 18);
      assert.equal(partial.skippedRecords, 1);
      assert.deepEqual(Object.keys(partial), Object.keys([...partial]));
      assert.equal(context.generate("missing").skippedRecords, 0);
      // A compound's preverb variants (here the apocope, flag 4) can be left
      // out.
      const apocope = (form) => (form.morphFlags[0] & (1 << 4)) !== 0;
      const all = context.generate("katalu/w");
      const plain = context.generate("katalu/w", { excludePreverbVariants: true });
      assert.equal(all.some(apocope), true);
      assert.equal(plain.some(apocope), false);
      assert.equal(plain.length > 0 && plain.length < all.length, true);
      // An exhaustive request adds the doubled consonant (flag 14).
      const doubled = (form) => (form.morphFlags[1] & (1 << 6)) !== 0;
      assert.equal(all.some(doubled), false);
      assert.equal(
        context.generate("katalu/w", { exhaustive: true }).some(doubled),
        true,
      );
    } finally {
      context.close();
    }
  },
);

test("scans a verse with the numeric codes of the ABI", async () => {
  const morpheus = await createMorpheus({ moduleUrl });
  const latin = morpheus.open({
    stemlib: morpheus.mountDirectory(stemlibRoot),
    language: MorpheusLanguage.Latin,
  });
  try {
    const verse = "Arma virumque cano, Troiae qui primus ab oris";
    const scansions = latin.scan(verse, { meter: MorpheusMeter.Hexameter, resultLimit: 2 });
    assert.equal(scansions.length, 2);
    assert.equal(scansions[0].meter, MorpheusMeter.Hexameter);
    assert.equal(scansions[0].pattern, "-uu-uu-----uu-x");
    assert.ok(scansions[0].penalty < scansions[1].penalty);
    const [first] = scansions[0].syllables;
    assert.equal(first.text, "A");
    assert.equal(first.weight, MorpheusWeight.Heavy);
    assert.equal(first.flags & MorpheusSyllableFlag.Closed, MorpheusSyllableFlag.Closed);
    const [prose] = latin.scan("Gallia est omnis divisa in partes tres");
    assert.equal(prose.meter, MorpheusMeter.None);
    assert.ok(prose.syllables.some((syllable) =>
      syllable.flags & MorpheusSyllableFlag.Prodelision));
    assert.throws(() => latin.scan("arma", { resultLimit: 17 }), RangeError);
    assert.throws(() => latin.scan("arma", { meter: "hexameter" }), TypeError);
    assert.throws(() => latin.scan("\u00e2rma"), (error) =>
      error instanceof MorpheusError && error.status === MorpheusStatus.InvalidArgument);
  } finally {
    latin.close();
  }
});
