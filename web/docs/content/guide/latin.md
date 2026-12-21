---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Latin"
description: "Analyze and generate Latin: the stem library that has it, the spelling of u and v, i and j, macrons, enclitics, and what the Latin data leave out."
keywords: "declension, conjugation, macrons, diacritics"
---

# Latin

Latin is analyzed and generated as Greek is, with the same calls, over another stem library: that of Perseids. This page acquires it, and says how to write Latin for the analyzer. Its examples go on from the program of [Getting started](/guide/getting-started#analyze-a-form).

## Acquire the Latin data

```sh [python]
libmorpheus-data --dataset perseids --subset runtime --languages lat \
  --output ./latin-data
```

```sh [node]
npx libmorpheus-data --dataset perseids --subset runtime \
  --languages lat --with-gener --output ./latin-data
```

```sh [wasm c]
npx @libmorpheus/data --dataset perseids --subset runtime \
  --languages lat --with-gener --output ./latin-data
```

:in[python]{If you work on Latin alone, `libmorpheus-setup --dataset perseids` acquires the native library and the data at once: open `morpheus-data` in place of `latin-data`. }:in[node]{If you work on Latin alone, `npx libmorpheus-setup --dataset perseids` acquires the native library and the data at once: open `morpheus-data` in place of `latin-data`. }:in[node wasm c]{`--with-gener` adds the index that [generation](/guide/generation#latin) needs. }:in[python]{[Generation](/guide/generation#latin) needs an index, which this command does not prepare. }Open a context on the directory, for Latin:

```python
from libmorpheus import Language

latin = library.context("latin-data", Language.LATIN)
for a in latin.analyze("rosarum"):
    print(a.lemma, a.part_of_speech, a.grammatical_cases, a.mood)
# → rodo verb ('genitive',) participle
# → rosa noun ('genitive',) None
```

```js [node]
import { MorpheusLanguage } from "@libmorpheus/node";

const latin = library.createContext("latin-data", MorpheusLanguage.Latin);
for (const a of await latin.analyze("rosarum")) {
  console.log(a.lemma, a.partOfSpeech, a.grammaticalCases, a.mood);
}
// → rodo verb [ 'genitive' ] participle
// → rosa noun [ 'genitive' ] null
```

```js [wasm]
import { MorpheusLanguage } from "@libmorpheus/wasm";

const latin = morpheus.open({
  stemlib: morpheus.mountDirectory("latin-data", "/latin-data"),
  language: MorpheusLanguage.Latin,
});
for (const a of latin.analyze("rosarum")) {
  console.log(a.lemma, a.partOfSpeech, a.grammaticalCase, a.mood);
}
// → rodo 2 8 7
// → rosa 1 8 0
```

```c
const char *path = "latin-data";
morpheus_context *latin = NULL;
morpheus_result *result = NULL;
morpheus_analysis a;
if (morpheus_open_path(MORPHEUS_ABI_VERSION, (const uint8_t *)path,
                       strlen(path), MORPHEUS_LANGUAGE_LATIN, &latin)
      == MORPHEUS_OK &&
    morpheus_analyze(latin, (const uint8_t *)"rosarum", 7, 0, &result)
      == MORPHEUS_OK) {
  for (size_t i = 0; i < morpheus_result_count(result); i++)
    if (morpheus_result_get(result, i, &a) == MORPHEUS_OK)
      printf("%s %u %u\n", a.lemma, a.part_of_speech, a.mood);
}
morpheus_result_free(result);
// → rodo 2 7
// → rosa 1 0
```

*rosarum* is the genitive plural of *rosa*, and also that of the participle of *rodo*. Only the quantity of the first vowel tells them apart, which the field `workword` gives: `rosa_rum` and `ro_sa_rum`.

The examples below go on from this one, with `latin` open. Close it with the others, at the end of the program.

## How Latin is written

- ***u* and *v*, *i* and *j*.** The stem library writes `v` and `j`, and the analyzer reads most words in both spellings: *uirtus* has the lemma `virtus`, and *iam* the lemma `jam`. A few words need their *v*: *uua* has no analysis, and *siue* gives only *si*. If your text has the *v*, keep it. When you search for a lemma, spell it with *v* and *j*; `Iuppiter` is an exception.
- **Quantities.** Give the forms without macrons: *virtūs* has no analysis. The results mark the long vowels with `_`.
- **Capitals.** A word with a capital is also read as the same word in lowercase, unless [the option](/guide/analysis-options#capitals) requires the capital. It keeps its readings as a name: *Iam* gives `Ia` and `jam`. A proper noun needs its capital: *roma* is not found.
- **Words all in capitals.** They are read in the same way, with *V* for both letters: *VIRTVS* is *virtus*, and *EVACVATVR* is *evacuatur*.
- **Punctuation.** A comma, a question mark, a square bracket, or a straight quotation mark around the word does no harm: *nostra?* is *nostra*. Remove parentheses, single quotation marks, and the marks that are not ASCII, such as “ ” or an em dash: the word has no analysis with them.
- **Enclitics.** The analyzer removes *-que*, *-ne*, and the like: it analyzes *virumque* as *virum*. No field names the enclitic: to find it, compare the form with the workword, without its `_` and `^`.
- **Ligatures.** Write `ae` and `oe`: *sæpe* has no analysis.
- **Hyphens.** A lemma with a hyphen is a compound that the engine made up: *divisa* is under `divido`, and also under `dis-video`. Prefer the others, when there are any.
- **Homographs.** A number follows the lemma: `sum#1`, `os#1`, `os#2`.

```python
for form in "uirtus", "iam", "virumque", "os":
    print(form, sorted({a.lemma for a in latin.analyze(form)}))
# → uirtus ['virtus']
# → iam ['jam']
# → virumque ['vir', 'virus']
# → os ['os#1', 'os#2']
```

```js [node]
for (const form of ["uirtus", "iam", "virumque", "os"]) {
  const analyses = await latin.analyze(form);
  console.log(form, [...new Set(analyses.map((a) => a.lemma))]);
}
// → uirtus [ 'virtus' ]
// → iam [ 'jam' ]
// → virumque [ 'vir', 'virus' ]
// → os [ 'os#1', 'os#2' ]
```

```js [wasm]
for (const form of ["uirtus", "iam", "virumque", "os"]) {
  const analyses = latin.analyze(form);
  console.log(form, [...new Set(analyses.map((a) => a.lemma))]);
}
// → uirtus [ 'virtus' ]
// → iam [ 'jam' ]
// → virumque [ 'vir', 'virus' ]
// → os [ 'os#1', 'os#2' ]
```

```c
const char *forms[] = {"uirtus", "iam", "virumque", "os"};
for (int f = 0; f < 4; f++) {
  morpheus_result *result = NULL;
  morpheus_analysis a;
  printf("%s", forms[f]);
  if (morpheus_analyze(latin, (const uint8_t *)forms[f],
                       strlen(forms[f]), 0, &result) == MORPHEUS_OK)
    for (size_t i = 0; i < morpheus_result_count(result); i++)
      if (morpheus_result_get(result, i, &a) == MORPHEUS_OK)
        printf(" %s", a.lemma);
  printf("\n");
  morpheus_result_free(result);
}
// → uirtus virtus
// → iam jam
// → virumque vir vir virus virus virus
// → os os#1 os#2
```

## What is missing

The Latin vocabulary is smaller than the Greek one, and some archaic and late forms are missing. [Generation](/guide/generation#latin) gives the forms that analysis reads, and so the late spellings that it accepts, as the active perfect of deponents (*causavi*).
