---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Latin"
description: "Analyze and generate Latin: the stem library that has it, the spelling of u and v, i and j, macrons, enclitics, and what the Latin data leave out."
keywords: "declension, conjugation, macrons, diacritics"
---

# Latin

Latin is analyzed and generated as Greek is, with the same calls, over another stem library: that of Perseids. It needs no transcription. This page acquires the data, beside those of Greek or alone, and says how to write Latin for the analyzer.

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

:in[node wasm c]{`--with-gener` adds the index that [generation](/guide/generation#latin) needs. }:in[python]{[Generation](/guide/generation#latin) needs an index, which this command does not prepare. }

### Beside Greek

After the program of [Getting started](/guide/getting-started#analyze-a-form), open a second context, for Latin:

```python
from libmorpheus import Language

latin = library.context("latin-data", Language.LATIN)
for a in latin.analyze("rosarum"):
    print(a.lemma, a.part_of_speech, a.grammatical_cases, a.mood)
# → rodo verb ('genitive',) participle
# → rosa noun ('genitive',) None
```

```js [node]
const latin = library.createContext("latin-data", MorpheusLanguage.Latin);
for (const a of await latin.analyze("rosarum")) {
  console.log(a.lemma, a.partOfSpeech, a.grammaticalCases, a.mood);
}
// → rodo verb [ 'genitive' ] participle
// → rosa noun [ 'genitive' ] null
```

```js [wasm]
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

### For Latin alone

If you do not work on Greek, [install the package](/guide/getting-started#install), run the command above:in[python node]{, and acquire the native library}:in[c]{, take the native library as Getting started does}.:in[node]{ `npx libmorpheus-setup --dataset perseids --with-gener --data-output latin-data` does both at once, with the whole dataset.}

::: for python node
```sh [python]
libmorpheus-native --output morpheus-native
```

```sh [node]
npx libmorpheus-native --output morpheus-native
```
:::

This program then replaces that of Getting started, on all the pages about Latin:

```python
import json
from pathlib import Path

from libmorpheus import Language, Library

native = Path("morpheus-native")
receipt = json.loads((native / "MORPHEUS-NATIVE.json").read_text())

library = Library(native / receipt["libraryPath"])
latin = library.context("latin-data", Language.LATIN)

for a in latin.analyze("amabat"):
    print(a.lemma, a.person, a.tense, a.mood)
# → amo third imperfect indicative
```

```js [node]
import { MorpheusLanguage, MorpheusLibrary } from "@libmorpheus/node";
import { nativeLibraryPath } from "@libmorpheus/node/native";

const library = new MorpheusLibrary(nativeLibraryPath("morpheus-native"));
const latin = library.createContext("latin-data", MorpheusLanguage.Latin);

for (const a of await latin.analyze("amabat")) {
  console.log(a.lemma, a.person, a.tense, a.mood);
}
// → amo third imperfect indicative
```

```js [wasm]
import { createMorpheus, MorpheusLanguage } from "@libmorpheus/wasm";

const morpheus = await createMorpheus();
const latin = morpheus.open({
  stemlib: morpheus.mountDirectory("latin-data", "/latin-data"),
  language: MorpheusLanguage.Latin,
});

for (const a of latin.analyze("amabat")) {
  console.log(a.lemma, a.person, a.tense, a.mood);
}
// → amo 3 2 4
```

```c
#include <morpheus/morpheus.h>
#include <stdio.h>
#include <string.h>

int main(void) {
  const char *path = "latin-data", *form = "amabat";
  morpheus_context *latin = NULL;
  morpheus_result *result = NULL;
  morpheus_analysis a;

  if (morpheus_open_path(MORPHEUS_ABI_VERSION, (const uint8_t *)path,
                         strlen(path), MORPHEUS_LANGUAGE_LATIN, &latin)
      != MORPHEUS_OK)
    return 1;
  if (morpheus_analyze(latin, (const uint8_t *)form, strlen(form), 0,
                       &result) == MORPHEUS_OK)
    for (size_t i = 0; i < morpheus_result_count(result); i++)
      if (morpheus_result_get(result, i, &a) == MORPHEUS_OK)
        printf("%s %u %u %u\n", a.lemma, a.person, a.tense, a.mood);

  morpheus_result_free(result);
  morpheus_close(latin);
  return 0;
}
// → amo 3 2 4
```

The examples below go on from one or the other, with `latin` open. Close it at the end of the program.

## How Latin is written

- ***u* and *v*, *i* and *j*.** The stem library writes `v` and `j`, and the analyzer reads most words in both spellings: *uirtus* has the lemma `virtus`, and *iam* the lemma `jam`. If your text has the *v*, keep it: a few words need it, as *sive*, since *siue* gives only *si*. When you search for a lemma, spell it with *v* and *j*; `Iuppiter` is an exception.
- **Quantities.** Give the forms without macrons or breves: *virtūs* has no analysis. The results mark the long vowels with `_`.
- **Diaereses.** Give the forms without them: *poëta* and *aër* have no analysis, and *poeta* and *aer* do.
- **Capitals.** A word with a capital is also read as the same word in lowercase, unless [the option](/guide/analysis-options#capitals) requires the capital. It keeps its readings as a name: *Iam* gives `Ia` and `jam`. A proper noun needs its capital: *roma* is not found.
- **Words all in capitals.** They are read in the same way, with *V* or *U* for both letters: *VIRTVS* and *UIRTUS* are *virtus*, and *EVACVATVR* is *evacuatur*.
- **Punctuation.** A comma, a question mark, a square bracket, or a straight quotation mark around the word does no harm: *nostra?* is *nostra*. Remove parentheses, single quotation marks, and the marks that are not ASCII, such as “ ” or an em dash: the word has no analysis with them. A single quotation mark is accepted at its beginning alone.
- **[Enclitics](/guide/glossary#enclitic).** The analyzer removes *-que*, *-ne*, and the like: it analyzes *virumque* as *virum*. No field names the enclitic: to find it, compare the form with the workword, without its `_` and `^`.
- **Ligatures.** Write `ae` and `oe`: *sæpe* has no analysis. [The function below](#clean-a-text) undoes them, with the macrons and the diaereses.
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

## Clean a text

An edition with macrons, diaereses, or ligatures needs this before each word is analyzed:

```python
import unicodedata

LIGATURES = {"æ": "ae", "œ": "oe", "Æ": "Ae", "Œ": "Oe"}


def clean(word):
    """Latin as the analyzer reads it."""
    # Each mark apart from its letter: then the marks go
    letters = unicodedata.normalize("NFD", word)
    letters = "".join(c for c in letters if not unicodedata.combining(c))
    return "".join(LIGATURES.get(c, c) for c in letters)


for word in "virtūs", "poëta", "sæpe", "aëris":
    form = clean(word)
    print(word, form, len(latin.analyze(word)), len(latin.analyze(form)))
# → virtūs virtus 0 1
# → poëta poeta 0 3
# → sæpe saepe 0 3
# → aëris aeris 0 6
```

```js
const LIGATURES = { æ: "ae", œ: "oe", Æ: "Ae", Œ: "Oe" };

/** Latin as the analyzer reads it. */
function clean(word) {
  // Each mark apart from its letter: then the marks go
  return word.normalize("NFD").replace(/\p{M}/gu, "")
    .replace(/[æœÆŒ]/g, (ligature) => LIGATURES[ligature]);
}

for (const word of ["virtūs", "poëta", "sæpe", "aëris"]) {
  const form = clean(word);
  const [asIs, cleaned] = [
    await latin.analyze(word),
    await latin.analyze(form),
  ];
  console.log(word, form, asIs.length, cleaned.length);
}
// → virtūs virtus 0 1
// → poëta poeta 0 3
// → sæpe saepe 0 3
// → aëris aeris 0 6
```

::: for c
In C, do it beforehand, with ICU or another library: the engine reads bytes, and has no table of Unicode.
:::

The macrons of an edition say more than the analyzer can: keep the word as it was, beside its analyses.

## Next steps

- [Annotate a text](/guide/recipes/annotate-a-text#latin) makes a table of the words of Caesar, with their lemmas and their grammar.
- [Lemmatize a text](/guide/recipes/lemmatize-a-text#latin) and [Search a text by lemma](/guide/recipes/search-by-lemma) have a Latin program too.
- [Generation](/guide/generation#latin) gives the forms of a Latin lemma, and [Scansion](/guide/scansion) scans Latin verse.

## What is missing

The Latin vocabulary is smaller than the Greek one, and some archaic and late forms are missing. [Generation](/guide/generation#latin) gives the forms that analysis reads, and so the late spellings that it accepts, as the active perfect of deponents (*causavi*).
