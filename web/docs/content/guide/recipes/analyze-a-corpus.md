---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Analyze a corpus"
description: "From a directory of texts to one table: several contexts at once, one dictionary for all the files, the list of the words without analysis, and what to keep to do it again."
keywords: "corpus, batch, bulk, directory, folder, files, TEI, XML, pandas, spreadsheet, unknown words, parallel"
---

# Analyze a corpus

This recipe analyzes all the texts of a directory. It writes one table, with the file of each word, and the list of the words without analysis, the most frequent first. It analyzes each distinct word once, on several contexts.

It takes the function of [Annotate a text](/guide/recipes/annotate-a-text) a step further, and explains only what changes.:in[python node]{ It opens its own contexts, and is a whole program.}:in[wasm]{ It is a whole program. One instance of the module does one thing at a time: to use several cores, [start a worker for each](/wasm/servers#several-cores).}:in[c]{ **Its programs are not written in C**: they show in Python. In C, the threads of [Contexts and threads](/guide/contexts) take the place of the pool.}

## The texts

One file for each text, in UTF-8, in a directory `texts`. Here are two, to try the program:

```python
from pathlib import Path

Path("texts").mkdir(exist_ok=True)
Path("texts/iliad.txt").write_text(
    "μῆνιν ἄειδε θεὰ Πηληϊάδεω Ἀχιλῆος οὐλομένην, ἣ μυρί’ Ἀχαιοῖς",
    encoding="utf-8",
)
Path("texts/odyssey.txt").write_text(
    "ἄνδρα μοι ἔννεπε Μοῦσα πολύτροπον, ὃς μάλα πολλὰ βλα[",
    encoding="utf-8",
)
```

```js
import { mkdir, writeFile } from "node:fs/promises";

await mkdir("texts", { recursive: true });
await writeFile(
  "texts/iliad.txt",
  "μῆνιν ἄειδε θεὰ Πηληϊάδεω Ἀχιλῆος οὐλομένην, ἣ μυρί’ Ἀχαιοῖς",
);
await writeFile(
  "texts/odyssey.txt",
  "ἄνδρα μοι ἔννεπε Μοῦσα πολύτροπον, ὃς μάλα πολλὰ βλα[",
);
```

**From TEI**, take the text of the body alone, without the notes and the apparatus, whose words are not the author's. The elements to leave out depend on the edition: look at a page of the result before you go on.

```python
import xml.etree.ElementTree as ET

TEI = "{http://www.tei-c.org/ns/1.0}"
LEFT_OUT = {TEI + name for name in ("note", "app", "bibl", "speaker")}


def text_of(element):
    """The text of an element, without that of the elements left out."""
    parts = [element.text or ""]
    for child in element:
        if child.tag not in LEFT_OUT:
            parts.append(text_of(child))
        parts.append(child.tail or "")
    return "".join(parts)


edition = ET.fromstring(
    '<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>'
    "<l>μῆνιν ἄειδε<note>v.l.</note> θεὰ</l></body></text></TEI>"
)
print(text_of(edition.find(f".//{TEI}body")))
# → μῆνιν ἄειδε θεὰ
```

## The program

```python
import csv
import json
import re
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from greek_conversion import convert
from libmorpheus import AnalysisOption, Language, Library

THREADS = 4
WORD = re.compile(r"\w+[’᾽᾿']?")
COLUMNS = ["file", "n", "word", "accents", "lemma", "pos", "case", "tense"]


def readings(context, word):
    """Whether the accents were followed, and the rows of a word."""
    form = convert(word, "greek", "beta-code")
    analyses = context.analyze(form)
    accents = "yes" if analyses else "no"
    if not analyses:
        analyses = context.analyze(form, AnalysisOption.IGNORE_ACCENTS)
    likely = [a for a in analyses if "-" not in a.lemma] or analyses
    rows = dict.fromkeys(
        (
            convert(a.lemma.rstrip("0123456789#"), "beta-code", "greek"),
            a.part_of_speech, "/".join(a.grammatical_cases), a.tense,
        )
        for a in likely
    )
    return accents if rows else "", list(rows)


def words_of(path):
    text = path.read_text(encoding="utf-8")
    return WORD.findall(unicodedata.normalize("NFC", text))


files = sorted(Path("texts").glob("*.txt"))
texts = {path: words_of(path) for path in files}
distinct = sorted({word for words in texts.values() for word in words})

native = Path("morpheus-native")
receipt = json.loads((native / "MORPHEUS-NATIVE.json").read_text())
known = {}
with Library(native / receipt["libraryPath"]) as library:

    def analyze(part):
        # A context for each thread, open for all its words
        with library.context("morpheus-data", Language.GREEK) as greek:
            return [(word, readings(greek, word)) for word in part]

    parts = [distinct[start::THREADS] for start in range(THREADS)]
    with ThreadPoolExecutor(THREADS) as pool:
        for part in pool.map(analyze, parts):
            known.update(part)

unknown = Counter()
with open("corpus.csv", "w", encoding="utf-8-sig", newline="") as file:
    table = csv.writer(file)
    table.writerow(COLUMNS)
    for path, words in texts.items():
        for n, word in enumerate(words, 1):
            accents, rows = known[word]
            if not rows:
                unknown[word] += 1
            for row in rows or [("",) * 4]:
                table.writerow([path.stem, n, word, accents, *row])

with open("unknown.csv", "w", encoding="utf-8-sig", newline="") as file:
    csv.writer(file).writerows([("word", "count"), *unknown.most_common()])

total = sum(map(len, texts.values()))
print(len(texts), "texts,", total, "words,", len(distinct), "distinct")
print(unknown.total(), "without analysis:", *unknown)
# → 2 texts, 18 words, 18 distinct
# → 1 without analysis: βλα
```

```js [node]
import { readdir, readFile, writeFile } from "node:fs/promises";
import { convert } from "@humanities/greek-conversion";
import {
  MorpheusLanguage,
  MorpheusLibrary,
  MorpheusAnalysisOption,
} from "@libmorpheus/node";
import { nativeLibraryPath } from "@libmorpheus/node/native";

const CONTEXTS = 4;
const WORD = /[\p{L}\p{M}]+[’᾽᾿']?/gu;
const COLUMNS = [
  "file", "n", "word", "accents", "lemma", "pos", "case", "tense",
];

/** Whether the accents were followed, and the rows of a word. */
async function readings(context, word) {
  const form = convert(word, "greek", "beta-code");
  let analyses = await context.analyze(form);
  const accents = analyses.length > 0 ? "yes" : "no";
  if (analyses.length === 0) {
    analyses = await context.analyze(
      form,
      MorpheusAnalysisOption.IgnoreAccents,
    );
  }
  const likely = analyses.filter((a) => !a.lemma.includes("-"));
  const rows = (likely.length > 0 ? likely : analyses).map((a) =>
    [
      convert(a.lemma.replace(/#?\d+$/, ""), "beta-code", "greek"),
      a.partOfSpeech, a.grammaticalCases.join("/"), a.tense,
    ].join()
  );
  return {
    accents: rows.length > 0 ? accents : "",
    rows: [...new Set(rows)],
  };
}

const texts = new Map();
for (const name of (await readdir("texts")).sort()) {
  if (!name.endsWith(".txt")) continue;
  const text = (await readFile(`texts/${name}`, "utf8")).normalize("NFC");
  texts.set(name.slice(0, -4), text.match(WORD) ?? []);
}
const distinct = [...new Set([...texts.values()].flat())];

const library = new MorpheusLibrary(nativeLibraryPath("morpheus-native"));
const known = new Map();
const waiting = [...distinct];
await Promise.all(Array.from({ length: CONTEXTS }, async () => {
  // Each context takes the next word when it is done with one
  const greek = library.createContext(
    "morpheus-data",
    MorpheusLanguage.Greek,
  );
  while (waiting.length > 0) {
    const word = waiting.pop();
    known.set(word, await readings(greek, word));
  }
  await greek.close();
}));
library.close();

const unknown = new Map();
const table = [COLUMNS.join()];
for (const [file, words] of texts) {
  for (const [index, word] of words.entries()) {
    const { accents, rows } = known.get(word);
    if (rows.length === 0) unknown.set(word, (unknown.get(word) ?? 0) + 1);
    for (const row of rows.length > 0 ? rows : [",,,"]) {
      table.push([file, index + 1, word, accents, row].join());
    }
  }
}
const list = [...unknown].sort(([, a], [, b]) => b - a);
await writeFile("corpus.csv", `\uFEFF${table.join("\r\n")}\r\n`);
await writeFile(
  "unknown.csv",
  `\uFEFF${["word,count", ...list].join("\r\n")}\r\n`,
);

const total = [...texts.values()].flat().length;
const count = list.reduce((sum, [, times]) => sum + times, 0);
console.log(
  `${texts.size} texts, ${total} words, ${distinct.length} distinct`,
);
console.log(count, "without analysis:", ...list.map(([word]) => word));
// → 2 texts, 18 words, 18 distinct
// → 1 without analysis: βλα
```

```js [wasm]
import { readdir, readFile, writeFile } from "node:fs/promises";
import { convert } from "@humanities/greek-conversion";
import { createMorpheus, MorpheusLanguage } from "@libmorpheus/wasm";
import { nameMorpheusAnalysis } from "@libmorpheus/wasm/names";

const WORD = /[\p{L}\p{M}]+[’᾽᾿']?/gu;
const COLUMNS = [
  "file", "n", "word", "accents", "lemma", "pos", "case", "tense",
];

const morpheus = await createMorpheus();
const greek = morpheus.open({
  stemlib: morpheus.mountDirectory("morpheus-data"),
  language: MorpheusLanguage.Greek,
});

/** Whether the accents were followed, and the rows of a word. */
function readings(word) {
  const form = convert(word, "greek", "beta-code");
  let analyses = greek.analyze(form);
  const accents = analyses.length > 0 ? "yes" : "no";
  if (analyses.length === 0) {
    analyses = greek.analyze(form, { ignoreAccents: true });
  }
  const likely = analyses.filter((a) => !a.lemma.includes("-"));
  const named = (likely.length > 0 ? likely : analyses)
    .map(nameMorpheusAnalysis);
  const rows = named.map((a) =>
    [
      convert(a.lemma.replace(/#?\d+$/, ""), "beta-code", "greek"),
      a.partOfSpeech, a.grammaticalCases.join("/"), a.tense,
    ].join()
  );
  return {
    accents: rows.length > 0 ? accents : "",
    rows: [...new Set(rows)],
  };
}

const texts = new Map();
for (const name of (await readdir("texts")).sort()) {
  if (!name.endsWith(".txt")) continue;
  const text = (await readFile(`texts/${name}`, "utf8")).normalize("NFC");
  texts.set(name.slice(0, -4), text.match(WORD) ?? []);
}
const distinct = [...new Set([...texts.values()].flat())];
const known = new Map(distinct.map((word) => [word, readings(word)]));
greek.close();

const unknown = new Map();
const table = [COLUMNS.join()];
for (const [file, words] of texts) {
  for (const [index, word] of words.entries()) {
    const { accents, rows } = known.get(word);
    if (rows.length === 0) unknown.set(word, (unknown.get(word) ?? 0) + 1);
    for (const row of rows.length > 0 ? rows : [",,,"]) {
      table.push([file, index + 1, word, accents, row].join());
    }
  }
}
const list = [...unknown].sort(([, a], [, b]) => b - a);
await writeFile("corpus.csv", `\uFEFF${table.join("\r\n")}\r\n`);
await writeFile(
  "unknown.csv",
  `\uFEFF${["word,count", ...list].join("\r\n")}\r\n`,
);

const total = [...texts.values()].flat().length;
const count = list.reduce((sum, [, times]) => sum + times, 0);
console.log(
  `${texts.size} texts, ${total} words, ${distinct.length} distinct`,
);
console.log(count, "without analysis:", ...list.map(([word]) => word));
// → 2 texts, 18 words, 18 distinct
// → 1 without analysis: βλα
```

- **The column `accents`** says `no` when the word was found only [without its accents](/guide/analysis-options#accents): take these readings as less certain. It is empty for a word without analysis.
- **The distinct words** are far fewer than the words: a quarter of them in a text of 100,000 words, and less in a larger corpus.
- **A word of several readings has several rows**, under one file and one number. Count the words, and not the rows.

For Latin, open the contexts on `latin-data`, with `Language.LATIN`:in[node wasm]{ (`MorpheusLanguage.Latin`)}, and take the function of [Annotate a text](/guide/recipes/annotate-a-text#latin), which has no conversion.

## Read the unknown words first

`unknown.csv` is the quickest way to a better table. Its first lines are often not rare words, but one cause that comes back:

- **a sign that stayed in the words**: a hyphen at the end of a line, a bracket, a number;
- **a spelling** of the edition: iota adscript, no accents, capitals;
- **names**, which the dictionaries lack.

Correct the first two in the text or in the program, and run it again. [Troubleshooting](/guide/troubleshooting#a-word-has-no-analysis) goes through the causes, and [Coverage](/guide/coverage) gives the share to expect by genre.

## Keep what made the table

Copy beside `corpus.csv` the two receipts, `MORPHEUS-NATIVE.json` and `MORPHEUS-DATA.json`, which name the versions, the data, and their corrections, with the program itself. [Publish your results](/guide/publish-your-results) says what to write from them.
