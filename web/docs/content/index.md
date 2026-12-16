---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: libmorpheus
titleTemplate: Morphological analysis of Ancient Greek and Latin
description: "A modernization of the Morpheus morphological analyzer for Ancient Greek and Latin, as a thread-safe library for C, Python, Node.js, and WebAssembly."
layout: page
sidebar: false
home: true
---

<main>

<HomeIntro />

<div class="vp-doc home-example">

In the examples, `greek` is a context, open on a stem library, and Greek is in [Beta Code](/guide/greek-text), its transcription in ASCII: `e)/lusa` is ἔλυσα. [Getting started](/guide/getting-started) opens one.

```python
from libmorpheus import GenerationOptions, Number

# ἔλυσα: its lemma, and how it is made
for a in greek.analyze("e)/lusa"):
    print(a.lemma, a.augment, a.stem, a.ending, a.tense, a.mood)
# → lu/w e) lu_s a aorist indicative

# The dual of λόγος
for form in greek.generate("lo/gos", GenerationOptions(number=Number.DUAL)):
    print(form.surface, *form.grammatical_cases)
# → lo/goin dative genitive
# → lo/goii+n dative genitive
# → lo/gw accusative nominative vocative
```

```js [node]
import { MorpheusNumber } from "@libmorpheus/node";

// ἔλυσα: its lemma, and how it is made
for (const a of await greek.analyze("e)/lusa")) {
  console.log(a.lemma, a.augment, a.stem, a.ending, a.tense, a.mood);
}
// → lu/w e) lu_s a aorist indicative

// The dual of λόγος
const dual = { number: MorpheusNumber.Dual };
for (const form of await greek.generate("lo/gos", dual)) {
  console.log(form.surface, ...form.grammaticalCases);
}
// → lo/goin dative genitive
// → lo/goii+n dative genitive
// → lo/gw accusative nominative vocative
```

```js [wasm]
// ἔλυσα: its lemma, and how it is made; tense 4, the aorist, and mood 4,
// the indicative
for (const a of greek.analyze("e)/lusa")) {
  console.log(a.lemma, a.augment, a.stem, a.ending, a.tense, a.mood);
}
// → lu/w e) lu_s a 4 4

// The dual (number 2) of λόγος, with its cases, a sum of codes
for (const form of greek.generate("lo/gos", { number: 2 })) {
  console.log(form.surface, form.grammaticalCase);
}
// → lo/goin 12
// → lo/goii+n 12
// → lo/gw 50
```

```c
/* ἔλυσα: its lemma, and how it is made */
morpheus_result *result = NULL;
morpheus_analysis a;
if (morpheus_analyze(greek, (const uint8_t *)"e)/lusa", 7, 0, &result)
    == MORPHEUS_OK) {
  for (size_t i = 0; i < morpheus_result_count(result); i++) {
    if (morpheus_result_get(result, i, &a) == MORPHEUS_OK)
      printf("%s %s %s %s\n", a.lemma, a.augment, a.stem, a.ending);
  }
}
morpheus_result_free(result);

/* The dual of λόγος */
morpheus_generation_options dual = {
  .version = MORPHEUS_GENERATION_OPTIONS_VERSION,
  .struct_size = sizeof dual,
  .number = MORPHEUS_NUMBER_DUAL,
};
morpheus_generation_result *forms = NULL;
morpheus_generation form;
if (morpheus_generate(greek, (const uint8_t *)"lo/gos", 6, &dual, &forms)
    == MORPHEUS_OK) {
  for (size_t i = 0; i < morpheus_generation_result_count(forms); i++)
    if (morpheus_generation_result_get(forms, i, &form) == MORPHEUS_OK)
      puts(form.surface);
}
morpheus_generation_result_free(forms);
// → lu/w e) lu_s a
// → lo/goin
// → lo/goii+n
// → lo/gw
```

</div>

</main>
