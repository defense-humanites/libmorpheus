---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Lemmatize a text"
description: "From a text in Greek script to the lemmas of each word, with a second try without accents, and what the analyzer leaves you to decide."
keywords: "lemmatization, lemmatisation, lemmatizer, lemmatiser, lemmatise, stemming, tokenize, tokenization"
---

# Lemmatize a text

This recipe gives the lemmas of each word of a Greek text. It divides the text into words, converts each to Beta Code, analyzes it, and tries again without accents when nothing is found.

It goes on from the program of [Getting started](/guide/getting-started#analyze-a-form), which opens `greek`: follow that page first. The conversion is that of the greek-conversion library, which [Greek text and Beta Code](/guide/greek-text#convert-a-text) installs.:in[python]{ To read the text from a file, write `text = Path("my-text.txt").read_text(encoding="utf-8")`.}:in[node wasm]{ To read the text from a file, write `const text = await readFile("my-text.txt", "utf8")`, with `readFile` from `node:fs/promises`.}:in[c]{ There is no such library in C: convert the text to Beta Code beforehand, and the rest is the loop of Getting started.}

```python
import re
import unicodedata

from greek_conversion import convert
from libmorpheus import AnalysisOption

WORD = re.compile(r"\w+[’᾽᾿']?")


def lemmas(word):
    form = convert(word, "greek", "beta-code")
    analyses = greek.analyze(form)
    if not analyses:
        analyses = greek.analyze(form, AnalysisOption.IGNORE_ACCENTS)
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
import { MorpheusAnalysisOption } from "@libmorpheus/node";

const WORD = /[\p{L}\p{M}]+[’᾽᾿']?/gu;

async function lemmas(word) {
  const form = convert(word, "greek", "beta-code");
  let analyses = await greek.analyze(form);
  if (analyses.length === 0) {
    analyses = await greek.analyze(
      form,
      MorpheusAnalysisOption.IgnoreAccents,
    );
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

const WORD = /[\p{L}\p{M}]+[’᾽᾿']?/gu;

function lemmas(word) {
  const form = convert(word, "greek", "beta-code");
  let analyses = greek.analyze(form);
  if (analyses.length === 0) {
    analyses = greek.analyze(form, { ignoreAccents: true });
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

Some can be left out at once, when the form has other analyses: the compounds that the engine made up by itself, whose lemma has a hyphen, and, in Attic prose, the past tenses without [augment](/guide/glossary#augment). Do it before the conversion, which writes the hyphen otherwise:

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

- **let the rest of the text decide**: prefer the lemma that its other words support, as [Annotate a text](/guide/recipes/annotate-a-text#choose-a-lemma) does;
- **use a tagger**, trained on annotated sentences, and keep the analysis that agrees with the part of speech and the case that it predicts.

Keep a list of the words without analysis: they are mostly proper nouns and rare words, which the stem library lacks.

## A long text

The same words come back often in a text: keep the lemmas of those already analyzed, in a dictionary. A word takes 0.1 to 0.2 ms, according to the computer, so that a text of 100,000 words, with a quarter of them distinct, takes two to five seconds in one context. [Contexts and threads](/guide/contexts) shows how to divide the work.

## Latin

Latin needs no conversion. This program avoids two other traps: the signs that the analyzer does not read, macrons, diaereses, and ligatures, and the made-up compounds, as in Greek. It uses `latin`, the context that the page on [Latin](/guide/latin#acquire-the-latin-data) opens.

```python
import re
import unicodedata

LIGATURES = {"æ": "ae", "œ": "oe", "Æ": "Ae", "Œ": "Oe"}


def clean(word):
    letters = unicodedata.normalize("NFD", word)
    letters = "".join(c for c in letters if not unicodedata.combining(c))
    return "".join(LIGATURES.get(c, c) for c in letters)


def latin_lemmas(word):
    analyses = latin.analyze(clean(word))
    likely = [a for a in analyses if "-" not in a.lemma]
    return dict.fromkeys(
        a.lemma.rstrip("0123456789#") for a in likely or analyses
    )


text = "Verbum sæpe dīvīsa virumque Venus appellantur"
for word in re.findall(r"\w+", unicodedata.normalize("NFC", text)):
    print(word, *latin_lemmas(word))
# → Verbum verbum
# → sæpe saepe saepes saepis
# → dīvīsa divido
# → virumque vir virus
# → Venus Venus venus
# → appellantur appello
```

```js [node]
const LIGATURES = { æ: "ae", œ: "oe", Æ: "Ae", Œ: "Oe" };
const clean = (word) =>
  word.normalize("NFD").replace(/\p{M}/gu, "")
    .replace(/[æœÆŒ]/g, (ligature) => LIGATURES[ligature]);

async function latinLemmas(word) {
  const analyses = await latin.analyze(clean(word));
  const likely = analyses.filter((a) => !a.lemma.includes("-"));
  return new Set(
    (likely.length > 0 ? likely : analyses)
      .map((a) => a.lemma.replace(/#?\d+$/, "")),
  );
}

const latinText = "Verbum sæpe dīvīsa virumque Venus appellantur"
  .normalize("NFC");
for (const [word] of latinText.matchAll(/[\p{L}\p{M}]+/gu)) {
  console.log(word, ...await latinLemmas(word));
}
// → Verbum verbum
// → sæpe saepe saepes saepis
// → dīvīsa divido
// → virumque vir virus
// → Venus Venus venus
// → appellantur appello
```

```js [wasm]
const LIGATURES = { æ: "ae", œ: "oe", Æ: "Ae", Œ: "Oe" };
const clean = (word) =>
  word.normalize("NFD").replace(/\p{M}/gu, "")
    .replace(/[æœÆŒ]/g, (ligature) => LIGATURES[ligature]);

function latinLemmas(word) {
  const analyses = latin.analyze(clean(word));
  const likely = analyses.filter((a) => !a.lemma.includes("-"));
  return new Set(
    (likely.length > 0 ? likely : analyses)
      .map((a) => a.lemma.replace(/#?\d+$/, "")),
  );
}

const latinText = "Verbum sæpe dīvīsa virumque Venus appellantur"
  .normalize("NFC");
for (const [word] of latinText.matchAll(/[\p{L}\p{M}]+/gu)) {
  console.log(word, ...latinLemmas(word));
}
// → Verbum verbum
// → sæpe saepe saepes saepis
// → dīvīsa divido
// → virumque vir virus
// → Venus Venus venus
// → appellantur appello
```

```c
/* The words of the text, which has no macron and no ligature */
const char *text = "Verbum saepe divisa virumque Venus appellantur";
const char *letters = "abcdefghijklmnopqrstuvwxyz"
                      "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
for (const char *word = text; *(word += strcspn(word, letters));) {
  size_t length = strspn(word, letters);
  printf("%.*s", (int)length, word);
  morpheus_result *result = NULL;
  morpheus_analysis a;
  if (morpheus_analyze(latin, (const uint8_t *)word, length, 0, &result)
      == MORPHEUS_OK) {
    size_t count = morpheus_result_count(result), likely = 0;
    for (size_t i = 0; i < count; i++)
      if (morpheus_result_get(result, i, &a) == MORPHEUS_OK)
        likely += strchr(a.lemma, '-') == NULL;
    /* The analyses come sorted: a lemma follows itself */
    char last[MORPHEUS_TEXT_CAPACITY] = "";
    for (size_t i = 0; i < count; i++) {
      if (morpheus_result_get(result, i, &a) != MORPHEUS_OK) continue;
      if (likely > 0 && strchr(a.lemma, '-') != NULL) continue;
      a.lemma[strcspn(a.lemma, "#0123456789")] = '\0';
      if (strcmp(a.lemma, last) != 0) printf(" %s", a.lemma);
      strcpy(last, a.lemma);
    }
  }
  morpheus_result_free(result);
  printf("\n");
  word += length;
}
// → Verbum verbum
// → saepe saepe saepes saepis
// → divisa divido
// → virumque vir virus
// → Venus Venus venus
// → appellantur appello
```
