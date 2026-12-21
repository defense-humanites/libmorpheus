// SPDX-License-Identifier: AGPL-3.0-or-later
//
// Names of the codes, against the C header and the Python binding. They need
// no module: names.mjs imports nothing.

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

import * as names from "../names.mjs";

const read = (path) => readFileSync(new URL(`../../../../${path}`, import.meta.url), "utf8");
const header = read("include/morpheus/morpheus.h").replace(/\\\n/g, " ");

/** The constants of a prefix in the header, as [key, value]. */
function constants(prefix) {
  const pattern = new RegExp(
    `^(?:#define|\\s+) ?MORPHEUS_${prefix}_(\\w+)(?:=| )\\(?(?:UINT32_C\\()?(\\d+)\\)?(?: << (\\d+)\\)?)?[u,]?,?$`,
    "gm",
  );
  return new Map([...header.matchAll(pattern)]
    .map(([, key, value, shift = 0]) => [key, Number(value) << Number(shift)]));
}
const pascal = (key) => key.toLowerCase().replace(/(?:^|_)([a-z])/g, (_, letter) => letter.toUpperCase());

const record = (traits) => ({
  structSize: 852, partOfSpeech: 0, dialect: 0, geographicRegion: 0, person: 0,
  number: 0, gender: 0, grammaticalCase: 0, tense: 0, mood: 0, voice: 0,
  degree: 0, raw: "", workword: "", lemma: "", preverb: "", augment: "",
  stem: "", suffix: "", ending: "", crasis: "", dictionaryForm: "",
  englishForm: "", rawPreverb: "", domains: "",
  morphFlags: new Uint8Array(11), truncatedFields: 0, ...traits,
});

test("the constants are those of the C header", () => {
  for (const [object, prefix] of [
    ["MorpheusPartOfSpeech", "PART_OF_SPEECH"], ["MorpheusPerson", "PERSON"],
    ["MorpheusNumber", "NUMBER"], ["MorpheusGender", "GENDER"],
    ["MorpheusCase", "CASE"], ["MorpheusTense", "TENSE"],
    ["MorpheusMood", "MOOD"], ["MorpheusDegree", "DEGREE"],
    ["MorpheusGeographicRegion", "REGION"], ["MorpheusTruncatedField", "TRUNCATED"],
  ]) {
    const declared = constants(prefix);
    assert.ok(declared.size >= 3, `${prefix}: ${declared.size} constants read`);
    for (const [key, value] of declared) {
      assert.equal(names[object][pascal(key)], value, `${object}.${pascal(key)}`);
    }
    const none = Object.values(names[object]).filter((value) => value === 0).length;
    assert.ok(Object.keys(names[object]).length - declared.size <= none, object);
  }
});

test("every flag has the name of the Python binding", () => {
  const listed = [...read("bindings/python/src/libmorpheus/_types.py")
    .match(/MORPH_FLAG_NAMES = \(([\s\S]*?)\n\)/)[1].matchAll(/"([\w-]+)"/g)]
    .map(([, name]) => name);
  assert.equal(listed.length, 85);
  listed.forEach((name, index) => {
    const morphFlags = new Uint8Array(11);
    morphFlags[index >> 3] = 1 << (index & 7);
    const analysis = record({ morphFlags });
    assert.deepEqual(names.nameMorpheusAnalysis(analysis).morphFlags, [name]);
    assert.equal(names.hasMorpheusMorphFlag(analysis, name), true);
    assert.equal(names.hasMorpheusMorphFlag(analysis, index), true);
    assert.equal(names.hasMorpheusMorphFlag(record({}), name), false);
  });
  assert.equal(new Set(Object.values(names.MorpheusMorphFlag)).size, 85);
});

test("an analysis takes names, and keeps its texts", () => {
  const named = names.nameMorpheusAnalysis(record({
    partOfSpeech: 5, number: 3, gender: 12, grammaticalCase: 8, voice: 6,
    dialect: 72 | 16, lemma: "o(", truncatedFields: 4,
  }));
  assert.equal(named.partOfSpeech, "article");
  assert.equal(named.grammaticalNumber, "plural");
  assert.deepEqual(named.genders, ["masculine", "neuter"]);
  assert.deepEqual(named.grammaticalCases, ["genitive"]);
  assert.deepEqual(named.voices, ["medio-passive"]);
  assert.deepEqual(named.dialects, ["ionic", "epic"]);
  assert.equal(named.tense, null);
  assert.equal(named.lemma, "o(");
  assert.deepEqual(named.truncatedFields, ["lemma"]);
  // The codes are gone: a record has names, or codes, but not both.
  assert.equal("number" in named, false);
  assert.equal("structSize" in named, false);
  assert.deepEqual(names.nameMorpheusAnalysis(record({ voice: 5 })).voices, ["deponent"]);
  assert.equal(names.nameMorpheusAnalysis(record({ tense: 99 })).tense, null);
});

test("a generated form and a scansion take names", () => {
  const { structSize, partOfSpeech, dialect, geographicRegion, person, number,
    gender, grammaticalCase, tense, mood, voice, degree, lemma, morphFlags } = record({});
  const form = names.nameMorpheusGeneration({
    structSize, partOfSpeech, dialect, geographicRegion, person, number, gender,
    grammaticalCase, tense, mood, voice, degree, lemma, morphFlags,
    surface: "lo/gw", truncatedFields: 2,
  });
  assert.equal(form.surface, "lo/gw");
  assert.deepEqual(form.truncatedFields, ["surface"]);
  const scansion = names.nameMorpheusScansion({
    meter: 1, penalty: 60, wordCount: 1, pattern: "-",
    syllables: [{ word: 0, wordOffset: 0, wordLength: 4, offset: 0, length: 1,
      text: "A", quantity: 1, evidence: 4, weight: 2, foot: 1, flags: 32 | 512 }],
  });
  assert.equal(scansion.meter, "hexameter");
  const [syllable] = scansion.syllables;
  assert.deepEqual(
    [syllable.quantity, syllable.evidence, syllable.weight, syllable.flags],
    ["short", "marked", "heavy", ["closed", "verse-end"]],
  );
  assert.equal(names.nameMorpheusScansion({ ...scansion, meter: 0, syllables: [] }).meter, null);
});
