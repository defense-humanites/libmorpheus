// SPDX-License-Identifier: AGPL-3.0-or-later
//
// The corrections applied to the analysis data of a dataset when it is
// acquired (docs/analysis-data-corrections.md). They are rules: the files that
// they need are read from the verified archive, and the digests of the files
// that they write are pinned in data-manifest.js. The Python package applies
// the same rules (_corrections.py), checked against the same digests.

/**
 * The inflection classes that Greek records use and that `stemtypes.table`
 * does not declare, with their number and declension. The numbers are those
 * that Alpheios gave them in August 2026.
 */
const CLASSES = {
  as_a: ["05", "noun1"],
  hs_h: ["076", "noun1"],
  aCs_a: ["077", "noun1"],
  i_iou: ["06", "noun2"],
  wCs_w: ["076", "noun3"],
  wn_nos_irr: ["077", "noun3"],
};
const NAMES = Object.keys(CLASSES);

// Fields of a compiled ending record.
const TABLE_MAGIC = 44440001;
const DECLENSIONS = { noun1: 0o10100, noun2: 0o10200, noun3: 0o10400 };
const NUMBERS = { sg: 1, dual: 2, pl: 4 };
const CASES = { nom: 1, gen: 2, dat: 4, acc: 8, voc: 16 };
const GENDERS = { masc: 1, fem: 2, neut: 4 };
const DIALECTS = { attic: 0o2, ionic: 0o10, aeolic: 0o20, epic: 0o2100 };
// Bits of its morphology flags.
const R_E_I_ALPHA = 1 << 17;
const NU_MOVABLE = 1 << 27;
const POETIC = 1 << 30;

const decode = (bytes) => Buffer.from(bytes).toString("latin1");
const encode = (text) => Buffer.from(text, "latin1");
const compare = (left, right) => (left < right ? -1 : left === right ? 0 : 1);
const words = (line) => line.split(/\s+/).filter(Boolean);
const matchesOf = (keys, table) =>
  keys.flatMap((key) => key.split("/")).reduce((bits, key) => bits | (Object.hasOwn(table, key) ? table[key] : 0), 0);

/** Order of the ending tables and indices: no accents, iota subscript as iota. */
const collationKey = (ending) => ending.replace(/[/\\=]/g, "").replaceAll("|", "i");

function read(files, path) {
  const content = files.get(path);
  if (content === undefined) throw new Error(`correction source is missing: ${path}`);
  return decode(content);
}

/** The lines of an ending source, split into words, without the comments. */
const sourceLines = (text) => text.split("\n").map((line) => words(line.split("#")[0])).filter((line) => line.length > 0);

/** Writes the recessive accent on `ending`, unless it falls on the stem. */
function accentuate(ending) {
  if (/[/\\=]/.test(ending)) return ending;
  const vowels = [...ending.matchAll(/(?:[aeou]i(?!\+)|[aeoh]u|[aehiouw])/g)];
  if (vowels.length === 0) return ending;
  const last = vowels.at(-1);
  const rest = ending.slice(last.index + last[0].length);
  const isShortDiphthong = /^[ao]i$/.test(last[0]) && rest === "";
  const isLong = (last[0].length > 1 && !isShortDiphthong) || /[hw]/.test(last[0]) || /^[_|]/.test(rest);
  const accented = vowels.at(isLong ? -2 : -3);
  if (accented === undefined) return ending;
  const at = accented.index + accented[0].length;
  return `${ending.slice(0, at)}/${ending.slice(at)}`;
}

/** The endings of a class with their keys; `stem@table` takes those of a basic table. */
function readEndings(name, sources) {
  const endings = [];
  for (const [head, ...line] of sourceLines(read(sources, `endtables/source/${name}.end`))) {
    const keys = line.filter((key) => key !== name);
    const at = head.indexOf("@");
    if (at === -1) {
      endings.push([head, keys]);
      continue;
    }
    const stem = head.slice(0, at);
    for (const [ending, ...basicKeys] of sourceLines(read(sources, `endtables/basics/${head.slice(at + 1)}.end`))) {
      const joined = stem.endsWith("n") && ending.startsWith("s") ? stem.slice(0, -1) : stem;
      endings.push([joined + ending, [...basicKeys, ...keys]]);
    }
  }
  return endings;
}

/** The records of an ending table, in its order. */
function endingRecords(name, sources) {
  const records = [];
  for (const [source, keys] of readEndings(name, sources)) {
    const ending = accentuate(source);
    const form = (matchesOf(keys, NUMBERS) << 14) | (matchesOf(keys, CASES) << 17) | (matchesOf(keys, GENDERS) << 25);
    const dialect = matchesOf(keys, DIALECTS);
    const flags = keys.includes("poetic") ? POETIC : 0;
    records.push({ ending, form, dialect, flags });
    if (keys.includes("dat") && keys.includes("pl") && source.endsWith("si")) {
      records.push({ ending: `${ending}n`, form, dialect, flags: flags | NU_MOVABLE });
    }
    // First declension: Attic alpha for eta after epsilon, iota, or rho.
    if (CLASSES[name][1] === "noun1" && /^h[^/=]*$/.test(source)) {
      records.push({ ending: `a_${source.slice(1)}`, form, dialect: DIALECTS.attic, flags: flags | R_E_I_ALPHA });
    }
  }
  return records.sort((left, right) => compare(collationKey(left.ending), collationKey(right.ending)));
}

function compileTable(name, records) {
  const [number, declension] = CLASSES[name];
  const width = Math.max(7, ...records.map(({ ending }) => ending.length + 1));
  const header = Buffer.alloc(8);
  header.writeUInt32LE(TABLE_MAGIC, 0);
  header.writeUInt32LE(width, 4);
  return Buffer.concat([header, ...records.map(({ ending, form, dialect, flags }) => {
    const record = Buffer.alloc(width + 18 + 12 + 21);
    record.write(ending, 0, "latin1");
    record.writeUInt32LE(form, width);
    record.writeUInt16LE(dialect, width + 4);
    record.writeUInt32LE(DECLENSIONS[declension] | Number.parseInt(number, 8), width + 10);
    record.writeUInt32LE(flags, width + 18);
    return record;
  })]);
}

/** Declares the classes after the first two of `stemtypes.table`. */
function declareClasses(text) {
  const lines = text.split("\n");
  lines.splice(2, 0, ...NAMES.map((name) => [name, ...CLASSES[name]].join(" ")));
  return lines.join("\n");
}

/** Adds the classes to the index of nominal endings. */
function indexEndings(text, tables) {
  const index = new Map(text.split("\n").filter(Boolean).map((line) => {
    const [ending, ...names] = words(line);
    return [ending, names];
  }));
  for (const [name, records] of tables) {
    for (const { ending } of records) {
      const key = ending.replace(/[/\\=_^+]/g, "");
      index.set(key, [...new Set([...(index.get(key) ?? []), name])].sort(compare));
    }
  }
  return [...index.keys()]
    .sort((left, right) => compare(collationKey(left), collationKey(right)))
    .map((ending) => `${[ending, ...index.get(ending)].join(" ")}\n`)
    .join("");
}

/** The keys of the records that name one of the classes, by lemma. */
function recordsOfClasses(stemSources) {
  const records = new Map();
  for (const text of stemSources) {
    let lemma;
    for (const line of text.split("\n")) {
      if (line.startsWith(":le:")) {
        lemma = line.slice(4).trim();
        continue;
      }
      const record = /^:(?:no|aj|wd):\S+\s+(\S.*)/.exec(line);
      if (record === null || lemma === undefined) continue;
      const keys = new Set(record[1].trim().split(/[\s,/]+/));
      const name = [...keys].find((key) => Object.hasOwn(CLASSES, key));
      if (name !== undefined) records.set(lemma, [...(records.get(lemma) ?? []), { name, keys }]);
    }
  }
  return records;
}

/**
 * Puts back, in the entries `stem:lemma:keys` of the stem index, the class
 * that its indexer left out because it was not declared. The record of an
 * entry is the one of the lemma that has all its keys and the fewest others.
 */
function restoreClasses(text, stemSources, declared) {
  const records = recordsOfClasses(stemSources);
  return text.split("\n").map((line) => {
    const [key, ...entries] = line.split(" ");
    let changed = false;
    const restored = entries.map((entry) => {
      const [, stem, lemma, keys] = /^([^\s:]*):([^\s:]+):(\S+)$/.exec(entry) ?? [];
      if (!records.has(lemma)) return entry;
      const known = new Set(keys.split(/[:/]/));
      if ([...known].some((name) => declared.has(name))) return entry;
      const candidates = records.get(lemma)
        .filter((record) => [...known].every((name) => record.keys.has(name)))
        .sort((left, right) => left.keys.size - right.keys.size || compare(left.name, right.name));
      if (candidates.length === 0) return entry;
      changed = true;
      return `${stem}:${lemma}:${candidates[0].name}:${keys}`;
    });
    if (!changed) return line;
    const trailing = restored.at(-1) === "" ? [""] : [];
    return [key, ...restored.filter(Boolean).sort(compare), ...trailing].join(" ");
  }).join("\n");
}

/** The sidecar of a stem index: one key of eight bytes, with its offset, every ten lines. */
function indexLines(text) {
  const entries = [];
  let count = 11;
  let previous = "";
  let offset = 0;
  for (const line of text.split(/(?<=\n)/)) {
    if (line.trim() !== "" && !line.startsWith("#")) {
      const key = /^\S{1,8}/.exec(line)[0];
      count++;
      if (count >= 10 && key.replaceAll("|", "i") !== previous.replaceAll("|", "i")) {
        const entry = Buffer.alloc(12);
        entry.write(key, 0, "latin1");
        entry.writeUInt32LE(offset, 8);
        entries.push(entry);
        count = 0;
      }
      previous = key;
    }
    offset += line.length;
  }
  return Buffer.concat(entries);
}

/**
 * The Greek files that declaring the six classes changes or adds. `files`
 * holds the dataset, `sources` the ending sources of the same archive, both
 * by path relative to the Greek stemlib.
 */
export function declareMissingClasses(files, sources) {
  const tables = NAMES.map((name) => [name, endingRecords(name, sources)]);
  const stemTypes = read(files, "rule_files/stemtypes.table");
  const declared = new Set(stemTypes.split("\n").map((line) => words(line)[0]).filter(Boolean));
  const stemSources = [...files.keys()]
    .filter((path) => /^stemsrc\/(?:nom[^/]*|lsj\.nom)$/.test(path))
    .map((path) => read(files, path));
  const stems = restoreClasses(read(files, "steminds/nomind"), stemSources, declared);
  return new Map([
    ["rule_files/stemtypes.table", encode(declareClasses(stemTypes))],
    ["endtables/indices/nendind", encode(indexEndings(read(files, "endtables/indices/nendind"), tables))],
    ["steminds/nomind", encode(stems)],
    ["steminds/nomind.lindex", indexLines(stems)],
    ...tables.map(([name, records]) => [`endtables/out/${name}.out`, compileTable(name, records)]),
  ]);
}
