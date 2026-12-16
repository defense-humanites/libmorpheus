---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Lemmatize a text"
description: "From a text in Greek script to the lemmas of each word, with a second try without accents, and what the analyzer leaves you to decide."
---

# Lemmatize a text

This recipe gives the lemmas of each word of a Greek text. It divides the text into words, converts each to Beta Code, analyzes it, and tries again without accents when nothing is found. It uses [greek-conversion](https://greek-conversion.humanites.fr/) for the conversion: [Greek text and Beta Code](/guide/greek-text#convert-a-text) installs it.

::: for c
The recipe is in Python and JavaScript, for which there is a library that converts Greek. In C, convert the text to Beta Code beforehand: the rest is the loop of [Getting started](/guide/getting-started#analyze-a-form).
:::

```python
import re

from greek_conversion import convert
from libmorpheus import Option

WORD = re.compile(r"\w+[’᾽']?")


def lemmas(word):
    form = convert(word, "greek", "beta-code")
    analyses = greek.analyze(form)
    if not analyses:
        analyses = greek.analyze(form, Option.IGNORE_ACCENTS)
    # A lemma once, without the number that tells homographs apart
    found = dict.fromkeys(a.lemma.rstrip("0123456789#") for a in analyses)
    return [convert(lemma, "beta-code", "greek") for lemma in found]


text = "μῆνιν ἄειδε θεὰ Πηληϊάδεω Ἀχιλῆος οὐλομένην"
for word in WORD.findall(text):
    print(word, *lemmas(word))
# → μῆνιν μῆνις
# → ἄειδε ἀείδω
# → θεὰ θεά
# → Πηληϊάδεω Πηληϊάδης
# → Ἀχιλῆος Ἀχιλλεύς
# → οὐλομένην οὐλόμενος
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
  // A lemma once, without the number that tells homographs apart
  const found = analyses.map((a) => a.lemma.replace(/#?\d+$/, ""));
  return [...new Set(found)]
    .map((lemma) => convert(lemma, "beta-code", "greek"));
}

const text = "μῆνιν ἄειδε θεὰ Πηληϊάδεω Ἀχιλῆος οὐλομένην";
for (const [word] of text.matchAll(WORD)) {
  console.log(word, ...await lemmas(word));
}
// → μῆνιν μῆνις
// → ἄειδε ἀείδω
// → θεὰ θεά
// → Πηληϊάδεω Πηληϊάδης
// → Ἀχιλῆος Ἀχιλλεύς
// → οὐλομένην οὐλόμενος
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
  // A lemma once, without the number that tells homographs apart
  const found = analyses.map((a) => a.lemma.replace(/#?\d+$/, ""));
  return [...new Set(found)]
    .map((lemma) => convert(lemma, "beta-code", "greek"));
}

const text = "μῆνιν ἄειδε θεὰ Πηληϊάδεω Ἀχιλῆος οὐλομένην";
for (const [word] of text.matchAll(WORD)) {
  console.log(word, ...lemmas(word));
}
// → μῆνιν μῆνις
// → ἄειδε ἀείδω
// → θεὰ θεά
// → Πηληϊάδεω Πηληϊάδης
// → Ἀχιλῆος Ἀχιλλεύς
// → οὐλομένην οὐλόμενος
```

## Several lemmas for a word

Most words of this verse have one lemma, but many words have several: ἄλγε’ may come from ἄλγος or from ἀλγέω. The analyzer does not read the sentence, and gives them all. To choose:

- **leave out what the text cannot have**: the analyses flagged `unaugmented` or `poetic` in Attic prose, those of other dialects, and the lemmas with a hyphen, when another analysis exists;
- **count the lemmas** that are sure in the same text, and prefer the most frequent;
- **use a tagger**, trained on annotated sentences, and keep the analysis that agrees with the part of speech and the case that it predicts.

Keep a list of the words without analysis: they are mostly proper nouns and rare words, which the stem library lacks.

## A long text

The same words come back often in a text: keep the lemmas of those already analyzed, in a dictionary. A word takes about 0.2 ms, so that a text of 100,000 words, with a quarter of them distinct, takes about five seconds in one context. [Contexts and threads](/guide/contexts) shows how to divide the work.

## Latin

For Latin, leave out the conversion and the second try without accents, and try again in lowercase letters instead: a word in *V* that begins a sentence [needs it](/guide/latin#how-latin-is-written). Remove the macrons of the text first, if it has any.
