// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * The reference pages made from the sources, at each build:
 *
 * - `reference/values.md`, every value of the analyses, the filters, the
 *   options, and the statuses, with its code and its constant in each
 *   language, from `morpheus.h`;
 * - `reference/morphology-flags.md`, the flags, with their meanings and examples;
 * - `reference/versions.md`, the versions this documentation describes;
 * - `c/api.md`, the functions and types of `morpheus.h` and `compat.h`, with
 *   the comments of the headers.
 *
 * The names of the Python and Node.js constants are made from those of the C
 * header, then looked up, with their values, in the sources of the bindings:
 * the build fails when one is missing or differs.
 */
import { readFile, writeFile } from "node:fs/promises";
import { convert } from "@humanities/greek-conversion";
import { FLAGS } from "./flags.mjs";
import { VERSIONS } from "./versions.mjs";

const ROOT = new URL("../../../", import.meta.url);
const CONTENT = new URL("../content/", import.meta.url);
const read = (path) => readFile(new URL(path, ROOT), "utf8");

const pascal = (name) =>
  name.toLowerCase().replace(/(^|_)([a-z])/g, (_, __, letter) => letter.toUpperCase());
const dashed = (name) => name.toLowerCase().replaceAll("_", "-");
const camel = (name) => name.toLowerCase().replace(/_([a-z])/g, (_, l) => l.toUpperCase());

function front(title, description) {
  return `---\n# SPDX-License-Identifier: AGPL-3.0-or-later\ntitle: ${JSON.stringify(title)}\ndescription: ${
    JSON.stringify(description)
  }\neditLink: false\n---\n\n# ${title}\n`;
}

/** The numeric macros and enumerators of the header, resolved. */
function constants(header) {
  const values = new Map();
  const text = header.replace(/\\\n/g, " ");
  for (const [, name, body] of text.matchAll(/^#define (MORPHEUS_\w+)[ \t]+(.+)$/gm)) {
    const expression = body
      .replace(/UINT(?:32|64)_C\((\w+)\)/g, "$1")
      .replace(/\(morpheus_options\)/g, "")
      .replace(/(\d)u\b/g, "$1")
      .replace(/MORPHEUS_\w+/g, (other) => {
        if (!values.has(other)) throw new Error(`${name} uses ${other}, unknown`);
        return String(values.get(other));
      });
    if (!/^[\d\s()|<+-]+$/.test(expression)) continue;
    values.set(
      name,
      Function(`return ${expression.replace(/\b0+(?=[0-7])/g, "0o").replace(/\b(\d+|0o\d+)\b/g, "$1n")}`)(),
    );
  }
  for (const [, name, value] of text.matchAll(/^\s+(MORPHEUS_\w+)=(\d+),?$/gm)) {
    values.set(name, BigInt(value));
  }
  return values;
}

/** Python's enumerations, from the source of the binding. */
function pythonEnums(source) {
  const enums = new Map();
  for (const [, name, body] of source.matchAll(/^class (\w+)\(Int(?:Enum|Flag)\):\n((?: {4}.+\n)+)/gm)) {
    const members = new Map();
    for (const [, key, expression] of body.matchAll(/^ {4}([A-Z_]+) = (.+)$/gm)) {
      members.set(
        key,
        BigInt(Function(`return ${expression.replace(/[A-Z_]+/g, (other) => String(members.get(other)))}`)()),
      );
    }
    enums.set(name, members);
  }
  // A former name of a class, kept beside the new one.
  for (const [, name, other] of source.matchAll(/^(\w+) = (\w+)$/gm)) {
    if (enums.has(other)) enums.set(name, enums.get(other));
  }
  return enums;
}

/** [title, C prefix, Python class, JavaScript object, introduction, record field] */
const GROUPS = [
  ["Part of speech", "PART_OF_SPEECH", "PartOfSpeech", "MorpheusPartOfSpeech",
    "One value. An adverb made from an adjective, as καλῶς, is an `adjective`, whose gender is `adverbial`. A stem library's generic indeclinable class gives `unknown`: it names no part of speech.", ["part_of_speech", "partOfSpeech"]],
  ["Person", "PERSON", "Person", "MorpheusPerson", "One value, for finite verbs, and for the personal pronouns of Greek.", ["person", "person"]],
  ["Number", "NUMBER", "Number", "MorpheusNumber", "One value.", ["grammatical_number", "grammaticalNumber"]],
  ["Gender", "GENDER", "Gender", "MorpheusGender",
    "A mask: a form of two genders, such as τῶν, has both. `adverbial` marks a form used as an adverb.", ["genders", "genders"]],
  ["Case", "CASE", "Case", "MorpheusCase",
    "A mask: a form that serves for several cases, such as a neuter, has them all. The ablative is Latin's.", ["grammatical_cases", "grammaticalCases"]],
  ["Tense", "TENSE", "Tense", "MorpheusTense", "One value. The past absolute is Italian's.", ["tense", "tense"]],
  ["Mood", "MOOD", "Mood", "MorpheusMood",
    "One value, infinitive, participle, gerundive, and supine among them.", ["mood", "mood"]],
  ["Voice", "VOICE", "Voice", "MorpheusVoice",
    "A mask: the two combined values have a name of their own, which replaces those of their parts. `deponent` is not the mark of a deponent verb: *loquitur* is `passive`, and γίγνομαι `medio-passive`. A few Latin forms have it, such as the perfect participle *hortatus*.", ["voices", "voices"]],
  ["Degree", "DEGREE", "Degree", "MorpheusDegree", "One value, for adjectives and adverbs.", ["degree", "degree"]],
  ["Dialect", "DIALECT", "Dialect", "MorpheusDialect",
    "A mask. No dialect means no restriction, not an unknown one. `epic` is `homeric` and `non-homeric-epic` together, and replaces them. `lesbian`, the Aeolic of Lesbos, is on very few words of the data: look for `aeolic` too. Two values are no dialects: `paradigm` marks a form that the tables give for the sake of a paradigm, such as the uncontracted τιμάω, and `prose` a few stems and endings of prose alone.", ["dialects", "dialects"]],
  ["Region", "REGION", "GeographicRegion", "MorpheusGeographicRegion",
    "A mask, for the few forms that the stem library assigns to a region.", ["geographic_regions", "geographicRegions"]],
];
const SKIPPED = new Set(["MORPHEUS_DIALECT_KNOWN_MASK"]);

function constantCell(values, enums, declarations, group, key, prefix) {
  const [, , python, js] = group;
  const name = `MORPHEUS_${prefix}_${key}`;
  const value = values.get(name);
  if (enums.get(python)?.get(key) !== value) {
    throw new Error(`Python: ${python}.${key} is not ${name} (${value})`);
  }
  // A former name is declared as the type of the new one.
  const declaredAs = declarations.match(new RegExp(`const ${js}: typeof (\\w+);`))?.[1] ?? js;
  const block = declarations.match(new RegExp(`const ${declaredAs}: \\{([\\s\\S]*?)\\n\\};`))?.[1] ?? "";
  const declared = block.match(new RegExp(`readonly ${pascal(key)}: (\\d+|bigint|number)`))?.[1];
  if (declared === undefined || (/^\d+$/.test(declared) && BigInt(declared) !== value)) {
    throw new Error(`Node.js: ${js}.${pascal(key)} is not ${name} (${value})`);
  }
  return { name, value, python: `${python}.${key}`, node: `${js}.${pascal(key)}` };
}

export async function generateReference() {
  const header = await read("include/morpheus/morpheus.h");
  const compat = await read("include/morpheus/compat.h");
  const types = await read("bindings/python/src/libmorpheus/_types.py");
  const declarations = await read("bindings/js/node/index.d.ts");
  const values = constants(header);
  const enums = pythonEnums(types);

  const keysOf = (prefix) =>
    [...values.keys()].filter((name) =>
      name.startsWith(`MORPHEUS_${prefix}_`) && !SKIPPED.has(name)
    ).map((name) => name.slice(`MORPHEUS_${prefix}_`.length));

  // Values -----------------------------------------------------------------
  const page = [front(
    "Values and codes",
    "Every value of an analysis and of a scansion, with its name, its numeric code, and its constant in Python, JavaScript, and C: parts of speech, cases, tenses, dialects, options, meters, quantities, and statuses.",
  )];
  page.push(`This page lists every value of an analysis and of a scansion: its name, which Python and Node.js return, its code, which WebAssembly and C return, and its constant, which the filters of generation and the options take. The raw records of Python and Node.js have the codes too.

A value is either **one** of a list, to compare for equality, or a **mask**, in which several values combine as bits: a tuple in Python and an array in Node.js; in WebAssembly and C, test each with \`&\`. Code 0 stands for a value that does not apply, ${"`None`"} in Python and \`null\` in Node.js, or, for a mask, for no value.

::: for wasm c
Two voices are the sum of two others: the medio-passive, 6, has the bits of the middle, 4, and of the passive, 2; the deponent, 5, those of the middle and of the active. Compare a voice with 6 and 5 before you test its bits.
:::

::: for wasm
\`@libmorpheus/wasm\` exports \`MorpheusLanguage\`, \`MorpheusStatus\`, and \`MorpheusAnalysisOption\`, and [\`@libmorpheus/wasm/names\`](/wasm/module-and-data#names-for-the-codes) the constants for the values of an analysis, with their names. Without it, write the codes below.
:::
`);
  for (const group of GROUPS) {
    const [title, prefix, , , introduction, [python, js]] = group;
    page.push(`## ${title}\n\n:n[${python} / ${js} / ${camel(prefix === "REGION" ? "GEOGRAPHIC_REGION" : prefix === "CASE" ? "GRAMMATICAL_CASE" : prefix)} / ${
      prefix === "REGION" ? "geographic_region" : prefix === "CASE" ? "grammatical_case" : prefix.toLowerCase()
    }]. ${introduction}\n`);
    const rows = keysOf(prefix).map((key) =>
      [key, constantCell(values, enums, declarations, group, key, prefix)]
    ).filter(([, { value }]) => value !== 0n || prefix === "PART_OF_SPEECH");
    page.push(`<div class="codes">\n\n| Name | Code | Constant |\n| --- | ---: | --- |\n${
      rows.map(([key, { value, python, node, name }]) =>
        `| \`${dashed(key)}\` | ${value} | :n[${python} / ${node} / ${value} / ${name}] |`
      ).join("\n")
    }\n\n</div>\n`);
  }

  const options = ["Options", "OPTION", "AnalysisOption", "MorpheusAnalysisOption"];
  const effects = {
    STRICT_CASE: "Requires the capitalization given",
    IGNORE_ACCENTS: "Ignores the accents, reads a word without a breathing with both, and tries the other breathing when the form is not found",
    VERBS_ONLY: "Returns only the analyses of verbs",
    NO_CRASIS: "Does not undo crasis",
    QUICK: "Stops at the first dictionary class that answers",
    HQ_DICTIONARY: "Uses the optional HQ dictionary, which no acquired dataset holds",
  };
  const optionKeys = keysOf("OPTION").filter((key) => !/^DIALECT_(SHIFT|MASK)$/.test(key));
  page.push(`## Analysis options {#options}\n\nBits that combine with \`|\`, described in [Analysis options](/guide/analysis-options).\n\n| Effect | Code | Constant |\n| --- | ---: | --- |\n${
    optionKeys.map((key) => {
      const { value, python, node, name } = constantCell(values, enums, declarations, options, key, "OPTION");
      const effect = effects[key] ?? `Restricts to the \`${dashed(key.slice(8))}\` dialect`;
      if (effect.includes("undefined")) throw new Error(key);
      return `| ${effect} | ${value} | :n[${python} / ${node} / ${node} / ${name}] |`;
    }).join("\n")
  }\n`);

  // The flags of generation are fields of its options, but bits in C.
  const generationFlags = {
    EXCLUDE_DUALS: "Leaves out the duals",
    EXCLUDE_PREVERB_VARIANTS: "Leaves out the variants of the preverb of a compound",
    EXHAUSTIVE: "Returns all that analysis recognizes",
  };
  const generationKeys = [...values.keys()].filter((name) =>
    /^MORPHEUS_GENERATION_E/.test(name)
  ).map((name) => name.slice("MORPHEUS_GENERATION_".length));
  const wasmTypes = await read("bindings/js/wasm/index.d.ts");
  page.push(`## Generation options {#generation-options}\n\nFields of the options of [generation](/guide/generation), beside its filters; in C, bits of the field \`flags\`.\n\n| Effect | Code in C | Name |\n| --- | ---: | --- |\n${
    generationKeys.map((key) => {
      const python = key.toLowerCase();
      const js = camel(key);
      if (generationFlags[key] === undefined) throw new Error(`no effect for ${key}`);
      if (!types.includes(`    ${python}: bool`)) throw new Error(`Python: no ${python}`);
      if (!declarations.includes(`${js}?: boolean`)) throw new Error(`Node.js: no ${js}`);
      if (!wasmTypes.includes(`${js}?: boolean`)) throw new Error(`WebAssembly: no ${js}`);
      return `| ${generationFlags[key]} | ${values.get(`MORPHEUS_GENERATION_${key}`)} | :n[${python} / ${js} / MORPHEUS_GENERATION_${key}] |`;
    }).join("\n")
  }\n`);

  const language = ["Language", "LANGUAGE", "Language", "MorpheusLanguage"];
  page.push(`## Languages\n\nItalian is in the engine, but none of the datasets that the packages acquire holds it.\n\n| Language | Code | Constant |\n| --- | ---: | --- |\n${
    keysOf("LANGUAGE").map((key) => {
      const cell = constantCell(values, enums, declarations, language, key, "LANGUAGE");
      return `| ${pascal(key)} | ${cell.value} | :n[${cell.python} / ${cell.node} / ${cell.name}] |`;
    }).join("\n")
  }\n`);

  // Scansion: the meters have constants in every language; the other values
  // are names in Python and Node.js, and constants in WebAssembly and C.
  const wasmDeclarations = await read("bindings/js/wasm/index.d.ts");
  // Each check reads its own declaration, so that a name missing from one
  // list is not found in another.
  const wasmBlock = (object) => {
    const block = wasmDeclarations.match(
      new RegExp(`export const ${object}: Readonly<\\{([\\s\\S]*?)\\}>;`))?.[1];
    if (block === undefined) throw new Error(`WebAssembly: no ${object}`);
    return new Map([...block.matchAll(/(\w+): (\d+)/g)]
      .map(([, key, value]) => [key, BigInt(value)]));
  };
  const nodeNames = (type) => {
    const block = declarations.match(
      new RegExp(`export type ${type} =([\\s\\S]*?);`))?.[1];
    if (block === undefined) throw new Error(`Node.js: no ${type}`);
    return block.match(/"[^"]+"/g).map((name) => name.slice(1, -1));
  };
  const same = (one, other) =>
    one.length === other.length && one.every((item) => other.includes(item));
  const meter = ["Meter", "METER", "Meter", "MorpheusMeter"];
  const meterKeys = keysOf("METER");
  const wasmMeters = wasmBlock("MorpheusMeter");
  if (wasmMeters.size !== meterKeys.length) throw new Error("WebAssembly: MorpheusMeter");
  if (!same(nodeNames("MorpheusMeterName"), meterKeys.filter((key) => key !== "NONE").map(dashed))) {
    throw new Error("Node.js: MorpheusMeterName");
  }
  const scansion = [`## Scansion {#scansion}\n\nThe values of a [scansion](/guide/scansion) and of its syllables, which [Fields](/reference/fields#scansion) describes. They need libmorpheus 0.9.0. Here code 0 is a name, \`unknown\` or \`none\`; only a scansion without a meter has ${"`None`"} in Python and \`null\` in Node.js.\n\n:in[python node]{Python and Node.js have no constants for the quantities, the evidence, the weights and the flags of a syllable: compare their names.}\n\n### Meter\n\n| Name | Code | Constant |\n| --- | ---: | --- |\n${
    meterKeys.map((key) => {
      const cell = constantCell(values, enums, declarations, meter, key, "METER");
      const wasm = `MorpheusMeter.${pascal(key)}`;
      if (wasmMeters.get(pascal(key)) !== cell.value) throw new Error(`WebAssembly: ${wasm}`);
      return `| ${key === "NONE" ? "none" : `\`${dashed(key)}\``} | ${cell.value} | :n[${cell.python} / ${cell.node} / ${wasm} / ${cell.name}] |`;
    }).join("\n")
  }\n`];
  const named = [
    ["Quantity", "QUANTITY", "MorpheusQuantity", "QUANTITY_NAMES", "One value."],
    ["Evidence", "EVIDENCE", "MorpheusEvidence", "EVIDENCE_NAMES", "One value: what the quantity rests on."],
    ["Weight", "WEIGHT", "MorpheusWeight", "WEIGHT_NAMES", "One value; `none` for a syllable that is not heard."],
    ["Syllable flags", "SYLLABLE", "MorpheusSyllableFlag", "SYLLABLE_FLAG_NAMES", "A mask: a tuple in Python and an array in Node.js."],
  ];
  for (const [title, prefix, wasmObject, pythonNames, introduction] of named) {
    const names = types.match(new RegExp(`^${pythonNames} = \\(([\\s\\S]*?)\\)$`, "m"))?.[1].match(/"[^"]+"/g)
      ?.map((name) => name.slice(1, -1));
    if (!names) throw new Error(`Python: ${pythonNames}`);
    const keys = keysOf(prefix);
    if (names.length !== keys.length) throw new Error(`Python: ${pythonNames} has ${names.length} names`);
    if (!same(nodeNames(`${wasmObject}Name`), keys.map(dashed))) throw new Error(`Node.js: ${wasmObject}Name`);
    const wasmValues = wasmBlock(wasmObject);
    if (wasmValues.size !== keys.length) throw new Error(`WebAssembly: ${wasmObject}`);
    const rows = keys.map((key) => {
      const name = `MORPHEUS_${prefix}_${key}`;
      const value = values.get(name);
      const index = prefix === "SYLLABLE" ? value.toString(2).length - 1 : Number(value);
      if (names[index] !== dashed(key)) throw new Error(`Python: ${pythonNames} has no ${dashed(key)}`);
      const wasm = `${wasmObject}.${pascal(key)}`;
      if (wasmValues.get(pascal(key)) !== value) throw new Error(`WebAssembly: ${wasm}`);
      return `| \`${dashed(key)}\` | ${value} | :n[— / — / ${wasm} / ${name}] |`;
    });
    scansion.push(`### ${title}\n\n${introduction}\n\n| Name | Code | Constant |\n| --- | ---: | --- |\n${rows.join("\n")}\n`);
  }
  page.push(scansion.join("\n"));

  const statuses = header.match(/typedef enum \{\n([\s\S]*?)\} morpheus_status;/)[1]
    .matchAll(/MORPHEUS_(\w+)=(\d+)/g);
  const python = enums.get("Status");
  page.push(`## Statuses\n\nThe reasons of a failure, described in [Errors](/guide/errors).\n\n| Code | Constant |\n| ---: | --- |\n${
    [...statuses].map(([, key, value]) => {
      if (python.get(key) !== BigInt(value)) throw new Error(`Python: Status.${key}`);
      if (!declarations.includes(`readonly ${pascal(key)}: ${value}`)) throw new Error(`Node.js: ${key}`);
      return `| ${value} | :n[Status.${key} / MorpheusStatus.${pascal(key)} / MORPHEUS_${key}] |`;
    }).join("\n")
  }`);
  await writeFile(new URL("reference/values.md", CONTENT), `${page.join("\n")}\n`);

  // Flags ------------------------------------------------------------------
  const listed = [...types.match(/MORPH_FLAG_NAMES = \(([\s\S]*?)\n\)/)[1].matchAll(/"([\w-]+)"/g)]
    .map(([, name]) => name);
  const count = Number(values.get("MORPHEUS_MORPH_FLAG_COUNT"));
  const flags = keysOf("MORPH_FLAG").filter((key) => !/^(COUNT|CAPACITY)$/.test(key));
  if (flags.length !== count || listed.length !== count) {
    throw new Error(`${flags.length} flags in C and ${listed.length} in Python, not ${count}`);
  }
  for (const name of Object.keys(FLAGS)) {
    if (!listed.includes(name)) throw new Error(`no flag ${name}`);
  }
  const greek = (beta) => convert(beta, "beta-code", "greek");
  const rows = flags.map((key) => {
    const index = Number(values.get(`MORPHEUS_MORPH_FLAG_${key}`));
    const name = listed[index];
    if (!declarations.includes(`"${name}"`)) throw new Error(`Node.js: no flag ${name}`);
    if (FLAGS[name] === undefined) throw new Error(`flags.mjs: no meaning for ${name}`);
    const [meaning, form, lemma, language] = FLAGS[name];
    const show = language === "latin" ? (word) => `*${word.replace(/#\d+$/, "")}*` : greek;
    const shown = form === undefined
      ? "–"
      : form === lemma
      ? show(form)
      : `${show(form)}, from ${show(lemma)}`;
    return [name, index, key, meaning, shown];
  });
  await writeFile(
    new URL("reference/morphology-flags.md", CONTENT),
    `${
      front(
        "Morphology flags",
        `The ${count} flags that an analysis or a generated form can carry, such as an augment, a preverb variant, or a movable nu, with their meanings, their indexes, and examples.`,
      )
    }
An analysis and a generated form carry flags that say how the form is made: its augment, the variant of its preverb, its accent, the register of its stem. There are ${count} of them, and a form has those of its preverb, augment, stem, and ending together. This page is generated from the C header.

:n[morph_flags / morphFlags / morphFlags / morph_flags] gives them by name in Python and Node.js. In WebAssembly, in C, and in the raw records, it is a set of bits on ${values.get("MORPHEUS_MORPH_FLAG_CAPACITY")} bytes: flag *n* is bit \`1 << (n % 8)\` of byte \`n / 8\`. [Reading an analysis](/guide/reading-an-analysis#flags) shows how to test one in each language.

[The limits of the flags](#limits) are below the table. The examples are forms that the analysis flags so, with their lemmas. A dash means that this documentation has none to give: most of these flags come from the engine, and were on no analysis made with the published data. The data, not the library, decide which stems carry a flag such as \`late\` or \`rare\`.

| Flag | Index | Meaning | Example |
| --- | ---: | --- | --- |
${rows.map(([name, index, , meaning, shown]) => `| \`${name}\` | ${index} | ${meaning} | ${shown} |`).join("\n")}

::: for c
The constant of a flag is its name in capitals after \`MORPHEUS_MORPH_FLAG\`: \`MORPHEUS_MORPH_FLAG_NU_MOVABLE\`. ${
      rows.filter(([name, , key]) => dashed(key) !== name)
        .map(([name, , key]) => `\`${name}\` is \`…_${key}\``).join(", and ")
    }.
:::

## What the flags do not say {#limits}

The flags are clues from the data, and from the way in which the engine found the form. They do not describe it in full.

**An absent flag denies nothing.** When several entries of a lemma give the same form with the same features, analysis makes one reading of them. The ordinary form, without a dialect, stands alone, and the flags of the others are left out. Otherwise, the reading keeps a flag if it is true in each of its dialects.

**Look at all the readings of a form.** εἶπον has readings with \`has-augment\`, and others with \`unaugmented\`.

| Flag | Limit |
| --- | --- |
| \`has-augment\`, \`unaugmented\` | A past indicative may have neither, when the data give the form with its augment: ᾔει, ἐπέθεσαν. A few rare readings have both. |
| \`reduplication\` | πεφίληκα has it, and λέλυκα, whose stem is in the data, does not. Generation does not give it to the perfects. Some aorists have it: ἤγαγον. Find the perfects by their tense. |
| \`has-preverb\` | Many Latin compounds have it on none of their generated forms: do not use it to find them. |
| \`raw-preverb\`, \`elided-preverb\` | Generation gives them to few Greek forms, and analysis to many more. ἀμφέβαλε has the second in both. |
| \`apocope\`, \`dissimilation\`, \`unaspirated-preverb\` | Before data 0.7.0, analysis did not give them to 57 entries. The Greek data of 0.7.0 need the library 0.11.0. |
| \`enclitic\` | The data give it to νῦν, by mistake. |

[The contract of the library](https://github.com/defense-humanites/libmorpheus/blob/main/docs/public-api.md#what-the-flags-do-not-say) has the rules in full. A correction of the data or of the engine often changes a flag: compare them apart when you [upgrade](/guide/upgrading#compare-your-results).
`,
  );

  // Versions ---------------------------------------------------------------
  await writeFile(
    new URL("reference/versions.md", CONTENT),
    `${
      front(
        "Versions and compatibility",
        "The versions this documentation describes, how the packages and the native library are versioned, and what a new version may change.",
      )
    }
The native library and each package have a version of their own. This page gives the versions this documentation describes, with which all its examples are run, and what each declares.

| Package | Version | Declares |
| --- | --- | --- |
| Native library | ${VERSIONS.native} | C ABI ${VERSIONS.abi} |
| \`libmorpheus\` on PyPI | ${VERSIONS.python} | Native ${VERSIONS.native}, C ABI ${VERSIONS.abi} |
| \`@libmorpheus/node\` on npm | ${VERSIONS.node} | Native ${VERSIONS.native}, C ABI ${VERSIONS.abi}, data ${VERSIONS.nodeData} |
| \`@libmorpheus/wasm\` on npm and JSR | ${VERSIONS.wasm} | Native ${VERSIONS.native}, compiled in, C ABI ${VERSIONS.abi} |
| \`@libmorpheus/data\` on npm and JSR | ${VERSIONS.data} | Pinned revisions of both datasets |

## What a binding declares

The Python and Node.js packages hold no native library: each declares the release it was qualified with, which its setup command acquires, and the version of the C ABI it needs, which it checks when it loads a library. The WebAssembly module has the native library compiled in.:in[python node wasm]{ When the program runs, :n[__version__ / MORPHEUS_NODE_VERSION / MORPHEUS_WASM_VERSION / MORPHEUS_ABI_VERSION] gives the version of the package.}:in[c]{ When the program runs, \`morpheus_abi_version()\` gives the ABI of the library that it has loaded, and \`MORPHEUS_ABI_VERSION\` that of the header with which it was compiled.}

A package may load another native release of the same ABI, but an option that a later release added needs that release: the one that leaves out the variants of a preverb needs 0.6.0.

## Cite and report

[Publish your results](/guide/publish-your-results) covers this in full, with the references to cite. In a publication, give what another reader needs to obtain the same analyses: the version of the native library, the dataset, its revision and its [corrections](/guide/stem-data#corrections), and the options. The commands write the first in \`MORPHEUS-NATIVE.json\`, beside the library, and the others in \`MORPHEUS-DATA.json\`, beside the data. For example:

> libmorpheus ${VERSIONS.native}, with the Alpheios stem library at revision 4632415, with the corrections of @libmorpheus/data ${VERSIONS.data}; accents ignored when a form had no analysis.

For Morpheus itself, cite Gregory Crane, “Generating and Parsing Classical Greek”, *Literary and Linguistic Computing* 6.4 (1991), pp. 243–245.

## What a version may change

- **The C ABI.** Within ABI ${VERSIONS.abi}, functions and constants may be added; none is removed or given another meaning, and the records keep their layout. Any other change makes a new ABI.
- **Before 1.0.0.** A minor version may change results or the interface of a package. A patch version corrects a defect, and is not meant to change either. The [changelog](https://github.com/defense-humanites/libmorpheus/blob/main/CHANGELOG.md) lists the changes of the native library, and the [releases](https://github.com/defense-humanites/libmorpheus/releases) those of each package. [Upgrading](/guide/upgrading) says what the last one changes, and how to compare your results.
- **Generation** is experimental: what it returns for a lemma may still change from one minor version to the next.
- **The stem libraries** are pinned to a revision, which a new version of a package may move, and corrected as they are acquired: the analyses then change with the data, not with the code. The receipt that each acquisition writes gives the revision and the corrections.
`,
  );

  // C API ------------------------------------------------------------------
  await writeFile(new URL("c/api.md", CONTENT), cApi(header, compat));
}

/** A comment of the header in Markdown. */
function prose(comment) {
  const text = comment.replace(/^\/\*\*+/, "").replace(/\*\/$/, "")
    .split("\n").map((line) => line.replace(/^\s*\* ?/, "").trim()).join("\n").trim();
  return text.split(/\n\n+/).map((paragraph) => {
    const line = paragraph.replace(/\n/g, " ").trim()
      .replace(/@p (\w+)/g, "`$1`")
      .replace(/(^|[\s(])(morpheus_\w+(?:\(\))?|MORPHEUS_\w+|NULL|NUL|struct_size|result_limit|buffer_size|options|\*\w+|config->\w+)(?=[\s.,;:)]|$)/g, (whole, before, name) =>
        name === "NUL" || name === "options" ? whole : `${before}\`${name}\``)
      .replace("<stemlib_path>/gener.index", "`<stemlib_path>/gener.index`");
    return line.startsWith("@warning ")
      ? `::: warning\n${line.slice(9)}\n:::`
      : line;
  }).join("\n\n");
}

const FUNCTION_GROUPS = [
  ["Library", /^morpheus_(abi_version|analysis_size|generation_size|scansion_size|syllable_size|status_message)$/],
  ["Contexts", /^morpheus_(open|open_path|close)$/],
  ["Analysis", /^morpheus_(analyze|result_\w+)$/],
  ["Generation", /^morpheus_(generate|generation_result_\w+)$/],
  ["Scansion", /^morpheus_scan$|^morpheus_scansion_result_\w+$/],
];

function cApi(header, compat) {
  const functions = [...header.matchAll(
    /(\/\*\*(?:(?!\*\/)[\s\S])*\*\/)\nMORPHEUS_API ([\s\S]*?);/g,
  )].map(([, comment, declaration]) => ({
    comment,
    declaration: `${declaration};`,
    name: declaration.match(/(morpheus_\w+)\(/)[1],
  }));
  const declared = header.match(/^MORPHEUS_API /gm).length;
  if (functions.length !== declared) {
    throw new Error(`${functions.length} documented functions of ${declared}`);
  }
  const out = [
    front(
      "C API",
      "Every function, structure, and type of morpheus.h, with the comments of the header, and the declarations of the compatibility API.",
    ),
    `The functions and structures of \`<morpheus/morpheus.h>\`, with the comments of the header, from which this page is generated. The enumerations and masks are in [Values and codes](/reference/values) and [Morphology flags](/reference/morphology-flags). [Memory and ownership](/c/memory-and-ownership) says who frees what, and [Errors](/guide/errors) what each status means.\n`,
  ];
  const placed = new Set();
  for (const [title, pattern] of FUNCTION_GROUPS) {
    out.push(`## ${title}\n`);
    for (const { name, comment, declaration } of functions) {
      if (!pattern.test(name)) continue;
      placed.add(name);
      out.push(`### \`${name}()\` {#${name}}\n\n\`\`\`c\n${declaration}\n\`\`\`\n\n${prose(comment)}\n`);
    }
  }
  for (const { name } of functions) {
    if (!placed.has(name)) throw new Error(`${name} has no group in the C API page`);
  }
  out.push("## Structures\n");
  for (const [, comment, body, name] of header.matchAll(
    /(\/\*\*(?:(?!\*\/)[\s\S])*\*\/)\ntypedef struct \{\n([\s\S]*?)\n\} (\w+);/g,
  )) {
    out.push(
      `### \`${name}\` {#${name}}\n\n${prose(comment)}\n\n\`\`\`c\ntypedef struct {\n${body}\n} ${name};\n\`\`\`\n`,
    );
  }
  const capacity = (name) => header.match(new RegExp(`#define ${name} (.+)`))[1];
  out.push(`## Capacities and limits

\`\`\`c
${
    [
      "MORPHEUS_ABI_VERSION",
      "MORPHEUS_TEXT_CAPACITY",
      "MORPHEUS_DOMAIN_CAPACITY",
      "MORPHEUS_MORPH_FLAG_COUNT",
      "MORPHEUS_MORPH_FLAG_CAPACITY",
      "MORPHEUS_GENERATION_OPTIONS_VERSION",
      "MORPHEUS_GENERATION_DEFAULT_LIMIT",
      "MORPHEUS_GENERATION_MAX_LIMIT",
      "MORPHEUS_SCANSION_OPTIONS_VERSION",
      "MORPHEUS_SCANSION_DEFAULT_LIMIT",
      "MORPHEUS_SCANSION_MAX_LIMIT",
      "MORPHEUS_SCANSION_TEXT_CAPACITY",
    ].map((name) => `#define ${name} ${capacity(name)}`).join("\n")
  }
\`\`\`

## Truncated fields

The bits of the mask that the \`…_truncated_fields()\` functions return:

\`\`\`c
${[...constants(header)].filter(([name]) => name.startsWith("MORPHEUS_TRUNCATED_")).map(([name, value]) => `#define ${name} ${value}u`).join("\n")}
\`\`\`

The flags of generation are in [Values and codes](/reference/values#generation-options).
`);
  const scansion = (name) => header.match(new RegExp(`typedef enum \\{\\n(?:(?!\\n\\})[\\s\\S])*\\n\\} ${name};`))[0];
  out.push(`## Constants of scansion

These belong to \`morpheus_scan()\`, which [Scansion](/guide/scansion) presents.

\`\`\`c
${
    ["morpheus_meter", "morpheus_quantity", "morpheus_evidence", "morpheus_weight"].map(scansion).join("\n\n")
  }

${
    header.match(/(?:\/\*\*(?:(?!\*\/)[\s\S])*\*\/\n)#define MORPHEUS_(?:SCAN_SPELLING_ONLY|SYLLABLE_\w+) .+/g).join("\n")
  }
\`\`\`
`);
  const declarations = compat.slice(
    compat.indexOf("typedef struct morpheus_compat_output"),
    compat.lastIndexOf("#ifdef __cplusplus"),
  ).replace(/MORPHEUS_API /g, "").trim();
  out.push(`## Compatibility API\n\n\`<morpheus/compat.h>\` gives the text output of the historical \`cruncher\`, as [cruncher and the compatibility API](/c/cruncher) explains. It is deprecated since 0.11.0.\n\n\`\`\`c\n${declarations}\n\`\`\``);
  return `${out.join("\n")}\n`;
}
