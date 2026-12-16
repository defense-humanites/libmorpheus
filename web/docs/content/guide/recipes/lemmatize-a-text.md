---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Lemmatize a text"
description: "From a text in Greek script to the lemmas of each word, with a second try without accents, and what the analyzer leaves you to decide."
---

# Lemmatize a text

This recipe gives the lemmas of each word of a Greek text. It divides the text into words, converts each to Beta Code, analyzes it, and tries again without accents when nothing is found.

It goes on from the program of [Getting started](/guide/getting-started#analyze-a-form), which opens `greek`: follow that page first. The conversion is that of the greek-conversion library, which [Greek text and Beta Code](/guide/greek-text#convert-a-text) installs.:in[python]{ To read the text from a file, write `text = Path("my-text.txt").read_text(encoding="utf-8")`.}:in[node wasm]{ To read the text from a file, write `const text = await readFile("my-text.txt", "utf8")`, with `readFile` from `node:fs/promises`.}:in[c]{ There is no such library in C: convert the text to Beta Code beforehand, and the rest is the loop of Getting started.}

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
    # A lemma once, without the number that tells homographs apart
    found = dict.fromkeys(a.lemma.rstrip("0123456789#") for a in analyses)
    return [convert(lemma, "beta-code", "greek") for lemma in found]


text = "μῆνιν ἄειδε θεὰ Πηληϊάδεω Ἀχιλῆος οὐλομένην"
# One character for each accented letter, as \w needs
text = unicodedata.normalize("NFC", text)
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

Most words of this verse have one lemma, but many words have several. ἄλγε’ may come from ἄλγος or from ἀλγέω, and ἄνδρα has two lemmas beside ἀνήρ, since the engine also takes its first letters for the preverb ἀνά: ἀναδράω, and a compound of διδράσκω. The analyzer does not read the sentence, and gives them all.

Some can be left out at once, when the form has other analyses: the compounds that the engine made up by itself, whose lemma has a hyphen, and, in Attic prose, the past tenses without augment. Do it before the conversion, which writes the hyphen otherwise:

```python
from libmorpheus import has_morph_flag

analyses = greek.analyze("a)/ndra")
likely = [
    a for a in analyses
    if "-" not in a.lemma and not has_morph_flag(a, "unaugmented")
]
print(*dict.fromkeys(a.lemma for a in analyses))
print(*dict.fromkeys(a.lemma for a in likely or analyses))
# → a)na/-didra/skw a)nadra/w a)nh/r
# → a)nadra/w a)nh/r
```

```js [node]
import { hasMorpheusMorphFlag } from "@libmorpheus/node";

const analyses = await greek.analyze("a)/ndra");
const likely = analyses.filter((a) =>
  !a.lemma.includes("-") && !hasMorpheusMorphFlag(a, "unaugmented")
);
const kept = likely.length > 0 ? likely : analyses;
console.log(...new Set(analyses.map((a) => a.lemma)));
console.log(...new Set(kept.map((a) => a.lemma)));
// → a)na/-didra/skw a)nadra/w a)nh/r
// → a)nadra/w a)nh/r
```

```js [wasm]
const UNAUGMENTED = 79;
const hasFlag = ({ morphFlags }, flag) =>
  (morphFlags[flag >> 3] & (1 << (flag & 7))) !== 0;

const analyses = greek.analyze("a)/ndra");
const likely = analyses.filter((a) =>
  !a.lemma.includes("-") && !hasFlag(a, UNAUGMENTED)
);
const kept = likely.length > 0 ? likely : analyses;
console.log(...new Set(analyses.map((a) => a.lemma)));
console.log(...new Set(kept.map((a) => a.lemma)));
// → a)na/-didra/skw a)nadra/w a)nh/r
// → a)nadra/w a)nh/r
```

```c
morpheus_result *result = NULL;
morpheus_analysis a;
const unsigned flag = MORPHEUS_MORPH_FLAG_UNAUGMENTED;
if (morpheus_analyze(greek, (const uint8_t *)"a)/ndra", 7, 0, &result)
    == MORPHEUS_OK) {
  for (size_t i = 0; i < morpheus_result_count(result); i++) {
    if (morpheus_result_get(result, i, &a) != MORPHEUS_OK) continue;
    int unaugmented = a.morph_flags[flag / 8] >> (flag % 8) & 1;
    if (strchr(a.lemma, '-') == NULL && !unaugmented) puts(a.lemma);
  }
}
morpheus_result_free(result);
// → a)nadra/w
// → a)nh/r
```

Keep the forms without augment for Homer, where they are common. [Compound verbs](/guide/compound-verbs#the-name-of-a-compound) says where the hyphens come from. Between the lemmas that remain, only the sentence can tell:

- **count the lemmas** that are sure in the same text, and prefer the most frequent;
- **use a tagger**, trained on annotated sentences, and keep the analysis that agrees with the part of speech and the case that it predicts.

Keep a list of the words without analysis: they are mostly proper nouns and rare words, which the stem library lacks.

## A long text

The same words come back often in a text: keep the lemmas of those already analyzed, in a dictionary. A word takes about 0.2 ms, so that a text of 100,000 words, with a quarter of them distinct, takes about five seconds in one context. [Contexts and threads](/guide/contexts) shows how to divide the work.

## Latin

Latin needs no conversion. It has other traps, which this program avoids: the ligatures, which the analyzer does not read; the words in *V*, which may lose their analysis with their capital; and the made-up compounds, as in Greek. It uses `latin`, the context of the page on [Latin](/guide/latin#acquire-the-latin-data). If your edition writes macrons, remove them first.

```python
import re

from libmorpheus import Language

latin = library.context("latin-data", Language.LATIN)


def latin_lemmas(word):
    word = word.replace("æ", "ae").replace("œ", "oe")
    analyses = latin.analyze(word)
    # A word in V is read in both cases: its capital may hide it
    if not analyses or word[0] == "V":
        analyses += latin.analyze(word.lower())
    likely = [a for a in analyses if "-" not in a.lemma]
    return dict.fromkeys(
        a.lemma.rstrip("0123456789#") for a in likely or analyses
    )


text = "Verbum sæpe divisa virumque Venus appellantur"
for word in re.findall(r"\w+", text):
    print(word, *latin_lemmas(word))
# → Verbum verbum
# → sæpe saepe saepes saepis
# → divisa divido divisor
# → virumque vir virus
# → Venus Venus venus
# → appellantur appello
```

```js [node]
import { MorpheusLanguage } from "@libmorpheus/node";

const latin = library.createContext("latin-data", MorpheusLanguage.Latin);

async function latinLemmas(word) {
  const form = word.replaceAll("æ", "ae").replaceAll("œ", "oe");
  let analyses = await latin.analyze(form);
  // A word in V is read in both cases: its capital may hide it
  if (analyses.length === 0 || form.startsWith("V")) {
    const lower = await latin.analyze(form.toLowerCase());
    analyses = [...analyses, ...lower];
  }
  const likely = analyses.filter((a) => !a.lemma.includes("-"));
  return new Set(
    (likely.length > 0 ? likely : analyses)
      .map((a) => a.lemma.replace(/#?\d+$/, "")),
  );
}

const latinText = "Verbum sæpe divisa virumque Venus appellantur";
for (const [word] of latinText.matchAll(/[\p{L}\p{M}]+/gu)) {
  console.log(word, ...await latinLemmas(word));
}
// → Verbum verbum
// → sæpe saepe saepes saepis
// → divisa divido divisor
// → virumque vir virus
// → Venus Venus venus
// → appellantur appello
```

```js [wasm]
import { MorpheusLanguage } from "@libmorpheus/wasm";

const latin = morpheus.open({
  stemlib: morpheus.mountDirectory("latin-data", "/latin-data"),
  language: MorpheusLanguage.Latin,
});

function latinLemmas(word) {
  const form = word.replaceAll("æ", "ae").replaceAll("œ", "oe");
  const analyses = [...latin.analyze(form, { strictCase: false })];
  // A word in V is read in both cases: its capital may hide it
  if (analyses.length === 0 || form.startsWith("V")) {
    analyses.push(...latin.analyze(form.toLowerCase()));
  }
  const likely = analyses.filter((a) => !a.lemma.includes("-"));
  return new Set(
    (likely.length > 0 ? likely : analyses)
      .map((a) => a.lemma.replace(/#?\d+$/, "")),
  );
}

const latinText = "Verbum sæpe divisa virumque Venus appellantur";
for (const [word] of latinText.matchAll(/[\p{L}\p{M}]+/gu)) {
  console.log(word, ...latinLemmas(word));
}
// → Verbum verbum
// → sæpe saepe saepes saepis
// → divisa divido divisor
// → virumque vir virus
// → Venus Venus venus
// → appellantur appello
```
