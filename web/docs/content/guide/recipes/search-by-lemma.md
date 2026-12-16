---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Search a text by lemma"
description: "Find a word in a text under all its forms: index the text by lemma, then analyze the query; or generate the forms of the lemma, for a search engine."
---

# Search a text by lemma

This recipe finds a word in a text under all its forms: ἤνεγκαν and οἴσει under φέρω, though they look nothing like it. It analyzes each word of the text once, and keeps its place under each of its lemmas. A search then analyzes the query too, and looks up its lemmas.

It goes on from the program of [Getting started](/guide/getting-started#analyze-a-form), which opens `greek`, and needs [greek-conversion](/guide/greek-text#convert-a-text), but not the generation index.:in[c]{ There is no such library in C: on a text in Beta Code, the steps are the same.}

```python
import re
import unicodedata

from greek_conversion import convert
from libmorpheus import Option

WORD = re.compile(r"\w+[’᾽']?")


def lemmas(word):
    form = convert(word, "greek", "beta-code")
    analyses = greek.analyze(form)
    if not analyses:
        analyses = greek.analyze(form, Option.IGNORE_ACCENTS)
    return {a.lemma for a in analyses}


# Once for the text: each lemma, with the places of its forms
text = unicodedata.normalize(
    "NFC", "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει. Φέρουσί τινες, καὶ ἔλεγον."
)
places = {}
for match in WORD.finditer(text):
    for lemma in lemmas(match[0]):
        places.setdefault(lemma, set()).add((match.start(), match[0]))


# For each search: the analysis of the query gives its lemmas
def search(query):
    found = set()
    for lemma in lemmas(query):
        found |= places.get(lemma, set())
    return sorted(found)


for query in "φέρω", "λέγω", "φερω":
    print(query, *(f"{word}:{start}" for start, word in search(query)))
# → φέρω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
# → λέγω ἔλεγον:51
# → φερω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
```

```js [node]
import { convert } from "@humanities/greek-conversion";
import { MorpheusOption } from "@libmorpheus/node";

const WORD = /[\p{L}\p{M}]+[’᾽']?/gu;

async function lemmas(word) {
  const form = convert(word, "greek", "beta-code");
  let analyses = await greek.analyze(form);
  if (analyses.length === 0) {
    analyses = await greek.analyze(form, MorpheusOption.IgnoreAccents);
  }
  return new Set(analyses.map((a) => a.lemma));
}

// Once for the text: each lemma, with the places of its forms
const text = "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει. Φέρουσί τινες, καὶ ἔλεγον.";
const places = new Map();
for (const { 0: word, index } of text.matchAll(WORD)) {
  for (const lemma of await lemmas(word)) {
    if (!places.has(lemma)) places.set(lemma, new Map());
    places.get(lemma).set(index, word);
  }
}

// For each search: the analysis of the query gives its lemmas
async function search(query) {
  const found = [...await lemmas(query)]
    .flatMap((lemma) => [...places.get(lemma) ?? []]);
  return [...new Map(found)].sort(([a], [b]) => a - b);
}

for (const query of ["φέρω", "λέγω", "φερω"]) {
  const found = await search(query);
  console.log(query, ...found.map(([index, word]) => `${word}:${index}`));
}
// → φέρω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
// → λέγω ἔλεγον:51
// → φερω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
```

```js [wasm]
import { convert } from "@humanities/greek-conversion";

const WORD = /[\p{L}\p{M}]+[’᾽']?/gu;

function lemmas(word) {
  const form = convert(word, "greek", "beta-code");
  const options = { strictCase: false };
  let analyses = greek.analyze(form, options);
  if (analyses.length === 0) {
    analyses = greek.analyze(form, { ...options, ignoreAccents: true });
  }
  return new Set(analyses.map((a) => a.lemma));
}

// Once for the text: each lemma, with the places of its forms
const text = "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει. Φέρουσί τινες, καὶ ἔλεγον.";
const places = new Map();
for (const { 0: word, index } of text.matchAll(WORD)) {
  for (const lemma of lemmas(word)) {
    if (!places.has(lemma)) places.set(lemma, new Map());
    places.get(lemma).set(index, word);
  }
}

// For each search: the analysis of the query gives its lemmas
function search(query) {
  const found = [...lemmas(query)]
    .flatMap((lemma) => [...places.get(lemma) ?? []]);
  return [...new Map(found)].sort(([a], [b]) => a - b);
}

for (const query of ["φέρω", "λέγω", "φερω"]) {
  const found = search(query);
  console.log(query, ...found.map(([index, word]) => `${word}:${index}`));
}
// → φέρω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
// → λέγω ἔλεγον:51
// → φερω ἤνεγκαν:6 οἴσει:25 Φέρουσί:32
```

The query goes through the same steps as the text, so that a search typed without accents finds the word too, and the capital of Φέρουσί or its second accent makes no difference.

**A match is a candidate.** A word may have several lemmas, and so may a query: ἔλεγον is also a form of ἔλεγος, and λέγω gives two lemmas, `le/gw2`, the verb, and `le/gos`. Show the reader which lemmas a query has, when there are several, and let them choose. The index can be kept for as long as the text does not change: it is a table from lemma to places, which a file or a database can hold.

## With the forms of the lemma

When another program searches the text, such as a database or a search engine, and you cannot analyze its words, generate the forms of the lemma, and give it those to look for. This needs [the generation index](/guide/generation#the-index).

```python
import re

from greek_conversion import convert


def plain(form):
    return form.replace("_", "").replace("^", "")


lemma = convert("φέρω", "greek", "beta-code")
forms = {plain(form.surface) for form in greek.generate(lemma)}

text = "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει αὐτὰ καὶ φέρων ἄπεισιν"
for word in re.findall(r"\w+", text):
    # Running text writes a grave accent where a form alone has an acute
    form = convert(word, "greek", "beta-code").replace("\\", "/")
    if form in forms:
        readings = [a for a in greek.analyze(form) if a.lemma == lemma]
        print(word, *{a.tense: None for a in readings})
# → ἤνεγκαν aorist
# → οἴσει aorist future
# → φέρων present
```

```js [node]
import { convert } from "@humanities/greek-conversion";

const plain = (form) => form.replace(/[_^]/g, "");

const lemma = convert("φέρω", "greek", "beta-code");
const generated = await greek.generate(lemma);
const forms = new Set(generated.map((form) => plain(form.surface)));

const text = "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει αὐτὰ καὶ φέρων ἄπεισιν";
for (const [word] of text.matchAll(/[\p{L}\p{M}]+/gu)) {
  // Running text writes a grave accent where a form alone has an acute
  const form = convert(word, "greek", "beta-code").replaceAll("\\", "/");
  if (!forms.has(form)) continue;
  const readings = (await greek.analyze(form))
    .filter((a) => a.lemma === lemma);
  console.log(word, ...new Set(readings.map((a) => a.tense)));
}
// → ἤνεγκαν aorist
// → οἴσει aorist future
// → φέρων present
```

```js [wasm]
import { convert } from "@humanities/greek-conversion";

const plain = (form) => form.replace(/[_^]/g, "");

const lemma = convert("φέρω", "greek", "beta-code");
const generated = greek.generate(lemma);
const forms = new Set(generated.map((form) => plain(form.surface)));

const text = "οἱ δὲ ἤνεγκαν δῶρα, ὁ δὲ οἴσει αὐτὰ καὶ φέρων ἄπεισιν";
for (const [word] of text.matchAll(/[\p{L}\p{M}]+/gu)) {
  // Running text writes a grave accent where a form alone has an acute
  const form = convert(word, "greek", "beta-code").replaceAll("\\", "/");
  if (!forms.has(form)) continue;
  const readings = greek.analyze(form).filter((a) => a.lemma === lemma);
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

No table has elisions or crases: analyze the words that end in an apostrophe, and those that you suspect.

**Give the lemma as an analysis writes it.** φέρω has no number, but many lemmas have one, which tells homographs apart: λέγω is `le/gw2`, and ξένος `ce/nos1` or `ce/nos2`. `le/gw` gives no form at all, without an error.

**Confirm each match by an analysis**, as the program does, since a form of one lemma is often a form of another: the Doric aorist ἄγγελον, of ἀγγέλλω, is written as the accusative of ἄγγελος.
