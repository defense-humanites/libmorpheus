---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Search a text by lemma"
description: "Find a word in a text under all its forms: index the text by lemma, then analyze the query; or generate the forms of the lemma, for a search engine."
keywords: "full-text search, search engine, concordance, lemma index, query"
---

# Search a text by lemma

This recipe finds a word in a text under all its forms: ἤνεγκαν and οἴσει under φέρω, though they look nothing like it. It analyzes each word of the text once, and keeps its place under each of its lemmas. A search then analyzes the query too, and looks up its lemmas.

It goes on from the program of [Getting started](/guide/getting-started#analyze-a-form), which opens `greek`, and needs [greek-conversion](/guide/greek-text#convert-a-text), but not the generation index.:in[c]{ **Its programs are not written in C**, which has no such library: they show in Python. On a text in Beta Code, the steps are the same.}

```python
import re
import unicodedata

from greek_conversion import convert
from libmorpheus import Option

WORD = re.compile(r"\w+[’᾽᾿']?")


def lemmas(word):
    form = convert(word, "greek", "beta-code")
    analyses = greek.analyze(form)
    if not analyses:
        analyses = greek.analyze(form, Option.IGNORE_ACCENTS)
    return {a.lemma for a in analyses}


# Once for the text: each lemma, with the places of its forms
def index(text, lemmas):
    places = {}
    for match in WORD.finditer(text):
        for lemma in lemmas(match[0]):
            places.setdefault(lemma, set()).add((match.start(), match[0]))
    return places


# For each search: the analysis of the query gives its lemmas
def search(places, query, lemmas):
    found = set()
    for lemma in lemmas(query):
        found |= places.get(lemma, set())
    return " ".join(f"{word}:{start}" for start, word in sorted(found))


text = unicodedata.normalize(
    "NFC", "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει. Φέρουσί τινες, καὶ ἔλεγον."
)
places = index(text, lemmas)
for query in "φέρω", "λέγω", "φερω":
    print(query, search(places, query, lemmas))
# → φέρω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
# → λέγω ἔλεγον:51
# → φερω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
```

```js [node]
import { convert } from "@humanities/greek-conversion";
import { MorpheusOption } from "@libmorpheus/node";

const WORD = /[\p{L}\p{M}]+[’᾽᾿']?/gu;

async function lemmas(word) {
  const form = convert(word, "greek", "beta-code");
  let analyses = await greek.analyze(form);
  if (analyses.length === 0) {
    analyses = await greek.analyze(form, MorpheusOption.IgnoreAccents);
  }
  return new Set(analyses.map((a) => a.lemma));
}

// Once for the text: each lemma, with the places of its forms
async function index(text, lemmas) {
  const places = new Map();
  for (const { 0: word, index } of text.matchAll(WORD)) {
    for (const lemma of await lemmas(word)) {
      if (!places.has(lemma)) places.set(lemma, new Map());
      places.get(lemma).set(index, word);
    }
  }
  return places;
}

// For each search: the analysis of the query gives its lemmas
async function search(places, query, lemmas) {
  const found = new Map([...await lemmas(query)]
    .flatMap((lemma) => [...places.get(lemma) ?? []]));
  return [...found].sort(([a], [b]) => a - b)
    .map(([index, word]) => `${word}:${index}`).join(" ");
}

const text = "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει. Φέρουσί τινες, καὶ ἔλεγον.";
const places = await index(text, lemmas);
for (const query of ["φέρω", "λέγω", "φερω"]) {
  console.log(query, await search(places, query, lemmas));
}
// → φέρω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
// → λέγω ἔλεγον:51
// → φερω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
```

```js [wasm]
import { convert } from "@humanities/greek-conversion";

const WORD = /[\p{L}\p{M}]+[’᾽᾿']?/gu;

function lemmas(word) {
  const form = convert(word, "greek", "beta-code");
  let analyses = greek.analyze(form);
  if (analyses.length === 0) {
    analyses = greek.analyze(form, { ignoreAccents: true });
  }
  return new Set(analyses.map((a) => a.lemma));
}

// Once for the text: each lemma, with the places of its forms
function index(text, lemmas) {
  const places = new Map();
  for (const { 0: word, index } of text.matchAll(WORD)) {
    for (const lemma of lemmas(word)) {
      if (!places.has(lemma)) places.set(lemma, new Map());
      places.get(lemma).set(index, word);
    }
  }
  return places;
}

// For each search: the analysis of the query gives its lemmas
function search(places, query, lemmas) {
  const found = new Map([...lemmas(query)]
    .flatMap((lemma) => [...places.get(lemma) ?? []]));
  return [...found].sort(([a], [b]) => a - b)
    .map(([index, word]) => `${word}:${index}`).join(" ");
}

const text = "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει. Φέρουσί τινες, καὶ ἔλεγον.";
const places = index(text, lemmas);
for (const query of ["φέρω", "λέγω", "φερω"]) {
  console.log(query, search(places, query, lemmas));
}
// → φέρω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
// → λέγω ἔλεγον:51
// → φερω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
```

The query goes through the same steps as the text, so that a search typed without accents finds the word too, and the capital of Φέρουσί or its second accent makes no difference.

**A match is a candidate.** A word may have several lemmas, and so may a query: ἔλεγον is also a form of ἔλεγος, and λέγω gives two lemmas, `le/gw2`, the verb, and `le/gos`. Show the reader which lemmas a query has, when there are several, and let them choose. The index can be kept for as long as the text does not change: it is a table from lemma to places, which a file or a database can hold.

## In Latin

Only `lemmas()` changes: Latin needs no conversion. `latin` is the context that the page on [Latin](/guide/latin#acquire-the-latin-data) opens.

```python goes-on
from libmorpheus import Language

latin = library.context("latin-data", Language.LATIN)


def latin_lemmas(word):
    word = word.replace("æ", "ae").replace("œ", "oe")
    return {a.lemma for a in latin.analyze(word)}


text = "Arma virumque cano, Troiæ qui primus ab oris. Multa tulit."
places = index(text, latin_lemmas)
for query in "vir", "fero", "Troia":
    print(query, search(places, query, latin_lemmas))
# → vir virumque:5
# → fero tulit:52
# → Troia Troiæ:20
```

```js [node] goes-on
const latin = library.createContext("latin-data", MorpheusLanguage.Latin);

async function latinLemmas(word) {
  const form = word.replaceAll("æ", "ae").replaceAll("œ", "oe");
  return new Set((await latin.analyze(form)).map((a) => a.lemma));
}

const latinText =
  "Arma virumque cano, Troiæ qui primus ab oris. Multa tulit.";
const latinPlaces = await index(latinText, latinLemmas);
for (const query of ["vir", "fero", "Troia"]) {
  console.log(query, await search(latinPlaces, query, latinLemmas));
}
// → vir virumque:5
// → fero tulit:52
// → Troia Troiæ:20
```

```js [wasm] goes-on
const latin = morpheus.open({
  stemlib: morpheus.mountDirectory("latin-data", "/latin-data"),
  language: MorpheusLanguage.Latin,
});

function latinLemmas(word) {
  const form = word.replaceAll("æ", "ae").replaceAll("œ", "oe");
  return new Set(latin.analyze(form).map((a) => a.lemma));
}

const latinText =
  "Arma virumque cano, Troiæ qui primus ab oris. Multa tulit.";
const latinPlaces = index(latinText, latinLemmas);
for (const query of ["vir", "fero", "Troia"]) {
  console.log(query, search(latinPlaces, query, latinLemmas));
}
// → vir virumque:5
// → fero tulit:52
// → Troia Troiæ:20
```

## With the forms of the lemma

When another program searches the text, such as a database or a search engine, and you cannot analyze its words, generate the forms of the lemma, and give it those to look for. This needs [the generation index](/guide/generation#the-index).

```python
import re

from greek_conversion import convert


def plain(form):
    return form.replace("_", "").replace("^", "")


generated = greek.generate(convert("φέρω", "greek", "beta-code"))
forms = {plain(form.surface) for form in generated}
# The lemmas of the forms, which homographs make several
names = {form.lemma for form in generated}

text = "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει αὐτὰ καὶ φέρων ἄπεισιν"
for word in re.findall(r"\w+", text):
    # Running text writes a grave accent where a form alone has an acute
    form = convert(word, "greek", "beta-code").replace("\\", "/")
    if form in forms:
        readings = [a for a in greek.analyze(form) if a.lemma in names]
        print(word, *{a.tense: None for a in readings})
# → ἤνεγκαν aorist
# → οἴσει aorist future
# → φέρων present
```

```js [node] goes-on
const plain = (form) => form.replace(/[_^]/g, "");

const lemma = convert("φέρω", "greek", "beta-code");
const generated = await greek.generate(lemma);
const forms = new Set(generated.map((form) => plain(form.surface)));
// The lemmas of the forms, which homographs make several
const names = new Set(generated.map((form) => form.lemma));

const line = "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει αὐτὰ καὶ φέρων ἄπεισιν";
for (const [word] of line.matchAll(/[\p{L}\p{M}]+/gu)) {
  // Running text writes a grave accent where a form alone has an acute
  const form = convert(word, "greek", "beta-code").replaceAll("\\", "/");
  if (!forms.has(form)) continue;
  const readings = (await greek.analyze(form))
    .filter((a) => names.has(a.lemma));
  console.log(word, ...new Set(readings.map((a) => a.tense)));
}
// → ἤνεγκαν aorist
// → οἴσει aorist future
// → φέρων present
```

```js [wasm] goes-on
const plain = (form) => form.replace(/[_^]/g, "");

const generated = greek.generate(convert("φέρω", "greek", "beta-code"));
const forms = new Set(generated.map((form) => plain(form.surface)));
// The lemmas of the forms, which homographs make several
const names = new Set(generated.map((form) => form.lemma));

const line = "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει αὐτὰ καὶ φέρων ἄπεισιν";
for (const [word] of line.matchAll(/[\p{L}\p{M}]+/gu)) {
  // Running text writes a grave accent where a form alone has an acute
  const form = convert(word, "greek", "beta-code").replaceAll("\\", "/");
  if (!forms.has(form)) continue;
  const readings = greek.analyze(form).filter((a) => names.has(a.lemma));
  console.log(word, ...new Set(readings.map((a) => a.tense)));
}
// → ἤνεγκαν 4
// → οἴσει 4 3
// → φέρων 1
```

This way finds less. It looks for the form as it is by itself, and so misses Φέρει at the head of a sentence, φέρουσί before an enclitic, and the elided φέρ’. A word can be written differently in a sentence, and the table holds the form by itself. Before you look a word up:

- turn a **grave accent** into an acute, as above;
- remove the **second accent** that an enclitic puts on the word before it: τοῦτό is τοῦτο;
- remove the **diaeresis** on both sides, which editions and the stem library do not write alike;
- put a word at the head of a sentence in **lowercase**.

The forms of ἀμφι- before the augment are missing too: ἀμφεκάλυψε is not among the forms of ἀμφικαλύπτω ([Known limits](/guide/generation#known-limits)). No table has elisions or crases: analyze the words that end in an apostrophe, and those that you suspect.

### A name and its homographs

The stem library numbers the homographs, as LSJ has (A) and (B): λέγω is `le/gw2`, and ξένος `ce/nos1`, the guest, or `ce/nos2`, the stranger. A name without a number stands for all of them, so that the name of a dictionary is enough: `le/gw` gives the forms of `le/gw2`, each under its own lemma. A numbered name gives that homograph alone. Latin numbers with a mark, `amicus#1`, and follows the same rule.

```python goes-on
for name in "le/gw", "ce/nos", "ce/nos2":
    print(name, *sorted({form.lemma for form in greek.generate(name)}))
print(*sorted({form.lemma for form in latin.generate("amicus")}))
# → le/gw le/gw2
# → ce/nos ce/nos1 ce/nos2
# → ce/nos2 ce/nos2
# → amicus amicus#1 amicus#2
```

```js [node] goes-on
for (const name of ["le/gw", "ce/nos", "ce/nos2"]) {
  const generated = await greek.generate(name);
  console.log(name, ...new Set(generated.map((form) => form.lemma).sort()));
}
const amicus = await latin.generate("amicus");
console.log(...new Set(amicus.map((form) => form.lemma).sort()));
// → le/gw le/gw2
// → ce/nos ce/nos1 ce/nos2
// → ce/nos2 ce/nos2
// → amicus amicus#1 amicus#2
```

```js [wasm] goes-on
for (const name of ["le/gw", "ce/nos", "ce/nos2"]) {
  const generated = greek.generate(name);
  console.log(name, ...new Set(generated.map((form) => form.lemma).sort()));
}
const amicus = latin.generate("amicus");
console.log(...new Set(amicus.map((form) => form.lemma).sort()));
// → le/gw le/gw2
// → ce/nos ce/nos1 ce/nos2
// → ce/nos2 ce/nos2
// → amicus amicus#1 amicus#2
```

The name of a lemma is sometimes one of these homographs, and not always the commoner: `w(/ra` has the Ionic forms of ὥρα, `w(/ra2` the Attic ones, and `amicus` is the noun, `amicus#1` the adjective. To keep the forms of one word, keep those of its lemma, as the program above does with the lemmas of an analysis, or ask for its number. Where the library holds one word twice, as `capio` and `capio#1`, both *capere*, its forms come twice, under each lemma, as analysis gives both.

**Confirm each match by an analysis**, as the program does, since a form of one lemma is often a form of another: the Doric aorist ἄγγελον, of ἀγγέλλω, is written as the accusative of ἄγγελος. Generation writes the name of a compound without its hyphen, `a)mfi/lu/w` for `a)mfi/-lu/w`: remove the hyphen from the lemmas of the analysis before you compare them.
