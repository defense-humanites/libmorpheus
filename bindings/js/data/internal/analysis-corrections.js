// SPDX-License-Identifier: AGPL-3.0-or-later
//
// The corrections applied to the analysis data of a dataset when it is
// acquired (docs/analysis-data-corrections.md). They are rules and a few
// entries: the files that they need are read from the verified archive, and the
// digests of the files that they write are pinned in data-manifest.js. The
// Python package applies the same rules (_corrections.py), checked against the
// same digests.

import { createHash } from "node:crypto";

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

/**
 * Entries of the stem indices with an error: the index, the key of the line,
 * the entry, and what it should be.
 */
const ENTRIES = [
  // The Attic genitive plural of ναῦς has a circumflex.
  ["nomind", "2newn", "new/n:nau=s:irreg_decl3:gen:pl:attic", "new=n:nau=s:irreg_decl3:gen:pl:attic"],
  // The stem of καυχός is filed under χαλκός.
  ["nomind", "kaux", ":xalko/s:os_ou:masc:suff_acc", ":kauxo/s:os_ou:masc:suff_acc"],
  // Forms that are not enclitic. ἄττα is the Attic one, and ἄσσα that of the epic.
  ["nomind", "2a)ssa", "a)/ssa:tis:indef:neut:nom/acc:pl:epic:enclitic", "a)/ssa:tis:indef:neut:nom/acc:pl:epic"],
  ["nomind", "2a)tta", "a)/tta:tis:indef:neut:nom/acc:pl:epic:enclitic", "a)/tta:tis:indef:neut:nom/acc:pl:attic"],
  ["vbind", "1e)asi", "e)a_si:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic:enclitic", "e)/a_si:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic"],
  ["vbind", "1e)asin", "e)a_sin:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic:enclitic:nu_movable", "e)/a_sin:ei)mi/:irreg_mi:pres:ind:act:3rd:pl:epic:nu_movable"],
];

/** Lines of the list of compound verbs whose key misspells the simple verb. */
const COMPOUND_SPELLINGS = {
  "a)mfi/,peri/-ai)wrew a)mfiperiaiwre/w": "a)mfi/,peri/-ai)wre/w a)mfiperiaiwre/w",
  "a)na/-zwo/|w a)nazwo/w": "a)na/-zw|o/w a)nazwo/w",
  "a)nti/,para/-o(deuw a)ntiparodeuw": "a)nti/,para/-o(deu/w a)ntiparodeu/w",
  "a)po/-suri/ggow a)posuri/ggow": "a)po/-suriggo/w a)posuriggo/w",
  "dia/,e)k-re/w diekre/w": "dia/,e)k-r(e/w diekre/w",
  "e)k,a)na/-eli/ssw e)caneli/ssw": "e)k,a)na/-e(li/ssw e)caneli/ssw",
  "e)k-a)gi/zw e)cagi/zw": "e)k-a(gi/zw e)cagi/zw",
  "e)k-o)fe/llw e)cofe/llw": "e)k-o)fe/llw2 e)cofe/llw",
  "e)n-kterei/zw e)gkterei/zw": "e)n-kterei/+zw e)gkterei/zw",
  "e)pi/,kata/-oru/ssw e)pikatoru/ssomai": "e)pi/,kata/-o)ru/ssw e)pikatoru/ssomai",
  "e)pi/-kterei/zw e)pikterei/zw": "e)pi/-kterei/+zw e)pikterei/zw",
  "meta/,kata/-opli/zw metakaqopli/zw": "meta/,kata/-o(pli/zw metakaqopli/zw",
  "para/,ei)s-x(e/w pareisxe/w": "para/,ei)s-xe/w pareisxe/w",
  "para/-eukhle/w pareukhle/w": "para/-eu)khle/w pareukhle/w",
  "pro/,dia/-u(liz/w prodiuli/zw": "pro/,dia/-u(li/zw prodiuli/zw",
  "pro/-plh/mmele/w proplhmmele/w": "pro/-plhmmele/w proplhmmele/w",
  "pro/s-a)stei/zomai prosastei/zomai": "pro/s-a)stei/+zomai prosastei/zomai",
  "su/n-e)ni/zw suneni/zw": "su/n-e(ni/zw suneni/zw",
  "su/n-geloiaz/w suggeloia/zw": "su/n-geloia/zw suggeloia/zw",
  "su/n-lhi/zomai sullhi/zomai": "su/n-lhi/+zomai sullhi/zomai",
};

/**
 * Lines of the same list that give a second name to a key. The search never
 * returned them, but for ἐγξύω and συνεκβοηθέω: it gave these two in place of
 * ἐγξέω and συνεκβοάω, which the key means. And two lines that it did not find,
 * each of which would give its name a second, wrong paradigm: one has κατα-
 * twice, and the other is a verb in -όω.
 */
const COMPOUNDS_LEFT_OUT = new Set([
  "e)k-kuno/w e)kkune/w",
  "su/n,para/,kata/-ka/qhmai sumparaka/qhmai",
  "e)k-ei)/lw e)ceile/w",
  "e)k-qeio/w e)kqeio/w",
  "e)n-ce/w e)ncu/w",
  "e)n-ei)/lw e)nei/llw",
  "kata/-a)ndri/zw katandri/zomai",
  "pro/-kuli/ndw prokulinde/omai",
  "pro/-ne/w prone/w2",
  "pro/s-de/w2 prosde/w2",
  "pro/s-sta/zw potista/zw",
  "su/n,e)k-boa/w sunekbohqe/w",
  "su/n-e)nqousia/zw sunenqousia/w",
]);

// Fields of a compiled ending record.
const TABLE_MAGIC = 44440001;
// After the ending: its form, its stem type, its flags, and its domains.
const RECORD_SIZE = 18 + 12 + 21;
const DECLENSIONS = { noun1: 0o10100, noun2: 0o10200, noun3: 0o10400 };
const NUMBERS = { sg: 1, dual: 2, pl: 4 };
const CASES = { nom: 1, gen: 2, dat: 4, acc: 8, voc: 16 };
const GENDERS = { masc: 1, fem: 2, neut: 4 };
const DIALECTS = { attic: 0o2, ionic: 0o10, aeolic: 0o20, epic: 0o2100 };
// Bits of its morphology flags.
const R_E_I_ALPHA = 1 << 17;
const NU_MOVABLE = 1 << 27;
const POETIC = 1 << 30;

// -έω, -έῃς, -έῃ, -έητον, -έωμεν, -έητε, -έωσι(ν).
const UNCONTRACTED_SUBJUNCTIVE = /^e\/(?:w|h\|s?|hton|wmen|hte|wsin?)$/;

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
    const record = Buffer.alloc(width + RECORD_SIZE);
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

/** The entries of `ENTRIES` for one index, in the order of its tool. */
function correctEntries(name, text) {
  const corrections = new Map(ENTRIES.filter(([index]) => index === name).map(([, key, ...change]) => [key, change]));
  return text.split("\n").map((line) => {
    const [key, ...entries] = line.split(" ");
    if (!corrections.has(key)) return line;
    const [error, correct] = corrections.get(key);
    return [key, ...entries.map((entry) => (entry === error ? correct : entry)).sort(compare)].join(" ");
  }).join("\n");
}

/**
 * The list of compound verbs, where each line has a key, `preverbs-verb`, and
 * the name of the compound: in order, as the binary search of the engine
 * needs it, and with one line for each key.
 */
function correctCompounds(text) {
  const lines = text.split("\n").filter((line) => line !== "" && !COMPOUNDS_LEFT_OUT.has(line));
  return `${[...new Set(lines.map((line) => COMPOUND_SPELLINGS[line] ?? line))].sort(compare).join("\n")}\n`;
}

/**
 * The endings of the second aorist passive, where the uncontracted
 * subjunctives in -έω have no dialect: they are Ionic and epic. The Doric
 * -έωμες and -έωντι, which another line of the source gives, are there twice.
 */
function labelSubjunctives(table) {
  const width = table.readUInt32LE(4);
  const size = width + RECORD_SIZE;
  const records = [];
  const doric = new Set();
  for (let at = 8; at < table.length; at += size) {
    const record = Buffer.from(table.subarray(at, at + size));
    const ending = record.toString("latin1", 0, record.indexOf(0));
    if (UNCONTRACTED_SUBJUNCTIVE.test(ending) && record.readUInt16LE(width + 4) === 0) {
      record.writeUInt16LE(DIALECTS.ionic | DIALECTS.epic, width + 4);
    }
    if (ending === "e/wmes" || ending === "e/wnti") {
      if (doric.has(ending)) continue;
      doric.add(ending);
    }
    records.push(record);
  }
  return Buffer.concat([table.subarray(0, 8), ...records]);
}

/** The Greek files that declaring the six classes changes or adds. */
function declareMissingClasses(files, sources) {
  const tables = NAMES.map((name) => [name, endingRecords(name, sources)]);
  const stemTypes = read(files, "rule_files/stemtypes.table");
  const declared = new Set(stemTypes.split("\n").map((line) => words(line)[0]).filter(Boolean));
  const stemSources = [...files.keys()]
    .filter((path) => /^stemsrc\/(?:nom[^/]*|lsj\.nom)$/.test(path))
    .map((path) => read(files, path));
  return [
    ["rule_files/stemtypes.table", encode(declareClasses(stemTypes))],
    ["endtables/indices/nendind", encode(indexEndings(read(files, "endtables/indices/nendind"), tables))],
    ["steminds/nomind", encode(restoreClasses(read(files, "steminds/nomind"), stemSources, declared))],
    ...tables.map(([name, records]) => [`endtables/out/${name}.out`, compileTable(name, records)]),
  ];
}

/** The list of the compound verbs, in order and with its keys corrected. */
function correctCompoundVerbs(files) {
  const path = "stemsrc/vbs.cmp.ml";
  return new Map([[path, encode(correctCompounds(read(files, path)))]]);
}

/** The stem indexes and the ending table with the mislabeled records corrected. */
function correctLabels(files) {
  const corrected = new Map();
  for (const name of ["nomind", "vbind"]) {
    const path = `steminds/${name}`;
    const index = correctEntries(name, read(files, path));
    corrected.set(path, encode(index));
    corrected.set(`${path}.lindex`, indexLines(index));
  }
  const table = "endtables/out/aor2_pass.out";
  corrected.set(table, labelSubjunctives(files.get(table)));
  return corrected;
}

// Latin ----------------------------------------------------------------------

/**
 * The Latin classes that `stemtypes.table` declares and that have no table of
 * endings in the Perseids data, with their number, their declension and the
 * source of their table. `as_anis` shared the number of `aLs_aris`, which its
 * indexer gave to the records of `as_anis`; it takes the next free one. Each
 * source has the third-declension form of the class's name, and the endings of
 * `endtables/basics/decl3.end` or `decl3_i.end`.
 */
const LATIN_CLASSES = {
  es_idis: ["072", "noun3", "es\tmasc fem nom/voc sg\nid@decl3\n"],
  s_dis_adj: ["022", "adj3", "s\tmasc fem neut nom/voc sg\ns\tneut acc sg\nd@decl3_i masc fem neut\ndi_\tmasc fem neut abl sg\n"],
  aLs_aris: ["073", "noun3", "a_s\tnom/voc sg\nar@decl3\n"],
  as_anis: ["074", "noun3", "as\tnom/voc sg\nan@decl3\n"],
};
const LATIN_RENUMBERED = ["as_anis 073 noun3", "as_anis 074 noun3"];
/**
 * Entries of the stem index that the tables would bring to life, with a word
 * that does not exist: `expors` is a misreading of `exsors, sortis`, and the
 * genitive of `merces` is `mercedis`, which another entry has.
 */
const LATIN_LEFT_OUT = ["\nexpor :expors:s_dis_adj\n", " :merces1:es_idis:fem"];
const LATIN_DECLENSIONS = { noun3: 0o10400, adj3: 0o4400 };
const LATIN_CASES = { ...CASES, abl: 32 };

/**
 * The records of a Latin ending table, as `buildend -L` writes them: the keys
 * of a line restrict those of the basic endings that it takes, and a basic
 * ending none of whose keys of a kind it allows is left out.
 */
function latinEndingRecords(name, files) {
  const records = [];
  for (const [head, ...line] of sourceLines(LATIN_CLASSES[name][2])) {
    const keys = line.filter((key) => key !== name);
    const at = head.indexOf("@");
    const endings = at === -1
      ? [[head, []]]
      : sourceLines(read(files, `endtables/basics/${head.slice(at + 1)}.end`))
        .map(([ending, ...basicKeys]) => [head.slice(0, at) + ending, basicKeys]);
    for (const [ending, basicKeys] of endings) {
      const fields = [NUMBERS, LATIN_CASES, GENDERS].map((table) => {
        const basic = matchesOf(basicKeys, table);
        const own = matchesOf(keys, table);
        return basic && own ? { value: basic & own, excluded: (basic & own) === 0 } : { value: basic | own, excluded: false };
      });
      if (fields.some(({ excluded }) => excluded)) continue;
      const [number, kase, gender] = fields.map(({ value }) => value);
      records.push({ ending, form: ((number << 14) | (kase << 17) | (gender << 25)) >>> 0, dialect: 0, flags: 0 });
    }
  }
  return records.sort((left, right) => compare(left.ending, right.ending));
}

function compileLatinTable(name, records) {
  const [number, declension] = LATIN_CLASSES[name];
  const width = Math.max(...records.map(({ ending }) => ending.length + 1));
  const header = Buffer.alloc(8);
  header.writeUInt32LE(TABLE_MAGIC, 0);
  header.writeUInt32LE(width, 4);
  return Buffer.concat([header, ...records.map(({ ending, form }) => {
    const record = Buffer.alloc(width + 18 + 12 + 21);
    record.write(ending, 0, "latin1");
    record.writeUInt32LE(form, width);
    record.writeUInt32LE(LATIN_DECLENSIONS[declension] | Number.parseInt(number, 8), width + 10);
    return record;
  })]);
}

/**
 * Gives the entries of the stem index whose lemma has an `as_anis` record the
 * class that the indexer replaced with `aLs_aris`.
 */
function giveBackRenumbered(text, stemSources) {
  const lemmas = new Set();
  for (const source of stemSources) {
    let lemma;
    for (const line of source.split("\n")) {
      if (line.startsWith(":le:")) lemma = line.slice(4).trim();
      else if (lemma !== undefined && /^:no:\S+\s+as_anis(?:\s|$)/.test(line)) lemmas.add(lemma);
    }
  }
  return text.split("\n").map((line) =>
    line.replace(/(?<=:)([^\s:]+):aLs_aris(?=[:\s]|$)/g, (entry, lemma) => (lemmas.has(lemma) ? `${lemma}:as_anis` : entry))
  ).join("\n");
}

function leaveOut(text) {
  return LATIN_LEFT_OUT.reduce((kept, entry) => {
    const parts = kept.split(entry);
    if (parts.length !== 2) throw new Error(`nomind does not have the entry ${entry.trim()} as expected`);
    return parts.join(entry.endsWith("\n") ? "\n" : "");
  }, text);
}

/**
 * The Latin files that the tables of the four classes change or add. `files`
 * holds the dataset, by path relative to the Latin stemlib; the rule reads
 * nothing beside it, and `sources` is empty.
 */
function completeLatinClasses(files) {
  const stemTypes = read(files, "rule_files/stemtypes.table");
  if (stemTypes.split(LATIN_RENUMBERED[0]).length !== 2) {
    throw new Error("stemtypes.table does not number as_anis as expected");
  }
  const tables = Object.keys(LATIN_CLASSES).map((name) => [name, latinEndingRecords(name, files)]);
  const stemSources = [...files.keys()]
    .filter((path) => /^stemsrc\/(?:nom[^/]*|ls\.nom)$/.test(path))
    .map((path) => read(files, path));
  const stems = leaveOut(giveBackRenumbered(read(files, "steminds/nomind"), stemSources));
  return new Map([
    ["rule_files/stemtypes.table", encode(stemTypes.replace(...LATIN_RENUMBERED))],
    ["endtables/indices/nendind", encode(indexEndings(read(files, "endtables/indices/nendind"), tables))],
    ["steminds/nomind", encode(stems)],
    ["steminds/nomind.lindex", indexLines(stems)],
    ...tables.map(([name, records]) => [`endtables/out/${name}.out`, compileLatinTable(name, records)]),
  ]);
}

/**
 * Latin records whose class the data do not know, by file, line and digest of
 * the line, with the class that they mean: a misspelling of a declared class
 * (`eLr_eLis`, `iregg_decl3`, `o_enis`) or a name that no table has for a
 * declared class of the same paradigm (`0_e` for the adjectives in -color, like
 * par, vigil; `er_i` for onager, onagri; `e_ae` for Greek names in -e, -es).
 * The indexer kept their entries and dropped the class, so that no ending joins
 * them. These are the type substitutions of the production graph's staging
 * corrections (`tools/stemlib-lexical-corrections.tsv`), but for those that give
 * forms that do not exist (progenri, Liberttatis, Thelyphrontis, Mosei) or a
 * paradigm that the lemma does not have (Androgeos, Nympho), and for two that
 * change no entry.
 */
const LATIN_RECORDS = [
  ["stemsrc/ls.nom", 6671, "a95c96cc03ea1e7e8d31c10cac01a8f732ac6a8791c9fcbe6c406fdd8533f4ef", "0_adj3"],
  ["stemsrc/ls.nom", 18964, "309ade118741e13442c5de9cef25078d5579e09f57412177eb6ca688aec51d5b", "0_adj3"],
  ["stemsrc/ls.nom", 19936, "ac9f1377079988bdc0fe9148db0895a367fb3aabad25ea143acf201eeb2d2cd5", "0_adj3"],
  ["stemsrc/ls.nom", 29743, "50733fb8a9eb78f7175d1006cfa09a51ea702450422c7c960c6f2ffd6cd304ae", "eLr_eLris"],
  ["stemsrc/ls.nom", 33222, "80a458dbae589dc0c3383c1f0e10a3b5f3da8c40661a4a46d46211511c492cc3", "eLr_eLris"],
  ["stemsrc/ls.nom", 33788, "510e831e3cbf59204c16fb887919be0f152684239d286e8130dd3a9b9fc7b023", "eLr_eLris"],
  ["stemsrc/ls.nom", 36256, "4f2be18c7d7222a76a3763c7d3ded969e8ef27357ff482ab0ad250882b18fc6c", "eLr_eLris"],
  ["stemsrc/ls.nom", 39817, "5122c8cc7d20b91b75f9c9384ca28c37f051d762f067c04178dc43a416f8cc50", "eLr_eLris"],
  ["stemsrc/ls.nom", 40049, "1298b4fba272ca127f39a23263f350c31db553b499f83c63a2266966247d2c45", "eLr_eLris"],
  ["stemsrc/ls.nom", 50223, "30e1efbda15cea052cea2efa623577cd03068b71e15649f45e28ad61112cd6f9", "eLr_eLris"],
  ["stemsrc/ls.nom", 61629, "889f9977fa01fee39db17b6cece55c62a7b9ce5b7586d57af388df7dd3d36ba0", "0_adj3"],
  ["stemsrc/ls.nom", 61630, "b2ce37b758a3f9e7be9f3d4718b9a01deeed1b28872fa06bcf346dc52a1ba810", "0_adj3"],
  ["stemsrc/ls.nom", 76693, "dcb4e6e57629bcbe852cca0964cbdc1a091fb10a9ff7e2e02d3045693f672db6", "0_adj3"],
  ["stemsrc/ls.nom", 84719, "711cae595e82fd32fc05f9eb3919f4a4c0b2693c1adbe70168ebb9d850cf9ceb", "eLr_eLris"],
  ["stemsrc/ls.nom", 84888, "e082457c0026d89452ad60ffd9edd12b0c0a78de058bf6548393e53d02216f83", "eLr_eLris"],
  ["stemsrc/ls.nom", 104650, "8b9842d742730b9b0bf6f42e254448e9776220ad4b08287067da842601274735", "0_adj3"],
  ["stemsrc/ls.nom", 108051, "aa556b0931a26d6749084ff8380dcc4f8a62766697ae5ca5cd8691719c24bafa", "0_adj3"],
  ["stemsrc/ls.nom", 110666, "51b23741be3b21b0fb67431c4d2e590009a94d10fb1b42261e03bd7f62b527c5", "er_ri"],
  ["stemsrc/ls.nom", 116359, "9382e115a3e2ac013af42fc2b905eb4f2b2386713fb5ba9a13dc2f4ddfaada7c", "eLr_eLris"],
  ["stemsrc/ls.nom", 123173, "b72c4b0baee7c83a8640ffab45ed99c8d00ff97285b6e3ea795082a49669af7d", "er_ri"],
  ["stemsrc/ls.nom", 126482, "2a81afd03e85240ce8a98834436439828e7856c930e8af53a78ebbde2746882e", "eLr_eLris"],
  ["stemsrc/ls.nom", 126487, "fcc2c88b2831dede21da7548814fcf7ce2ee86305336488d629cbb9d48ec4dfb", "eLr_eLris"],
  ["stemsrc/ls.nom", 128852, "56cb3404b5dc2cdd1f49081f9527f2dab26368e84603b8337b2738d3ca736e6c", "0_adj3"],
  ["stemsrc/ls.nom", 134017, "a6337425b71daa772907f734b660c802ca842d6adc8c80094b6dc938ceab5c5a", "0_adj3"],
  ["stemsrc/ls.nom", 134566, "620fe169cee95be52618ed6f27d02d0e07b97601ee31d32e0b1dfafff372921f", "0_adj3"],
  ["stemsrc/ls.nom", 140261, "dd36c20cc86033980bf2407741461eb52710aee134af1e09803af66c5aaca294", "0_adj3"],
  ["stemsrc/ls.nom", 140447, "8ebb97e21c209604243943d85e6bd262101275c8fc927c5f4c3328803993bc98", "er_ri"],
  ["stemsrc/ls.nom", 143109, "91aa2bbc26d462e4756e3e9094a528760590ef80ca10bc3d0a04e840ad4892b6", "0_adj3"],
  ["stemsrc/ls.nom", 145263, "de98991a62144d1cf11d067fde60be6b947b527a137179362665e8af49278079", "eLr_eLris"],
  ["stemsrc/ls.nom", 145700, "67120f0efe6a2b70be0c2fbdd024f9a37089c53bda16e9c61707c8d98a4e4f28", "eLr_eLris"],
  ["stemsrc/ls.nom", 154346, "fdc5f76c7978e9b5cd7d6f362b0a8f715b87fa2a9aa5ba29874690ebb17458b0", "er_ri"],
  ["stemsrc/ls.nom", 154347, "00b7d43957694aa69d77593cace4d72842f670f796f1b6df84f39924aafee180", "er_ri"],
  ["stemsrc/ls.nom", 156343, "8d2a1729f70e71a94e4139248a2bc7205682352da2fd2ca3012c420e28997550", "eLr_eLris"],
  ["stemsrc/ls.nom", 164490, "7c466bc2176334a59469b579b128f44b167decb68fb6972423f331626f853ecc", "eLr_eLris"],
  ["stemsrc/ls.nom", 168975, "8745469a8a54dcfe981035a10cae8499a39cd3016824856a3c0262c4e30f29af", "0_adj3"],
  ["stemsrc/ls.nom", 191248, "bb4166a70e819839db20f85c00ab15f2d50000a8f1316c1e4f972938117f3147", "eLr_eLris"],
  ["stemsrc/ls.nom", 191913, "e48421baaa7d362241f8e7bb45b9882593c8254e474e182427a47ef614ebb6bd", "eLr_eLris"],
  ["stemsrc/ls.nom", 192069, "34424c793ca7c03d72e5be805bdc71f8cbca040bbe06d5d0299196fc6cd177aa", "eLr_eLris"],
  ["stemsrc/ls.nom", 192079, "60a61c10ad3aa62c7b2d45037af577ae86a1eab7ec4540e1d2da79432b34885c", "eLr_eLris"],
  ["stemsrc/ls.nom", 193127, "8f3e6f0abc6559a44378dbfa5fec7a56a29c2c1a9ace4d4aa219ff41d0d390a1", "eLr_eLris"],
  ["stemsrc/ls.nom", 212910, "d4690b77520fded754a3eed3e1ef054494102d502504c41c2672738fc64b68f4", "0_adj3"],
  ["stemsrc/ls.nom", 221011, "132fd36d471fa7941bb332616454bf07351a2945221bc870ca46e4fde5fc23e0", "eLr_eLris"],
  ["stemsrc/ls.nom", 221016, "e97cfa5617e13a8aec32aa9a341c70f8fef72960b7bc9e1a432d0fcec66a74f7", "eLr_eLris"],
  ["stemsrc/nom.04", 162, "b0b004339d7bab7b045e94de667db5a4d953229501a5bf2e4af5361ef7b13277", "as_ae"],
  ["stemsrc/nom.04", 217, "793bd27ece3ac9ed04e11e89615f5d1fe36b3c67ed86cc5d569984c351ee098f", "as_ae"],
  ["stemsrc/nom.cic.pname", 832, "e5ad946b386145bad29af57aab78bf4cc373fdd3fec1fd528820270afb9db22c", "o_eLnis"],
  ["stemsrc/nom.cic.pname", 949, "971bf74d81d21110d729242494653d213018a534b4c8c0e44ac31105b7122e30", "e_es"],
  ["stemsrc/nom.latin.bas", 669, "0b20720d627460028327c61edded99b409632510f199daac41aeb71df4e75398", "irreg_nom3"],
  ["stemsrc/nom.latin.bas", 670, "5a8caf0747556f4cc8186d342cc3874026e340a15ab60c9f31dd45447dfd2e24", "irreg_nom3"],
  ["stemsrc/nom.latin.bas", 671, "a23ab66bef9f05f87e08be6045dc01d38ee9a519e1be5491813756010cc0590e", "irreg_nom3"],
  ["stemsrc/nom.latin.bas", 672, "b666ebb1bafed00fa56237e03f3ad8e5825e9621bdecbfb39ad7546538c64c3d", "irreg_nom3"],
  ["stemsrc/nom.livy", 9, "475f1a55a65b6588a66b899c959f70cb6095f52cb9e6d054e487940c1d84b35a", "irreg_nom3"],
  ["stemsrc/nom.livy", 790, "4589967b0dd7dc629cd391d4b280b3bbdc868a46e5a2c5b35e618bb12f49ab58", "x_cis"],
  ["stemsrc/nom.livy", 1460, "6c500a0ab0a09d2dbca839a8488f921ad520d6577a32098dd0c3248274cf6d80", "e_es"],
];

/**
 * Gives each entry of the stem index of a record of `LATIN_RECORDS` the class
 * that the record means, after its lemma.
 */
function classBack(files, text) {
  const declared = new Set(read(files, "rule_files/stemtypes.table").split("\n").map((line) => words(line)[0]).filter(Boolean));
  const lines = text.split("\n");
  const where = new Map(lines.flatMap((line, number) => (line ? [[line.split(" ", 1)[0], number]] : [])));
  for (const [path, number, digest, name] of LATIN_RECORDS) {
    const source = read(files, path).split("\n");
    const record = source[number - 1];
    if (createHash("sha256").update(encode(record)).digest("hex") !== digest) {
      throw new Error(`${path}:${number} is not the expected record`);
    }
    const lemma = source.slice(0, number).reverse().find((line) => line.startsWith(":le:")).slice(4).trim();
    const [, kind, stem] = record.match(/^:(no|aj|wd):(\S+)/);
    const key = kind === "wd" ? `2${stem}` : stem.replace(/[_^-]/g, "");
    const written = kind === "wd" ? stem : stem.replace(/[\^-]/g, "");
    const head = `${written === key || kind === "wd" ? "" : written}:${lemma}`;
    const index = where.get(key);
    const entries = lines[index].split(" ");
    const found = entries.flatMap((entry, position) =>
      position > 0 && (entry === head || entry.startsWith(`${head}:`)) && !declared.has(entry.split(":")[2]) ? [position] : []
    );
    if (found.length !== 1) throw new Error(`the stem index has no single entry for ${path}:${number}`);
    const fields = entries[found[0]].split(":");
    entries[found[0]] = [...fields.slice(0, 2), name, ...fields.slice(2)].join(":");
    const trailing = entries.at(-1) === "" ? [""] : [];
    lines[index] = [entries[0], ...[...new Set(entries.slice(1).filter(Boolean))].sort(compare), ...trailing].join(" ");
  }
  return lines.join("\n");
}

/** The Latin stem index, with the classes of `LATIN_RECORDS` given back. */
function correctLatinClasses(files) {
  const stems = classBack(files, read(files, "steminds/nomind"));
  return new Map([
    ["steminds/nomind", encode(stems)],
    ["steminds/nomind.lindex", indexLines(stems)],
  ]);
}

/**
 * Entries of the Latin verb index marked `comp_only`, for compounds only, that
 * the simple verb has too: the impersonal passive of eo, itur, eatur, ibitur,
 * iretur, as ibatur, which has no such mark (sic itur ad astra). The index, the
 * key of the line, the entry, and what it should be.
 */
const LATIN_MISLABELED = [
  ["vbind", "1itur", "i_tur:eo#1:irreg_pp1:pres:ind:pass:3rd:sg:comp_only", "i_tur:eo#1:irreg_pp1:pres:ind:pass:3rd:sg"],
  ["vbind", "1eatur", ":eo#1:irreg_pp1:pres:subj:pass:3rd:sg:comp_only", ":eo#1:irreg_pp1:pres:subj:pass:3rd:sg"],
  ["vbind", "1ibitur", "i_bitur:eo#1:irreg_pp1:fut:ind:pass:3rd:sg:comp_only", "i_bitur:eo#1:irreg_pp1:fut:ind:pass:3rd:sg"],
  ["vbind", "1iretur", "i_retur:eo#1:irreg_pp1:imperf:subj:pass:3rd:sg:comp_only", "i_retur:eo#1:irreg_pp1:imperf:subj:pass:3rd:sg"],
];

/**
 * The record of ens, entis in `stemsrc/ls.nom`, by line and digest: its stem
 * is empty, so that the indexer gave it no entry. Its forms, as whole words:
 * the endings of `ens_entis.end` and of `decl3_i.end` that a neuter takes, with
 * the class of the other whole-word nouns of the index.
 */
const LATIN_EMPTY_STEM = ["stemsrc/ls.nom", 66734, "ceb5132e531e798336d69fa5f75e5750864a5ee13b73f253dbf1e1447b6506b2"];
const LATIN_WHOLE_WORDS = [
  ["2ens", ":ens:irreg_nom3:neut:nom/voc/acc:sg"],
  ["2entis", ":ens:irreg_nom3:neut:gen:sg"],
  ["2enti", "enti_:ens:irreg_nom3:neut:dat:sg"],
  ["2enti", "enti_:ens:irreg_nom3:neut:abl:sg"],
  ["2ente", ":ens:irreg_nom3:neut:abl:sg"],
  ["2entia", ":ens:irreg_nom3:neut:nom/voc/acc:pl"],
  ["2entium", ":ens:irreg_nom3:neut:gen:pl"],
  ["2entum", ":ens:irreg_nom3:neut:gen:pl"],
  ["2entibus", ":ens:irreg_nom3:neut:dat:pl"],
  ["2entibus", ":ens:irreg_nom3:neut:abl:pl"],
];

/** The Latin verb index without the marks of `LATIN_MISLABELED`. */
function correctLatinLabels(files) {
  const lines = read(files, "steminds/vbind").split("\n");
  const where = new Map(lines.flatMap((line, number) => (line ? [[line.split(" ", 1)[0], number]] : [])));
  for (const [, key, error, correct] of LATIN_MISLABELED) {
    const entries = lines[where.get(key)].split(" ").slice(1);
    if (entries.filter((entry) => entry === error).length !== 1) {
      throw new Error(`vbind does not have the entry ${error} as expected`);
    }
    lines[where.get(key)] = [key, ...entries.map((entry) => (entry === error ? correct : entry)).sort(compare)].join(" ");
  }
  const index = lines.join("\n");
  return new Map([
    ["steminds/vbind", encode(index)],
    ["steminds/vbind.lindex", indexLines(index)],
  ]);
}

/** The Latin stem index with the whole words of `LATIN_WHOLE_WORDS`. */
function indexEmptyStem(files) {
  const [path, number, digest] = LATIN_EMPTY_STEM;
  const record = read(files, path).split("\n")[number - 1];
  if (createHash("sha256").update(encode(record)).digest("hex") !== digest) {
    throw new Error(`${path}:${number} is not the expected record`);
  }
  const text = read(files, "steminds/nomind");
  const lines = new Map(text.split("\n").filter(Boolean).map((line) => [line.split(" ", 1)[0], line]));
  for (const [key, entry] of LATIN_WHOLE_WORDS) {
    const entries = (lines.get(key) ?? key).split(" ").slice(1);
    if (entries.includes(entry)) throw new Error(`nomind already has the entry ${entry}`);
    lines.set(key, [key, ...[...entries.filter(Boolean), entry].sort(compare)].join(" "));
  }
  const index = [...lines.keys()].sort(compare).map((key) => lines.get(key)).join("\n") +
    text.slice(text.replace(/\n+$/, "").length);
  return new Map([
    ["steminds/nomind", encode(index)],
    ["steminds/nomind.lindex", indexLines(index)],
  ]);
}

/**
 * The rules by the name that the receipts give them. A dataset applies those
 * that it names, in order; each one reads the files as the others left them, by
 * path relative to the stemlib of the language, and gives those that it changes
 * or adds.
 */
export const RULES = {
  "undeclared-classes": declareMissingClasses,
  "compound-verbs": correctCompoundVerbs,
  "mislabeled-records": correctLabels,
  "latin-classes-without-endings": completeLatinClasses,
  "latin-unknown-classes": correctLatinClasses,
  "latin-mislabeled-records": correctLatinLabels,
  "latin-empty-stem": indexEmptyStem,
};
