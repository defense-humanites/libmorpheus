---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Analysis options"
description: "Capitals, accents, crasis, verbs only, dialects: what each option of an analysis does, and which to use for running text."
keywords: "uppercase, lowercase, case-insensitive, diacritics, unaccented"
---

# Analysis options

The options of an analysis say how strictly it reads the form: whether a capital counts, whether the accents must be right, which dialects are admitted. They hold for one call.

An analysis without options suits most texts.:in[python]{ The options are the members of `AnalysisOption`, which combine with `|`: `greek.analyze(form, AnalysisOption.STRICT_CASE | AnalysisOption.IGNORE_ACCENTS)`. Before 0.9.0, the class was named `Option`, and this name still works.}:in[node]{ The options are the members of `MorpheusAnalysisOption`, of type `bigint`, which combine with `|`: `greek.analyze(form, MorpheusAnalysisOption.StrictCase | MorpheusAnalysisOption.IgnoreAccents)`. Before 0.9.0, it was named `MorpheusOption`, and this name still works.}:in[wasm]{ The options are given by name, in an object, `greek.analyze(form, { ignoreAccents: true })`, or as the members of `MorpheusAnalysisOption`, which combine with `|`. Before 0.8.0, it was named `MorpheusOption`, and this name still works.}:in[c]{ The options are the macros `MORPHEUS_OPTION_…`, which combine with `|`, in the fourth argument of `morpheus_analyze()`. Pass 0 for no options.}

## Capitals

Without an option, a form with a capital is also read without it, as running text needs: the first word of a sentence, or a verse, is found. :n[AnalysisOption.STRICT_CASE / MorpheusAnalysisOption.StrictCase / strictCase / MORPHEUS_OPTION_STRICT_CASE] requires the capitalization given. Λόγος then has no analysis, since the stem library has no proper noun of that name, and Ἀθῆναι keeps its own.

```python
from libmorpheus import AnalysisOption

for form in "*lo/gos", "*)aqh=nai":
    strict = greek.analyze(form, AnalysisOption.STRICT_CASE)
    print(form, len(greek.analyze(form)), len(strict))
# → *lo/gos 1 0
# → *)aqh=nai 1 1
```

```js [node]
import { MorpheusAnalysisOption } from "@libmorpheus/node";

for (const form of ["*lo/gos", "*)aqh=nai"]) {
  const free = await greek.analyze(form);
  const strict = await greek.analyze(
    form,
    MorpheusAnalysisOption.StrictCase,
  );
  console.log(form, free.length, strict.length);
}
// → *lo/gos 1 0
// → *)aqh=nai 1 1
```

```js [wasm]
for (const form of ["*lo/gos", "*)aqh=nai"]) {
  const free = greek.analyze(form);
  const strict = greek.analyze(form, { strictCase: true });
  console.log(form, free.length, strict.length);
}
// → *lo/gos 1 0
// → *)aqh=nai 1 1
```

```c
const char *forms[] = {"*lo/gos", "*)aqh=nai"};
const morpheus_options options[] = {0, MORPHEUS_OPTION_STRICT_CASE};
for (int f = 0; f < 2; f++) {
  printf("%s", forms[f]);
  for (int o = 0; o < 2; o++) {
    morpheus_result *result = NULL;
    if (morpheus_analyze(greek, (const uint8_t *)forms[f],
                         strlen(forms[f]), options[o], &result)
        == MORPHEUS_OK)
      printf(" %zu", morpheus_result_count(result));
    morpheus_result_free(result);
  }
  printf("\n");
}
// → *lo/gos 1 0
// → *)aqh=nai 1 1
```

The analyzer does not add a missing capital: `a)qh=nai` is not found. A word all in capitals has neither accents nor breathings: use the next option. ΑΝΘΡΩΠΟΣ is then found, as `*a*n*q*r*w*p*o*s` or `anqrwpos`; for a name, ΑΘΗΝΑΙ, keep a capital, `*aqhnai`.

## Accents

:n[AnalysisOption.IGNORE_ACCENTS / MorpheusAnalysisOption.IgnoreAccents / ignoreAccents / MORPHEUS_OPTION_IGNORE_ACCENTS] reads the form whatever its accents. It is for texts without accents, such as inscriptions or titles, and for queries typed without them. It finds more lemmas, right or wrong: use it when the analysis with accents has found nothing.

```python
from libmorpheus import AnalysisOption

print(len(greek.analyze("logos")))
loose = greek.analyze("logos", AnalysisOption.IGNORE_ACCENTS)
print([a.lemma for a in loose])
# → 0
# → ['lo/gos']
```

```js [node] goes-on
console.log((await greek.analyze("logos")).length);
const loose = await greek.analyze(
  "logos",
  MorpheusAnalysisOption.IgnoreAccents,
);
console.log(loose.map((a) => a.lemma));
// → 0
// → [ 'lo/gos' ]
```

```js [wasm]
console.log(greek.analyze("logos").length);
const loose = greek.analyze("logos", { ignoreAccents: true });
console.log(loose.map((a) => a.lemma));
// → 0
// → [ 'lo/gos' ]
```

```c
morpheus_result *result = NULL;
morpheus_analysis a;
if (morpheus_analyze(greek, (const uint8_t *)"logos", 5,
                     MORPHEUS_OPTION_IGNORE_ACCENTS, &result)
      == MORPHEUS_OK &&
    morpheus_result_get(result, 0, &a) == MORPHEUS_OK)
  puts(a.lemma);
morpheus_result_free(result);
// → lo/gos
```

**A word without a breathing is read with both**: `odos` gives ὁδός and οὐδός, `*aqhnai` gives Ἀθῆναι, and `rhtwr` gives ῥήτωρ. The shortest words then have many lemmas: `en` is ἐν, but also εἷς, εἰμί, and ἵημι. A breathing that is written counts: `o)dos` gives οὐδός alone. But when nothing is found with it, the analyzer tries the other one: `o)tan` gives ὅταν.

## Dialects

A dialect option leaves out the stems and the endings that belong to other dialects. λόγοιο, which is epic, has no analysis under :n[AnalysisOption.DIALECT_ATTIC / MorpheusAnalysisOption.DialectAttic / dialects: ["Attic"] / MORPHEUS_OPTION_DIALECT_ATTIC]. Several can be given together. They are for Greek: a Latin context refuses them.

The option does not act on the loss of the augment, which the analyzer admits for every verb: λύομεν keeps its reading as an imperfect. To leave that out too, filter the analyses by their flag, as in [Reading an analysis](/guide/reading-an-analysis#flags).

## Other options

| Option | Effect |
| --- | --- |
| :n[AnalysisOption.VERBS_ONLY / MorpheusAnalysisOption.VerbsOnly / verbsOnly / MORPHEUS_OPTION_VERBS_ONLY] | Returns only the analyses of verbs. |
| :n[AnalysisOption.NO_CRASIS / MorpheusAnalysisOption.NoCrasis / noCrasis / MORPHEUS_OPTION_NO_CRASIS] | Does not undo crasis: κἀγώ has no analysis. |
| :n[AnalysisOption.QUICK / MorpheusAnalysisOption.Quick / quick / MORPHEUS_OPTION_QUICK] | Stops at the first part of the dictionary that has the form: φιλῶν is then a noun, and the verbs that it may come from are left out. The other spellings that the analyzer tries, such as the lowercase one of a capitalized word, each have their own search: *Ξάνθου* is the name Ξάνθος, and still the verb ξανθόω. |
| :n[AnalysisOption.HQ_DICTIONARY / MorpheusAnalysisOption.HqDictionary / hqDictionary / MORPHEUS_OPTION_HQ_DICTIONARY] | Reads another dictionary, whose files neither dataset holds: the call fails without them. |

## For running text

Analyze each word without options first. When nothing is found, try again without accents, and take what this finds as less certain. [Lemmatize a text](/guide/recipes/lemmatize-a-text) makes the two attempts.
