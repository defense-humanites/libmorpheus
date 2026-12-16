---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Compound verbs"
description: "How Morpheus names a compound verb, listed or not, how to generate its forms, and how to leave out the variants of its preverb, such as apocope."
---

# Compound verbs

The stem library holds simple verbs, with few compounds. Analysis takes the preverb off the form, analyzes the rest, then names the compound; generation goes the same way. This page explains the names, and the variants of the preverbs.

## The name of a compound

A list of the stem library gives the lemma of some 19,000 compounds: ἀπέδωκε is under `a)podi/dwmi`. When it does not join a preverb and a verb, analysis names the compound with a hyphen, as it found it: ἀμφέλυσε is under `a)mfi/-lu/w`.

```python
for form in "a)pe/dwke", "a)mfe/luse":
    print(form, {a.lemma for a in greek.analyze(form)})
# → a)pe/dwke {'a)podi/dwmi'}
# → a)mfe/luse {'a)mfi/-lu/w'}
```

```js
for (const form of ["a)pe/dwke", "a)mfe/luse"]) {
  console.log(form, (await greek.analyze(form)).map((a) => a.lemma));
}
// → a)pe/dwke [ 'a)podi/dwmi' ]
// → a)mfe/luse [ 'a)mfi/-lu/w' ]
```

A hyphen often marks a compound that Greek does not have, which the engine made up from a word that begins like a preverb. Prefer the other analyses of the form, when there are any.

## Generate a compound

Give the lemma as analysis writes it, hyphen included. A name that analysis never gives has no form: `a)po/-di/dwmi` returns nothing, since the list joins that compound.

```python
for lemma in "a)podi/dwmi", "a)mfi/-lu/w", "a)po/-di/dwmi":
    print(lemma, len(greek.generate(lemma)))
# → a)podi/dwmi 3592
# → a)mfi/-lu/w 2374
# → a)po/-di/dwmi 0
```

```js
for (const lemma of ["a)podi/dwmi", "a)mfi/-lu/w", "a)po/-di/dwmi"]) {
  console.log(lemma, (await greek.generate(lemma)).length);
}
// → a)podi/dwmi 3592
// → a)mfi/-lu/w 2374
// → a)po/-di/dwmi 0
```

```c
const char *lemmas[] = {"a)podi/dwmi", "a)mfi/-lu/w", "a)po/-di/dwmi"};
for (int i = 0; i < 3; i++) {
  morpheus_generation_result *forms = NULL;
  if (morpheus_generate(greek, (const uint8_t *)lemmas[i],
                        strlen(lemmas[i]), NULL, &forms) == MORPHEUS_OK)
    printf("%s %zu\n", lemmas[i],
           morpheus_generation_result_count(forms));
  morpheus_generation_result_free(forms);
}
// → a)podi/dwmi 3592
// → a)mfi/-lu/w 2374
// → a)po/-di/dwmi 0
```

## Variants of the preverb

A compound of one preverb also comes with the variants that analysis accepts, each with its flags:

| Variant | Example | Flag |
| --- | --- | --- |
| Apocope | κάββαλε, from καταβάλλω | `apocope` |
| ἐς for εἰς | ἐσβάλλω | `short-eis` |
| ξυν- for συν- | ξυνέβαλον | `sigma-to-ci` |
| ἐνι- for ἐν-, ποτι- and προτι- for προσ-, πεδα- for μετα- | ποτιβάλλω | `en-to-eni`, `pros-to-poti`, `pros-to-proti`, `meta-to-peda` |
| παραι-, ὑπαι-, ὑπειρ- | παραιβαίνω | `para-to-parai`, `upo-to-upai`, `uper-to-upeir` |
| The augment before the preverb | ἠνείχετο, from ἀνέχω | `preverb-augment` |
| The preverb without aspiration, in Ionic | ἀπίκετο, from ἀφικνέομαι | `unaspirated-preverb` |

:n[exclude_preverb_variants / excludePreverbVariants / MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS] leaves them all out:

```python
from libmorpheus import GenerationOptions

plain = GenerationOptions(exclude_preverb_variants=True)
print(len(greek.generate("kataba/llw")))
print(len(greek.generate("kataba/llw", plain)))
# → 5825
# → 3040
```

```js
const plain = { excludePreverbVariants: true };
console.log((await greek.generate("kataba/llw")).length);
console.log((await greek.generate("kataba/llw", plain)).length);
// → 5825
// → 3040
```

```c
morpheus_generation_options plain = {
  .version = MORPHEUS_GENERATION_OPTIONS_VERSION,
  .struct_size = sizeof plain,
  .flags = MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS,
};
const morpheus_generation_options *options[] = {NULL, &plain};
for (int i = 0; i < 2; i++) {
  morpheus_generation_result *forms = NULL;
  if (morpheus_generate(greek, (const uint8_t *)"kataba/llw", 10,
                        options[i], &forms) == MORPHEUS_OK)
    printf("%zu\n", morpheus_generation_result_count(forms));
  morpheus_generation_result_free(forms);
}
// → 5825
// → 3040
```

Compounds of several preverbs, and hyphenated ones, come without variants. The elided and the dissimilated preverbs (ἀμπέχω) are not generated. [The contract of generation](https://github.com/defense-humanites/libmorpheus/blob/main/docs/public-api.md#compound-verbs) gives the limits in full.
