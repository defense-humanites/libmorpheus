---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Latin"
description: "Analyze Latin: the stem library that has it, the spelling of u and v, i and j, macrons, enclitics, and what the Latin data leave out."
---

# Latin

Latin is analyzed as Greek is, with the same calls, over another stem library: that of Perseids, which holds both languages. This page acquires it, and says how Latin is written.

## Acquire the Latin data

```sh [python]
libmorpheus-data --dataset perseids --subset runtime --languages lat \
  --output ./latin-data
```

```sh [node]
npx libmorpheus-data --dataset perseids --subset runtime \
  --languages lat --output ./latin-data
```

```sh [wasm c]
npx @libmorpheus/data --dataset perseids --subset runtime \
  --languages lat --output ./latin-data
```

Open a context on it, for Latin:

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

const roman = library.createContext("latin-data", MorpheusLanguage.Latin);
for (const a of await roman.analyze("rosarum")) {
  console.log(a.lemma, a.partOfSpeech, a.grammaticalCases, a.mood);
}
// → rodo verb [ 'genitive' ] participle
// → rosa noun [ 'genitive' ] null
```

```js [wasm]
import { MorpheusLanguage } from "@libmorpheus/wasm";

const roman = morpheus.open({
  stemlib: morpheus.mountDirectory("latin-data", "/latin-data"),
  language: MorpheusLanguage.Latin,
});
for (const a of roman.analyze("rosarum")) {
  console.log(a.lemma, a.partOfSpeech, a.grammaticalCase, a.mood);
}
// → rodo 2 8 7
// → rosa 1 8 0
```

```c
const char *path = "latin-data";
morpheus_context *roman = NULL;
morpheus_result *result = NULL;
morpheus_analysis a;
if (morpheus_open_path(MORPHEUS_ABI_VERSION, (const uint8_t *)path,
                       strlen(path), MORPHEUS_LANGUAGE_LATIN, &roman)
      == MORPHEUS_OK &&
    morpheus_analyze(roman, (const uint8_t *)"rosarum", 7, 0, &result)
      == MORPHEUS_OK) {
  for (size_t i = 0; i < morpheus_result_count(result); i++)
    if (morpheus_result_get(result, i, &a) == MORPHEUS_OK)
      printf("%s %u %u\n", a.lemma, a.part_of_speech, a.mood);
}
morpheus_result_free(result);
morpheus_close(roman);
// → rodo 2 7
// → rosa 1 0
```

*rosarum* is the genitive plural of *rosa*, and also that of the participle of *rodo*, which only its quantity tells apart: the workwords are `ro_sa_rum` and `rosa_rum`.

## How Latin is written

- ***u* and *v*, *i* and *j*.** The stem library writes `v` and `j`, and the analyzer reads both spellings: *uirtus* has the lemma `virtus`, and *iam* the lemma `jam`. Look for a lemma with its *v* and its *j*.
- **Quantities.** Give the forms without macrons: *virtūs* has no analysis. The results mark the long vowels with `_`.
- **Capitals.** A word in capitals is read in small letters, unless [the option](/guide/analysis-options#capitals) requires its capitals. A proper noun needs its capital: *roma* is not found.
- **Enclitics.** *-que*, *-ne*, and the like are taken off: *virumque* is analyzed as *virum*. No field names the enclitic: compare the workword with the form.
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

## What is missing

The Latin vocabulary is smaller than the Greek one, and some archaic and late forms are missing. Generation does not exist for Latin, and the dialect options do not apply to it.
