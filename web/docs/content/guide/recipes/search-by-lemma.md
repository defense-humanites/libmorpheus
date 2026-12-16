---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Search a text by lemma"
description: "Find a word in a text under all its forms: generate the forms of the lemma, look them up, then confirm each match by an analysis."
---

# Search a text by lemma

This recipe finds the forms of φέρω in a text, though ἤνεγκαν and οἴσει look nothing like it. It generates the forms of the lemma once, looks each word up among them, and confirms the match by an analysis. It needs [the generation index](/guide/generation#the-index), and [greek-conversion](/guide/greek-text#convert-a-text).

::: for c
The recipe is in Python and JavaScript, for which there is a library that converts Greek. In C, the steps are the same on a text in Beta Code: `morpheus_generate()`, a table of the surfaces without `_` and `^`, then `morpheus_analyze()` on each match.
:::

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

## The lemma to give

φέρω has no number, but many lemmas have one, which tells homographs apart: λέγω is `le/gw2`, and ξένος `ce/nos1` or `ce/nos2`. `le/gw` gives no form at all, without an error. Find the lemma by analyzing one of its forms, and use it as the analysis writes it.

## Why confirm a match

A form of one lemma is often a form of another: the Doric aorist ἄγγελον, of ἀγγέλλω, is written as the accusative of ἄγγελος. The analysis of the word tells which lemmas it may have: if the one you look for is alone, the match is sure; if not, it is a candidate.

## Words of a running text

A word can be written differently in a sentence than by itself, and the table holds the form by itself. Before you look a word up:

- turn a **grave accent** into an acute, as above;
- remove the **second accent** that an enclitic puts on the word before it: τοῦτό is τοῦτο;
- remove the **diaeresis** on both sides, which editions and the stem library do not write alike;
- put a word at the head of a sentence in **lowercase**.

No table has elisions or crases: analyze the words that end in an apostrophe, and those that you suspect, instead of looking them up.

## A corpus

To search a corpus again and again, do it the other way round: [lemmatize it](/guide/recipes/lemmatize-a-text) once, and index its words by lemma. Generation then serves to find the forms that the lemmatization missed.
