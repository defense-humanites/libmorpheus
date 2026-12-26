// SPDX-License-Identifier: AGPL-3.0-or-later

import assert from "node:assert/strict";
import test from "node:test";

import {
  MorpheusAnalysisOption,
  MorpheusDialect,
  MorpheusError,
  MorpheusLanguage,
  MorpheusLibrary,
  MorpheusMeter,
  MorpheusNumber,
  MorpheusOption,
  hasMorpheusMorphFlag,
} from "../index.js";

const nativeLibrary = process.env.MORPHEUS_LIBRARY;
const stemlib = process.env.MORPHEUS_STEMLIB;

test("the former name of the analysis options is kept", () => {
  assert.equal(MorpheusOption, MorpheusAnalysisOption);
});

test("analyzes Greek and preserves multiple semantic records", async () => {
  assert.ok(nativeLibrary);
  assert.ok(stemlib);
  const library = new MorpheusLibrary(nativeLibrary);
  const context = library.createContext(stemlib, MorpheusLanguage.Greek);
  try {
    const analyses = await context.analyze(
      "bi/ou",
      MorpheusAnalysisOption.StrictCase,
    );
    assert.equal(analyses.length, 4);
    assert.ok(analyses.every((analysis) => analysis.lemma.length > 0));
    assert.ok(analyses.some((analysis) => analysis.partOfSpeech === "noun"));
  } finally {
    await context.close();
    library.close();
  }
});

test("a second close waits for the queued work like the first", async () => {
  const library = new MorpheusLibrary(nativeLibrary);
  const context = library.createContext(stemlib, MorpheusLanguage.Latin);
  const analyses = context.analyze("rosarum");
  context.close();
  await context.close();
  library.close();
  assert.ok((await analyses).length > 0);
  await context.close();
});

test("createContext() refuses a language that is not a number", () => {
  const library = new MorpheusLibrary(nativeLibrary);
  for (const [language, given] of [[Number.NaN, "NaN"], [1.9, "1.9"], [-1, "-1"], [2 ** 32, "4294967296"], ["1", '"1"'], [undefined, "undefined"]]) {
    assert.throws(() => library.createContext(stemlib, language), {
      name: "TypeError",
      message: `language must be one of MorpheusLanguage, not ${given}`,
    });
  }
  // One that no release has is for the library to refuse.
  assert.throws(() => library.createContext(stemlib, 99), { name: "MorpheusError" });
  library.close();
});

test("generate() refuses a filter that is not a number", async () => {
  const library = new MorpheusLibrary(nativeLibrary);
  const context = library.createContext(stemlib, MorpheusLanguage.Greek);
  try {
    for (const [tense, given] of [["present", '"present"'], [Number.NaN, "NaN"], [1.5, "1.5"], [-1, "-1"], [1n, "1"]]) {
      assert.throws(() => context.generate("lu/w", { tense }), {
        name: "TypeError",
        message: `tense must be one of its numeric values, not ${given}`,
      });
    }
  } finally {
    await context.close();
    library.close();
  }
});

test("leaves out a compound's preverb variants on request", async () => {
  const library = new MorpheusLibrary(nativeLibrary);
  const context = library.createContext(stemlib, MorpheusLanguage.Greek);
  try {
    const apocope = (form) => form.morphFlags.includes("apocope");
    const all = await context.generate("katalu/w");
    const plain = await context.generate("katalu/w", { excludePreverbVariants: true });
    assert.ok(all.some(apocope));
    assert.ok(!plain.some(apocope));
    assert.ok(plain.length > 0 && plain.length < all.length);
    const doubled = (form) => form.morphFlags.includes("doubled-consonant");
    const everything = await context.generate("katalu/w", { exhaustive: true });
    assert.ok(everything.some(doubled) && !all.some(doubled));
  } finally {
    await context.close();
    library.close();
  }
});

test("reports skipped generation records without changing the array", async () => {
  const library = new MorpheusLibrary(nativeLibrary);
  const context = library.createContext(stemlib, MorpheusLanguage.Greek);
  try {
    const complete = await context.generate("lo/gos");
    assert.equal(complete.skippedRecords, 0);
    // The fixture's "partial" lemma has one record the engine cannot generate.
    const partial = await context.generate("partial");
    assert.equal(partial.length, 18);
    assert.equal(partial.skippedRecords, 1);
    assert.equal((await context.generateRaw("partial")).skippedRecords, 1);
    assert.equal(
      (await context.generate("partial", { number: MorpheusNumber.Dual })).skippedRecords,
      1,
    );
    const missing = await context.generate("missing");
    assert.equal(missing.length, 0);
    assert.equal(missing.skippedRecords, 0);
    assert.ok(Array.isArray(partial));
    assert.deepEqual(Object.keys(partial), Object.keys([...partial]));
    assert.throws(() => { "use strict"; partial.skippedRecords = 5; }, TypeError);
  } finally {
    await context.close();
    library.close();
  }
});

test("serializes calls and preserves experimental dual generation", async () => {
  const library = new MorpheusLibrary(nativeLibrary);
  const context = library.createContext(stemlib, MorpheusLanguage.Greek);
  try {
    const [analysis, generations] = await Promise.all([
      context.analyze("du/o", MorpheusAnalysisOption.StrictCase),
      context.generate("lo/gos"),
    ]);
    assert.ok(analysis.length > 0);
    assert.equal(generations.length, 18);
    assert.equal(
      generations.filter((item) => item.grammaticalNumber === "dual").length,
      3,
    );
    assert.equal(
      (await context.generate("lo/gos", {
        number: MorpheusNumber.Dual,
      })).length,
      3,
    );
    assert.equal(
      (await context.generate("multiple", {
        dialect: MorpheusDialect.Attic,
        resultLimit: 1,
      }))[0].surface,
      "prw=ton",
    );
  } finally {
    await context.close();
    library.close();
  }
});

test("shares frozen name arrays between records and keeps raw records raw", async () => {
  const library = new MorpheusLibrary(nativeLibrary);
  const context = library.createContext(stemlib, MorpheusLanguage.Greek);
  try {
    const generations = await context.generate("lo/gos");
    const arrayFields = [
      "dialects", "geographicRegions", "genders", "grammaticalCases",
      "voices", "morphFlags", "truncatedFields",
    ];
    for (const generation of generations) {
      for (const field of arrayFields) {
        assert.ok(Array.isArray(generation[field]), field);
        assert.ok(Object.isFrozen(generation[field]), field);
      }
      assert.throws(() => generation.genders.push("neuter"), TypeError);
    }
    // Records with the same codes share one array; a copy is mutable.
    const singular = generations.filter((item) => item.grammaticalNumber === "singular");
    assert.ok(singular.length > 1);
    assert.equal(singular[0].genders, singular[1].genders);
    const copy = [...singular[0].genders];
    copy.push("neuter");
    assert.notDeepEqual(copy, singular[0].genders);
    // The named and raw views agree on the morph flags.
    const analyses = await context.analyze("bi/ou", MorpheusAnalysisOption.StrictCase);
    const raw = await context.analyzeRaw("bi/ou", MorpheusAnalysisOption.StrictCase);
    assert.equal(analyses.length, raw.length);
    for (let index = 0; index < raw.length; index++) {
      assert.ok(Object.isFrozen(analyses[index].morphFlags));
      for (const name of analyses[index].morphFlags) {
        assert.ok(hasMorpheusMorphFlag(raw[index], name), name);
      }
    }
  } finally {
    await context.close();
    library.close();
  }
});

test("analyzes Latin without collapsing interpretations", async () => {
  const library = new MorpheusLibrary(nativeLibrary);
  const context = library.createContext(stemlib, MorpheusLanguage.Latin);
  try {
    const analyses = await context.analyze("est");
    assert.ok(analyses.length >= 2);
    assert.ok(analyses.some((analysis) => analysis.lemma === "sum#1"));
  } finally {
    await context.close();
    library.close();
  }
});

test("decodes raw records from the addon's packed buffer", async () => {
  const library = new MorpheusLibrary(nativeLibrary);
  const context = library.createContext(stemlib, MorpheusLanguage.Greek);
  try {
    const records = await context.analyzeRaw("bi/ou", MorpheusAnalysisOption.StrictCase);
    assert.equal(records.length, 4);
    for (const record of records) {
      // struct_size is written by the library: the C ABI's record size, which
      // is also the stride the decoder was given.
      assert.equal(record.structSize, 852);
      assert.equal(record.raw, "bi/ou");
      assert.equal(typeof record.lemma, "string");
      assert.ok(record.lemma.length > 0 && record.lemma.length < 64);
      assert.equal(record.morphFlags.constructor, Uint8Array);
      assert.equal(record.morphFlags.length, 11);
      assert.equal(record.truncatedFields, 0);
      assert.ok(Number.isInteger(record.partOfSpeech));
    }
    // Each record owns its morph flags: one record's copy is independent of
    // the others' and of the buffer they were decoded from.
    records[0].morphFlags[0] ^= 0xff;
    const again = await context.analyzeRaw("bi/ou", MorpheusAnalysisOption.StrictCase);
    assert.deepEqual(again[0].morphFlags, (await context.analyzeRaw("bi/ou", MorpheusAnalysisOption.StrictCase))[0].morphFlags);
    assert.notDeepEqual(records[0].morphFlags, again[0].morphFlags);
    const empty = await context.analyzeRaw("zzzzzz", MorpheusAnalysisOption.StrictCase);
    assert.deepEqual(empty, []);
  } finally {
    await context.close();
    library.close();
  }
});

test("names the stemlib and the language a context fails to open", () => {
  assert.ok(nativeLibrary);
  const library = new MorpheusLibrary(nativeLibrary);
  try {
    assert.throws(
      () => library.createContext("/nonexistent-morpheus-stemlib", MorpheusLanguage.Latin),
      (error) =>
        error instanceof MorpheusError &&
        error.status === 8 &&
        /^opening \/nonexistent-morpheus-stemlib for Latin failed: /.test(error.message),
    );
  } finally {
    library.close();
  }
});

test("scans a verse and names its syllables", async () => {
  const library = new MorpheusLibrary(nativeLibrary);
  const latin = library.createContext(stemlib, MorpheusLanguage.Latin);
  try {
    const verse = "Arma virumque cano, Troiae qui primus ab oris";
    const scansions = await latin.scan(verse, {
      meter: MorpheusMeter.Hexameter,
      resultLimit: 2,
    });
    assert.equal(scansions.length, 2);
    assert.equal(scansions[0].meter, "hexameter");
    assert.equal(scansions[0].pattern, "-uu-uu-----uu-x");
    assert.ok(scansions[0].penalty < scansions[1].penalty);
    assert.equal(scansions[0].wordCount, 8);
    const [first] = scansions[0].syllables;
    assert.deepEqual(
      [first.word, first.offset, first.length, first.text, first.foot],
      [0, 0, 1, "A", 1],
    );
    assert.equal(first.weight, "heavy");
    assert.deepEqual(first.flags, ["closed"]);
    assert.ok(Object.isFrozen(scansions[0].syllables));
    const last = scansions[0].syllables.at(-1);
    assert.ok(last.flags.includes("verse-end"));

    const [prose] = await latin.scan("Gallia est omnis divisa in partes tres");
    assert.equal(prose.meter, null);
    assert.equal(prose.penalty, 0);
    const elided = prose.syllables.find((syllable) => syllable.weight === "none");
    assert.deepEqual(elided.flags, ["elided", "prodelision"]);
  } finally {
    await latin.close();
    library.close();
  }
});

test("scan() checks its options and its text", async () => {
  const library = new MorpheusLibrary(nativeLibrary);
  const greek = library.createContext(stemlib, MorpheusLanguage.Greek);
  try {
    for (const resultLimit of [-1, 17, 1.5]) {
      assert.throws(() => greek.scan("mh=nin", { resultLimit }), RangeError);
    }
    assert.throws(() => greek.scan("mh=nin", { meter: "hexameter" }), {
      name: "TypeError",
      message: 'meter must be one of MorpheusMeter, not "hexameter"',
    });
    await assert.rejects(greek.scan("\u03bc\u1fc6\u03bd\u03b9\u03bd"), (error) =>
      error instanceof MorpheusError && error.status === 1);
    assert.deepEqual(await greek.scan("bbb"), []);
  } finally {
    await greek.close();
    library.close();
  }
});
