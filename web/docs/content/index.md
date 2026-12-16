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

```python
for a in greek.analyze("e)/lusa"):  # ἔλυσα
    print(a.lemma, a.person, a.grammatical_number, a.tense, a.mood)
# → lu/w first singular aorist indicative
```

```js [node]
for (const a of await greek.analyze("e)/lusa")) { // ἔλυσα
  console.log(a.lemma, a.person, a.grammaticalNumber, a.tense, a.mood);
}
// → lu/w first singular aorist indicative
```

```js [wasm]
for (const a of greek.analyze("e)/lusa")) { // ἔλυσα
  console.log(a.lemma, a.augment, a.stem, a.ending);
}
// → lu/w e) lu_s a
```

```c
morpheus_analysis a;
morpheus_result *result = NULL;
morpheus_analyze(greek, (const uint8_t *)"e)/lusa", 7, 0, &result);
for (size_t i = 0; i < morpheus_result_count(result); i++)
  if (morpheus_result_get(result, i, &a) == MORPHEUS_OK)
    printf("%s %s %s %s\n", a.lemma, a.augment, a.stem, a.ending);
morpheus_result_free(result);
// → lu/w e) lu_s a
```

ἔλυσα, here in [Beta Code](/guide/greek-text), is a form of λύω: the first person singular of the aorist indicative active. The library finds the lemma and the grammar of a Greek or Latin word, and [generates](/guide/generation) the forms of a Greek lemma. With it, you can [lemmatize a text](/guide/recipes/lemmatize-a-text), or [search it by lemma](/guide/recipes/search-by-lemma).

</div>

</main>
