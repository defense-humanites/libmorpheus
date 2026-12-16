---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Analysis options"
description: "Capitals, accents, crasis, verbs only, dialects: what each option of an analysis does, and which to use for running text."
---

# Analysis options

The options of an analysis say how strictly it reads the form: whether a capital counts, whether the accents must be right, which dialects are admitted. They hold for one call.

An analysis without options suits most texts.:in[python]{ The options are the members of `Option`, which combine with `|`: `greek.analyze(form, Option.STRICT_CASE | Option.IGNORE_ACCENTS)`.}:in[node]{ The options are the members of `MorpheusOption`, of type `bigint`, which combine with `|`: `greek.analyze(form, MorpheusOption.StrictCase | MorpheusOption.IgnoreAccents)`.}:in[wasm]{ The options are given by name, in an object, `greek.analyze(form, { ignoreAccents: true })`, or as the members of `MorpheusOption`, which combine with `|`.}:in[c]{ The options are the macros `MORPHEUS_OPTION_…`, which combine with `|`, in the fourth argument of `morpheus_analyze()`. Pass 0 for no options.}

## Capitals

Without an option, a form with a capital is also read without it, as running text needs: the first word of a sentence, or a verse, is found. :n[Option.STRICT_CASE / MorpheusOption.StrictCase / strictCase / MORPHEUS_OPTION_STRICT_CASE] requires the capitalization given. Λόγος then has no analysis, since the stem library has no proper noun of that name, and Ἀθῆναι keeps its own.

```python
from libmorpheus import Option

for form in "*lo/gos", "*)aqh=nai":
    strict = greek.analyze(form, Option.STRICT_CASE)
    print(form, len(greek.analyze(form)), len(strict))
# → *lo/gos 1 0
# → *)aqh=nai 1 1
```

```js [node]
import { MorpheusOption } from "@libmorpheus/node";

for (const form of ["*lo/gos", "*)aqh=nai"]) {
  const free = await greek.analyze(form);
  const strict = await greek.analyze(form, MorpheusOption.StrictCase);
  console.log(form, free.length, strict.length);
}
// → *lo/gos 1 0
// → *)aqh=nai 1 1
```

```js [wasm]
for (const form of ["*lo/gos", "*)aqh=nai"]) {
  const free = greek.analyze(form, { strictCase: false });
  const strict = greek.analyze(form);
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

:::: for wasm
::: warning The default of WebAssembly
`analyze()` of `@libmorpheus/wasm` requires the capitalization given, when it has no options or an object of options: ask otherwise with `strictCase: false`. With the bits of `MorpheusOption`, capitals are free unless you give `StrictCase`, as in the other languages.
:::
::::

The analyzer does not add a missing capital: `a)qh=nai` is not found. A word all in capitals has neither accents nor breathings: write it in lowercase, and use the next option. ΑΝΘΡΩΠΟΣ is found as `anqrwpos`, and not as `*a*n*q*r*w*p*o*s`.

## Accents

:n[Option.IGNORE_ACCENTS / MorpheusOption.IgnoreAccents / ignoreAccents / MORPHEUS_OPTION_IGNORE_ACCENTS] reads the form whatever its accents. It is for texts without accents, such as inscriptions or titles, and for queries typed without them. It finds more lemmas, right or wrong: use it when the analysis with accents has found nothing.

```python
from libmorpheus import Option

print(len(greek.analyze("logos")))
loose = greek.analyze("logos", Option.IGNORE_ACCENTS)
print([a.lemma for a in loose])
# → 0
# → ['lo/gos']
```

```js [node]
import { MorpheusOption } from "@libmorpheus/node";

console.log((await greek.analyze("logos")).length);
const loose = await greek.analyze("logos", MorpheusOption.IgnoreAccents);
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

**The breathing still counts.** When the form has none and is not found, the analyzer tries the smooth breathing, then the rough one, and keeps the first that answers: `odos` gives οὐδός, and not ὁδός. A word in ῥ-, such as `rhtwr`, and a proper noun that begins with a vowel, such as `*aqhnai`, are not found without their breathing. If your text has no breathings, analyze `o)dos` and `o(dos` both, and keep all the lemmas.

## Dialects

A dialect option leaves out the stems and the endings that belong to other dialects. λόγοιο, which is epic, has no analysis under :n[Option.DIALECT_ATTIC / MorpheusOption.DialectAttic / dialects: ["Attic"] / MORPHEUS_OPTION_DIALECT_ATTIC]. Several can be given together. They are for Greek: a Latin context refuses them.

The option does not act on the loss of the augment, which the analyzer admits for every verb: λύομεν keeps its reading as an imperfect. To leave that out too, filter the analyses by their flag, as in [Reading an analysis](/guide/reading-an-analysis#flags).

## Other options

| Option | Effect |
| --- | --- |
| :n[Option.VERBS_ONLY / MorpheusOption.VerbsOnly / verbsOnly / MORPHEUS_OPTION_VERBS_ONLY] | Returns only the analyses of verbs. |
| :n[Option.NO_CRASIS / MorpheusOption.NoCrasis / noCrasis / MORPHEUS_OPTION_NO_CRASIS] | Does not undo crasis: κἀγώ has no analysis. |
| :n[Option.QUICK / MorpheusOption.Quick / quick / MORPHEUS_OPTION_QUICK] | Stops at the first part of the dictionary that has the form: φιλῶν is then a noun, and the verbs that it may come from are left out. |
| :n[Option.HQ_DICTIONARY / MorpheusOption.HqDictionary / hqDictionary / MORPHEUS_OPTION_HQ_DICTIONARY] | Reads another dictionary, whose files neither dataset holds: the call fails without them. |

## For running text

Analyze each word without options first. When nothing is found, try again without accents, and take what this finds as less certain. [Lemmatize a text](/guide/recipes/lemmatize-a-text) makes the two attempts.:in[wasm]{ Give `strictCase: false` from the first: it is what the other languages do without options.}
