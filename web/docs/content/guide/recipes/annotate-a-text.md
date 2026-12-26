---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Annotate a text"
description: "From a text to a table, in CSV, of its words, their lemmas, and their grammar, for a spreadsheet or a statistics program; and a first choice between the lemmas."
keywords: "annotation, annotate, tagging, tagger, POS tagging, part of speech, tokenize, spreadsheet, Excel, pandas, R, dataset, export, disambiguation"
---

# Annotate a text

This recipe makes a table of the words of a text, with their lemmas and their grammar, which a spreadsheet, R, or pandas can read. It then chooses a lemma for some of the words that have several.

It goes on from the program of [Getting started](/guide/getting-started#analyze-a-form), which opens `greek`, and needs [greek-conversion](/guide/greek-text#convert-a-text). [Lemmatize a text](/guide/recipes/lemmatize-a-text) explains its first steps, and how to read the text from a file.:in[wasm]{ The names come from [`@libmorpheus/wasm/names`](/wasm/module-and-data#names-for-the-codes).}:in[c]{ **Its programs are not written in C**, which has no such library: they show in Python. On a text in Beta Code, the steps are the same, and [Lemmatize a text](/guide/recipes/lemmatize-a-text) has the loop for Latin.}

## The table

Each reading of a word takes a row, so that a word may have several, under the same number. Two analyses that differ only by what the table leaves out, such as a quantity, give one row. The compounds that the engine made up by itself are left out when there is anything else.

```python
import csv
import re
import unicodedata
from functools import cache
from pathlib import Path

from greek_conversion import convert
from libmorpheus import AnalysisOption

WORD = re.compile(r"\w+[’᾽᾿']?")
COLUMNS = [
    "n", "word", "lemma", "pos", "person", "number", "gender", "case",
    "tense", "mood", "voice",
]


@cache  # a text repeats its words
def readings(word):
    form = convert(word, "greek", "beta-code")
    analyses = greek.analyze(form)
    if not analyses:
        analyses = greek.analyze(form, AnalysisOption.IGNORE_ACCENTS)
    likely = [a for a in analyses if "-" not in a.lemma] or analyses
    rows = dict.fromkeys(
        (
            convert(a.lemma.rstrip("0123456789#"), "beta-code", "greek"),
            a.part_of_speech, a.person, a.grammatical_number,
            "/".join(a.genders), "/".join(a.grammatical_cases),
            a.tense, a.mood, "/".join(a.voices),
        )
        for a in likely
    )
    # A word without analysis keeps a row, empty
    return list(rows) or [("",) * 9]


# The beginning of the Anabasis
text = unicodedata.normalize("NFC", """
Δαρείου καὶ Παρυσάτιδος γίγνονται παῖδες δύο, πρεσβύτερος μὲν Ἀρταξέρξης,
νεώτερος δὲ Κῦρος· ἐπεὶ δὲ ἠσθένει Δαρεῖος καὶ ὑπώπτευε τελευτὴν τοῦ βίου,
ἐβούλετο τὼ παῖδε ἀμφοτέρω παρεῖναι. ὁ μὲν οὖν πρεσβύτερος παρὼν ἐτύγχανε·
Κῦρον δὲ μεταπέμπεται ἀπὸ τῆς ἀρχῆς ἧς αὐτὸν σατράπην ἐποίησε.
""")
words = WORD.findall(text)

with open("anabasis.csv", "w", encoding="utf-8-sig", newline="") as file:
    table = csv.writer(file)
    table.writerow(COLUMNS)
    for n, word in enumerate(words, 1):
        for reading in readings(word):
            table.writerow([n, word, *reading])

lines = Path("anabasis.csv").read_text(encoding="utf-8-sig").splitlines()
print(*lines[:4], *lines[13:18], sep="\n")
# → n,word,lemma,pos,person,number,gender,case,tense,mood,voice
# → 1,Δαρείου,Δαρεῖος,noun,,singular,masculine,genitive,,,
# → 2,καὶ,καί,conjunction,,,,,,,
# → 3,Παρυσάτιδος,Παρύσατις,noun,,singular,feminine,genitive,,,
# → 12,Κῦρος,Κῦρος,noun,,singular,masculine,nominative,,,
# → 12,Κῦρος,κῦρος,noun,,singular,neuter,accusative/nominative/vocative,,,
# → 13,ἐπεὶ,ἐπεί,conjunction,,,,,,,
# → 14,δὲ,δέ,particle,,,,,,,
# → 15,ἠσθένει,ἀσθενέω,verb,third,singular,,,imperfect,indicative,active
```

```js [node]
import { readFile, writeFile } from "node:fs/promises";
import { convert } from "@humanities/greek-conversion";
import { MorpheusAnalysisOption } from "@libmorpheus/node";

const WORD = /[\p{L}\p{M}]+[’᾽᾿']?/gu;
const COLUMNS = [
  "n", "word", "lemma", "pos", "person", "number", "gender", "case",
  "tense", "mood", "voice",
];

async function read(word) {
  const form = convert(word, "greek", "beta-code");
  let analyses = await greek.analyze(form);
  if (analyses.length === 0) {
    analyses = await greek.analyze(
      form,
      MorpheusAnalysisOption.IgnoreAccents,
    );
  }
  const likely = analyses.filter((a) => !a.lemma.includes("-"));
  const rows = (likely.length > 0 ? likely : analyses).map((a) => [
    convert(a.lemma.replace(/#?\d+$/, ""), "beta-code", "greek"),
    a.partOfSpeech, a.person, a.grammaticalNumber, a.genders.join("/"),
    a.grammaticalCases.join("/"), a.tense, a.mood, a.voices.join("/"),
  ]);
  // A word without analysis keeps a row, empty
  if (rows.length === 0) rows.push(Array(9).fill(""));
  return [...new Map(rows.map((row) => [row.join(), row])).values()];
}

// A text repeats its words
const known = new Map();
const readings = (word) => {
  if (!known.has(word)) known.set(word, read(word));
  return known.get(word);
};

// The beginning of the Anabasis
const text = `
Δαρείου καὶ Παρυσάτιδος γίγνονται παῖδες δύο, πρεσβύτερος μὲν Ἀρταξέρξης,
νεώτερος δὲ Κῦρος· ἐπεὶ δὲ ἠσθένει Δαρεῖος καὶ ὑπώπτευε τελευτὴν τοῦ βίου,
ἐβούλετο τὼ παῖδε ἀμφοτέρω παρεῖναι. ὁ μὲν οὖν πρεσβύτερος παρὼν ἐτύγχανε·
Κῦρον δὲ μεταπέμπεται ἀπὸ τῆς ἀρχῆς ἧς αὐτὸν σατράπην ἐποίησε.
`.normalize("NFC");
const words = text.match(WORD);

// No value has a comma or a quotation mark, which CSV would have to quote
const rows = [COLUMNS];
for (const [index, word] of words.entries()) {
  for (const reading of await readings(word)) {
    rows.push([index + 1, word, ...reading]);
  }
}
const csv = rows.map((row) => row.join()).join("\r\n");
await writeFile("anabasis.csv", `\uFEFF${csv}\r\n`);

const lines = (await readFile("anabasis.csv", "utf8")).split("\r\n");
const shown = [...lines.slice(0, 4), ...lines.slice(13, 18)].join("\n");
console.log(shown.replace("\uFEFF", ""));
// → n,word,lemma,pos,person,number,gender,case,tense,mood,voice
// → 1,Δαρείου,Δαρεῖος,noun,,singular,masculine,genitive,,,
// → 2,καὶ,καί,conjunction,,,,,,,
// → 3,Παρυσάτιδος,Παρύσατις,noun,,singular,feminine,genitive,,,
// → 12,Κῦρος,Κῦρος,noun,,singular,masculine,nominative,,,
// → 12,Κῦρος,κῦρος,noun,,singular,neuter,accusative/nominative/vocative,,,
// → 13,ἐπεὶ,ἐπεί,conjunction,,,,,,,
// → 14,δὲ,δέ,particle,,,,,,,
// → 15,ἠσθένει,ἀσθενέω,verb,third,singular,,,imperfect,indicative,active
```

```js [wasm]
import { readFile, writeFile } from "node:fs/promises";
import { convert } from "@humanities/greek-conversion";
import { nameMorpheusAnalysis } from "@libmorpheus/wasm/names";

const WORD = /[\p{L}\p{M}]+[’᾽᾿']?/gu;
const COLUMNS = [
  "n", "word", "lemma", "pos", "person", "number", "gender", "case",
  "tense", "mood", "voice",
];

function read(word) {
  const form = convert(word, "greek", "beta-code");
  let analyses = greek.analyze(form);
  if (analyses.length === 0) {
    analyses = greek.analyze(form, { ignoreAccents: true });
  }
  const likely = analyses.filter((a) => !a.lemma.includes("-"));
  const named = (likely.length > 0 ? likely : analyses)
    .map(nameMorpheusAnalysis);
  const rows = named.map((a) => [
    convert(a.lemma.replace(/#?\d+$/, ""), "beta-code", "greek"),
    a.partOfSpeech, a.person, a.grammaticalNumber, a.genders.join("/"),
    a.grammaticalCases.join("/"), a.tense, a.mood, a.voices.join("/"),
  ]);
  // A word without analysis keeps a row, empty
  if (rows.length === 0) rows.push(Array(9).fill(""));
  return [...new Map(rows.map((row) => [row.join(), row])).values()];
}

// A text repeats its words
const known = new Map();
const readings = (word) => {
  if (!known.has(word)) known.set(word, read(word));
  return known.get(word);
};

// The beginning of the Anabasis
const text = `
Δαρείου καὶ Παρυσάτιδος γίγνονται παῖδες δύο, πρεσβύτερος μὲν Ἀρταξέρξης,
νεώτερος δὲ Κῦρος· ἐπεὶ δὲ ἠσθένει Δαρεῖος καὶ ὑπώπτευε τελευτὴν τοῦ βίου,
ἐβούλετο τὼ παῖδε ἀμφοτέρω παρεῖναι. ὁ μὲν οὖν πρεσβύτερος παρὼν ἐτύγχανε·
Κῦρον δὲ μεταπέμπεται ἀπὸ τῆς ἀρχῆς ἧς αὐτὸν σατράπην ἐποίησε.
`.normalize("NFC");
const words = text.match(WORD);

// No value has a comma or a quotation mark, which CSV would have to quote
const rows = [COLUMNS];
for (const [index, word] of words.entries()) {
  for (const reading of readings(word)) {
    rows.push([index + 1, word, ...reading]);
  }
}
const csv = rows.map((row) => row.join()).join("\r\n");
await writeFile("anabasis.csv", `\uFEFF${csv}\r\n`);

const lines = (await readFile("anabasis.csv", "utf8")).split("\r\n");
const shown = [...lines.slice(0, 4), ...lines.slice(13, 18)].join("\n");
console.log(shown.replace("\uFEFF", ""));
// → n,word,lemma,pos,person,number,gender,case,tense,mood,voice
// → 1,Δαρείου,Δαρεῖος,noun,,singular,masculine,genitive,,,
// → 2,καὶ,καί,conjunction,,,,,,,
// → 3,Παρυσάτιδος,Παρύσατις,noun,,singular,feminine,genitive,,,
// → 12,Κῦρος,Κῦρος,noun,,singular,masculine,nominative,,,
// → 12,Κῦρος,κῦρος,noun,,singular,neuter,accusative/nominative/vocative,,,
// → 13,ἐπεὶ,ἐπεί,conjunction,,,,,,,
// → 14,δὲ,δέ,particle,,,,,,,
// → 15,ἠσθένει,ἀσθενέω,verb,third,singular,,,imperfect,indicative,active
```

The file begins with a byte order mark, without which Excel would misread the Greek. Keep the rows of a word together when you count: 59 rows here are 42 words.

## Choose a lemma

Between the lemmas of a word, only the sentence can tell. But a text helps by itself: a lemma that its other words support is more likely than one that nothing supports. Here, each word has one vote, which its lemmas share, and the lemma with the most votes is chosen. Two cases are left open: equal votes, and a word that may be invariable, as a conjunction, a particle, or an adverb, since the votes go to the inflected word, which has more forms: ὅτι would always be ὅστις.

```python goes-on
from collections import Counter


def lemmas(word):
    return list(dict.fromkeys(lemma for lemma, *_ in readings(word)))


# Each word has one vote, which its lemmas share
votes = Counter()
for word in words:
    found = lemmas(word)
    for lemma in found:
        votes[lemma] += 1 / len(found)


INVARIABLE = {
    "adverb", "preposition", "conjunction", "particle", "interjection",
}


def choose(word):
    first, *others = sorted(lemmas(word), key=lambda x: -votes[x])
    if not others:
        return first
    # The text does not tell a word that may be invariable, nor equal votes
    if any(pos in INVARIABLE for _, pos, *_ in readings(word)):
        return None
    return first if votes[first] > votes[others[0]] else None


for word in dict.fromkeys(words):
    if len(lemmas(word)) > 1:
        print(f"{word}: {', '.join(lemmas(word))}:", choose(word) or "?")

# The same table, with a column for the lemma chosen
with open("anabasis.csv", "w", encoding="utf-8-sig", newline="") as file:
    table = csv.writer(file)
    table.writerow([*COLUMNS, "chosen"])
    for n, word in enumerate(words, 1):
        for reading in readings(word):
            table.writerow([n, word, *reading, choose(word) or ""])
# → νεώτερος: νέος, νεώτερος: ?
# → Κῦρος: Κῦρος, κῦρος: Κῦρος
# → τοῦ: ὁ, τίς, τις: ὁ
# → βίου: βίος, βιόω: ?
# → τὼ: ὁ, τῷ: ?
# → παρεῖναι: πάρειμι, παρίημι: πάρειμι
# → παρὼν: πάρειμι, παρών: πάρειμι
# → Κῦρον: Κῦρος, κυρέω: Κῦρος
# → ἧς: εἷς, ὅς: ?
```

```js [node] goes-on
async function lemmas(word) {
  return [...new Set((await readings(word)).map(([lemma]) => lemma))];
}

// Each word has one vote, which its lemmas share
const votes = new Map();
for (const word of words) {
  const found = await lemmas(word);
  for (const lemma of found) {
    votes.set(lemma, (votes.get(lemma) ?? 0) + 1 / found.length);
  }
}

const INVARIABLE = [
  "adverb", "preposition", "conjunction", "particle", "interjection",
];

async function choose(word) {
  const [first, ...others] = (await lemmas(word))
    .sort((a, b) => votes.get(b) - votes.get(a));
  if (others.length === 0) return first;
  // The text does not tell a word that may be invariable, nor equal votes
  const found = await readings(word);
  if (found.some(([, pos]) => INVARIABLE.includes(pos))) return undefined;
  return votes.get(first) > votes.get(others[0]) ? first : undefined;
}

for (const word of new Set(words)) {
  const found = await lemmas(word);
  if (found.length > 1) {
    console.log(`${word}: ${found.join(", ")}:`, await choose(word) ?? "?");
  }
}

// The same table, with a column for the lemma chosen
const chosen = [[...COLUMNS, "chosen"]];
for (const [index, word] of words.entries()) {
  for (const reading of await readings(word)) {
    chosen.push([index + 1, word, ...reading, await choose(word)]);
  }
}
const table = chosen.map((row) => row.join()).join("\r\n");
await writeFile("anabasis.csv", `\uFEFF${table}\r\n`);
// → νεώτερος: νέος, νεώτερος: ?
// → Κῦρος: Κῦρος, κῦρος: Κῦρος
// → τοῦ: ὁ, τίς, τις: ὁ
// → βίου: βίος, βιόω: ?
// → τὼ: ὁ, τῷ: ?
// → παρεῖναι: πάρειμι, παρίημι: πάρειμι
// → παρὼν: πάρειμι, παρών: πάρειμι
// → Κῦρον: Κῦρος, κυρέω: Κῦρος
// → ἧς: εἷς, ὅς: ?
```

```js [wasm] goes-on
function lemmas(word) {
  return [...new Set(readings(word).map(([lemma]) => lemma))];
}

// Each word has one vote, which its lemmas share
const votes = new Map();
for (const word of words) {
  const found = lemmas(word);
  for (const lemma of found) {
    votes.set(lemma, (votes.get(lemma) ?? 0) + 1 / found.length);
  }
}

const INVARIABLE = [
  "adverb", "preposition", "conjunction", "particle", "interjection",
];

function choose(word) {
  const [first, ...others] = lemmas(word)
    .sort((a, b) => votes.get(b) - votes.get(a));
  if (others.length === 0) return first;
  // The text does not tell a word that may be invariable, nor equal votes
  if (readings(word).some(([, pos]) => INVARIABLE.includes(pos))) {
    return undefined;
  }
  return votes.get(first) > votes.get(others[0]) ? first : undefined;
}

for (const word of new Set(words)) {
  const found = lemmas(word);
  if (found.length > 1) {
    console.log(`${word}: ${found.join(", ")}:`, choose(word) ?? "?");
  }
}

// The same table, with a column for the lemma chosen
const chosen = [[...COLUMNS, "chosen"]];
for (const [index, word] of words.entries()) {
  for (const reading of readings(word)) {
    chosen.push([index + 1, word, ...reading, choose(word)]);
  }
}
const table = chosen.map((row) => row.join()).join("\r\n");
await writeFile("anabasis.csv", `\uFEFF${table}\r\n`);
// → νεώτερος: νέος, νεώτερος: ?
// → Κῦρος: Κῦρος, κῦρος: Κῦρος
// → τοῦ: ὁ, τίς, τις: ὁ
// → βίου: βίος, βιόω: ?
// → τὼ: ὁ, τῷ: ?
// → παρεῖναι: πάρειμι, παρίημι: πάρειμι
// → παρὼν: πάρειμι, παρών: πάρειμι
// → Κῦρον: Κῦρος, κυρέω: Κῦρος
// → ἧς: εἷς, ὅς: ?
```

::: for c
Count the lemmas in a table of your own, with the same rule: each word has one vote, which its lemmas share, and a word that may be invariable is left open.
:::

Κῦρος has the votes of the nominative and of the accusative, where κῦρος and κυρέω have one form each, and παρεῖναι and παρών support each other under πάρειμι. Where the votes are equal, the program does not choose: the beginning of a book is short, and a longer text settles more words.

**The rule is rough: it is wrong once in three to eight times.** It reads neither the neighbours of a word nor its case, and it knows nothing of a lemma that only one word of the text has. Here is what it does with texts of the Perseus treebank, whose lemmas were chosen by hand, over the words that have several lemmas, the right one among them:

| | Words | Of which it chooses | Right, of those it chooses |
| --- | ---: | ---: | ---: |
| *Iliad* | 23,020 | 59 % | 74 % |
| Lysias, 14, 15, and 23 | 732 | 48 % | 86 % |
| Caesar, *Gallic War*, extract | 395 | 45 % | 88 % |
| Virgil, *Aeneid* 6, extract | 687 | 53 % | 71 % |

A choice at random would be right a little less than half the time. The table therefore keeps the choice in a column of its own, beside the readings, so that whoever uses it can tell what the analyzer found from what the rule chose. Check a sample by hand before you count anything. A tagger trained on annotated sentences does better: give it the readings of this table to choose from.

## Latin

A Latin text needs [no conversion](/guide/latin), but its macrons, diaereses, and ligatures must go. `latin` is the context that the page on [Latin](/guide/latin#acquire-the-latin-data) opens, and the rest is the same table:

```python goes-on
LIGATURES = {"æ": "ae", "œ": "oe", "Æ": "Ae", "Œ": "Oe"}


def clean(word):
    letters = unicodedata.normalize("NFD", word)
    letters = "".join(c for c in letters if not unicodedata.combining(c))
    return "".join(LIGATURES.get(c, c) for c in letters)


@cache
def latin_readings(word):
    analyses = latin.analyze(clean(word))
    likely = [a for a in analyses if "-" not in a.lemma] or analyses
    rows = dict.fromkeys(
        (
            a.lemma.rstrip("0123456789#"), a.part_of_speech, a.person,
            a.grammatical_number, "/".join(a.genders),
            "/".join(a.grammatical_cases), a.tense, a.mood,
            "/".join(a.voices),
        )
        for a in likely
    )
    return list(rows) or [("",) * 9]


caesar = (
    "Gallia est omnis divisa in partes tres, quarum unam incolunt Belgae"
)
with open("gallia.csv", "w", encoding="utf-8-sig", newline="") as file:
    table = csv.writer(file)
    table.writerow(COLUMNS)
    for n, word in enumerate(re.findall(r"\w+", caesar), 1):
        for reading in latin_readings(word):
            table.writerow([n, word, *reading])

lines = Path("gallia.csv").read_text(encoding="utf-8-sig").splitlines()
print(*lines[:3], *lines[6:8], sep="\n")
# → n,word,lemma,pos,person,number,gender,case,tense,mood,voice
# → 1,Gallia,Gallia,noun,,singular,feminine,ablative,,,
# → 1,Gallia,Gallia,noun,,singular,feminine,nominative/vocative,,,
# → 2,est,edo,verb,third,singular,,,present,indicative,active
# → 2,est,sum,verb,third,singular,,,present,indicative,active
```

```js [node] goes-on
const LIGATURES = { æ: "ae", œ: "oe", Æ: "Ae", Œ: "Oe" };
const clean = (word) =>
  word.normalize("NFD").replace(/\p{M}/gu, "")
    .replace(/[æœÆŒ]/g, (ligature) => LIGATURES[ligature]);

async function readLatin(word) {
  const analyses = await latin.analyze(clean(word));
  const likely = analyses.filter((a) => !a.lemma.includes("-"));
  const rows = (likely.length > 0 ? likely : analyses).map((a) => [
    a.lemma.replace(/#?\d+$/, ""), a.partOfSpeech, a.person,
    a.grammaticalNumber, a.genders.join("/"), a.grammaticalCases.join("/"),
    a.tense, a.mood, a.voices.join("/"),
  ]);
  if (rows.length === 0) rows.push(Array(9).fill(""));
  return [...new Map(rows.map((row) => [row.join(), row])).values()];
}

const caesar =
  "Gallia est omnis divisa in partes tres, quarum unam incolunt Belgae";
const latinRows = [COLUMNS];
const latinWords = caesar.match(/[\p{L}\p{M}]+/gu);
for (const [index, word] of latinWords.entries()) {
  for (const reading of await readLatin(word)) {
    latinRows.push([index + 1, word, ...reading]);
  }
}
const gallia = latinRows.map((row) => row.join());
await writeFile("gallia.csv", `\uFEFF${gallia.join("\r\n")}\r\n`);
console.log([...gallia.slice(0, 3), ...gallia.slice(6, 8)].join("\n"));
// → n,word,lemma,pos,person,number,gender,case,tense,mood,voice
// → 1,Gallia,Gallia,noun,,singular,feminine,ablative,,,
// → 1,Gallia,Gallia,noun,,singular,feminine,nominative/vocative,,,
// → 2,est,edo,verb,third,singular,,,present,indicative,active
// → 2,est,sum,verb,third,singular,,,present,indicative,active
```

```js [wasm] goes-on
const LIGATURES = { æ: "ae", œ: "oe", Æ: "Ae", Œ: "Oe" };
const clean = (word) =>
  word.normalize("NFD").replace(/\p{M}/gu, "")
    .replace(/[æœÆŒ]/g, (ligature) => LIGATURES[ligature]);

function readLatin(word) {
  const analyses = latin.analyze(clean(word));
  const likely = analyses.filter((a) => !a.lemma.includes("-"));
  const named = (likely.length > 0 ? likely : analyses)
    .map(nameMorpheusAnalysis);
  const rows = named.map((a) => [
    a.lemma.replace(/#?\d+$/, ""), a.partOfSpeech, a.person,
    a.grammaticalNumber, a.genders.join("/"), a.grammaticalCases.join("/"),
    a.tense, a.mood, a.voices.join("/"),
  ]);
  if (rows.length === 0) rows.push(Array(9).fill(""));
  return [...new Map(rows.map((row) => [row.join(), row])).values()];
}

const caesar =
  "Gallia est omnis divisa in partes tres, quarum unam incolunt Belgae";
const latinRows = [COLUMNS];
const latinWords = caesar.match(/[\p{L}\p{M}]+/gu);
for (const [index, word] of latinWords.entries()) {
  for (const reading of readLatin(word)) {
    latinRows.push([index + 1, word, ...reading]);
  }
}
const gallia = latinRows.map((row) => row.join());
await writeFile("gallia.csv", `\uFEFF${gallia.join("\r\n")}\r\n`);
console.log([...gallia.slice(0, 3), ...gallia.slice(6, 8)].join("\n"));
// → n,word,lemma,pos,person,number,gender,case,tense,mood,voice
// → 1,Gallia,Gallia,noun,,singular,feminine,ablative,,,
// → 1,Gallia,Gallia,noun,,singular,feminine,nominative/vocative,,,
// → 2,est,edo,verb,third,singular,,,present,indicative,active
// → 2,est,sum,verb,third,singular,,,present,indicative,active
```

::: for c
[Lemmatize a text](/guide/recipes/lemmatize-a-text#latin) has the loop over the words of a Latin text in C: print the fields that you want in place of the lemma.
:::

A Latin word has more readings than a Greek one, two or three lines on average, since its endings serve for more cases. To choose a lemma, take the program above, with the Latin function in place of `readings()`. It leaves more words open than in Greek: *in*, *quam*, or *ita* may be invariable.
