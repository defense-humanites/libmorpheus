---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: libmorpheus
titleTemplate: Morphological analysis of Ancient Greek and Latin
description: "A library for Python, Node.js, WebAssembly, and C that analyzes Ancient Greek and Latin word forms, generates the inflected forms of a lemma, and scans verse. It modernizes Morpheus, the morphological analyzer of the Perseus Digital Library."
layout: page
sidebar: false
home: true
---

<main>

<HomeIntro />

<div class="vp-doc home-example">

```python
from libmorpheus import GenerationOptions, Number

# ἔλυσα: its lemma, and its grammar
for a in greek.analyze("e)/lusa"):
    print(a.lemma, a.person, a.grammatical_number, a.tense, a.mood)
# → lu/w first singular aorist indicative

# The dual of λόγος
dual = GenerationOptions(number=Number.DUAL)
for form in greek.generate("lo/gos", dual):
    print(form.surface, *form.grammatical_cases)
# → lo/goin dative genitive
# → lo/goii+n dative genitive
# → lo/gw accusative nominative vocative
```

```js [node]
import { MorpheusNumber } from "@libmorpheus/node";

// ἔλυσα: its lemma, and its grammar
for (const a of await greek.analyze("e)/lusa")) {
  console.log(a.lemma, a.person, a.grammaticalNumber, a.tense, a.mood);
}
// → lu/w first singular aorist indicative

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
// ἔλυσα: its lemma, its augment, its stem, and its ending
for (const a of greek.analyze("e)/lusa")) {
  console.log(a.lemma, a.augment, a.stem, a.ending);
}
// → lu/w e) lu_s a

// The dual of λόγος, whose code is 2
for (const form of greek.generate("lo/gos", { number: 2 })) {
  console.log(form.surface);
}
// → lo/goin
// → lo/goii+n
// → lo/gw
```

```c
/* ἔλυσα: its lemma, its augment, its stem, and its ending */
const char *form = "e)/lusa";
morpheus_result *result = NULL;
morpheus_analysis a;

morpheus_analyze(
  greek, (const uint8_t *)form, strlen(form), 0, &result);

for (size_t i = 0; i < morpheus_result_count(result); i++) {
  if (morpheus_result_get(result, i, &a) == MORPHEUS_OK) {
    printf("%s %s %s %s\n", a.lemma, a.augment, a.stem, a.ending);
  }
}

morpheus_result_free(result);
// → lu/w e) lu_s a
```

The library finds the lemma and the grammar of a Greek or Latin word: ἔλυσα, here in [Beta Code](/guide/greek-text), is the first person singular of the aorist indicative active of λύω. The other way round, it [generates](/guide/generation) the forms of a Greek or Latin lemma. Here, `greek` is a context, already open on its data: [Getting started](/guide/getting-started) gives the whole program.

<div class="ways">

- [Lemmatize a text](/guide/recipes/lemmatize-a-text) The lemmas of every word of a Greek or Latin text.
- [Search a text by lemma](/guide/recipes/search-by-lemma) Find ἤνεγκαν and οἴσει under φέρω.
- [The C library](/c/install-and-link) Link it to a program, or write a binding.
- [WebAssembly](/wasm/module-and-data) For browsers, Deno, Bun, and edge runtimes.

</div>

</div>

</main>
