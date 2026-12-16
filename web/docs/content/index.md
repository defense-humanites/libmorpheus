---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: libmorpheus
titleTemplate: Morphological analysis of Ancient Greek and Latin
description: "A modernization of the Morpheus morphological analyzer for Ancient Greek and Latin, as a thread-safe library for C, Python, Node.js, and WebAssembly."
layout: page
sidebar: false
home: true
---

<HomeIntro />

<div class="vp-doc home-example">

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
// ἔλυσα: its lemma, and how it is made
for (const a of greek.analyze("e)/lusa")) {
  console.log(a.lemma, a.augment, a.stem, a.ending, a.tense, a.mood);
}
// → lu/w e) lu_s a 4 4

// The dual (2) of λόγος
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
// → lu/w e) lu_s a
```

`greek` is a context, open on a stem library, and Greek is in Beta Code: [Getting started](/guide/getting-started) opens one, in the language of your choice.

</div>
