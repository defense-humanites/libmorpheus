---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Compound verbs"
description: "How Morpheus names a compound verb, listed or not, how to generate its forms, and how to leave out the variants of its preverb, such as apocope."
---

# Compound verbs

The stem library holds simple verbs, with few compounds. Analysis removes the [preverb](/guide/glossary#preverb) from the form, analyzes the rest, then names the compound; generation starts from that name. This page explains the names, and the variants of the preverbs.

## The name of a compound

A list of the stem library gives the lemma of about 19,000 compounds: ἀπέδωκε is under `a)podi/dwmi`. When the list has no entry for a preverb and a verb, analysis joins the two with a hyphen: ἀμφέλυσε is under `a)mfi/-lu/w`.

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

```c
const char *compounds[] = {"a)pe/dwke", "a)mfe/luse"};
for (int f = 0; f < 2; f++) {
  morpheus_result *result = NULL;
  morpheus_analysis a;
  if (morpheus_analyze(greek, (const uint8_t *)compounds[f],
                       strlen(compounds[f]), 0, &result)
        == MORPHEUS_OK &&
      morpheus_result_get(result, 0, &a) == MORPHEUS_OK)
    printf("%s %s\n", compounds[f], a.lemma);
  morpheus_result_free(result);
}
// → a)pe/dwke a)podi/dwmi
// → a)mfe/luse a)mfi/-lu/w
```

A hyphen often marks a compound that does not exist in Greek: the engine took the beginning of a word for a preverb. Prefer the other analyses of the form, when there are any: [Lemmatize a text](/guide/recipes/lemmatize-a-text#several-lemmas-for-a-word) shows how.

## Generate a compound

Give the lemma as analysis writes it, hyphen included. A name that analysis never gives has no forms: `a)po/-di/dwmi` returns nothing, since the list has that compound under `a)podi/dwmi`.

```python
for lemma in "a)podi/dwmi", "a)mfi/-lu/w", "a)po/-di/dwmi":
    print(lemma, len(greek.generate(lemma)))
# → a)podi/dwmi 3597
# → a)mfi/-lu/w 2515
# → a)po/-di/dwmi 0
```

```js
for (const lemma of ["a)podi/dwmi", "a)mfi/-lu/w", "a)po/-di/dwmi"]) {
  console.log(lemma, (await greek.generate(lemma)).length);
}
// → a)podi/dwmi 3597
// → a)mfi/-lu/w 2515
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
// → a)podi/dwmi 3597
// → a)mfi/-lu/w 2515
// → a)po/-di/dwmi 0
```

## Variants of the preverb

A compound of one preverb also comes with the variants that analysis accepts, each with its flags:

| Variant | Example | Flag |
| --- | --- | --- |
| Apocope | κάββαλε, from καταβάλλω | `apocope` |
| ἀμφ- for ἀμφι-, before a vowel | ἀμφέβαλε, from ἀμφιβάλλω | `elided-preverb` |
| ἐς for εἰς | ἐσβάλλω | `short-eis` |
| ξυν- for συν- | ξυνέβαλον | `sigma-to-ci` |
| ἐνι- for ἐν-, ποτι- and προτι- for προσ-, πεδα- for μετα- | ποτιβάλλω | `en-to-eni`, `pros-to-poti`, `pros-to-proti`, `meta-to-peda` |
| παραι-, ὑπαι-, ὑπειρ- | παραιβαίνω | `para-to-parai`, `upo-to-upai`, `uper-to-upeir` |
| The augment before the preverb | ἠνείχετο, from ἀνέχω | `preverb-augment` |
| The preverb without aspiration, in Ionic | ἀπίκετο, from ἀφικνέομαι | `unaspirated-preverb` |
| προὔ- for προε-, in Attic | προὔβαλλον | none |

:n[exclude_preverb_variants / excludePreverbVariants / MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS] leaves them all out. For ἀμφί, it then leaves ἀμφιέβαλε alone, and not ἀμφέβαλε, the usual form:

```python
from libmorpheus import GenerationOptions

plain = GenerationOptions(exclude_preverb_variants=True)
print(len(greek.generate("kataba/llw")))
print(len(greek.generate("kataba/llw", plain)))
# → 6673
# → 3494
```

```js
const plain = { excludePreverbVariants: true };
console.log((await greek.generate("kataba/llw")).length);
console.log((await greek.generate("kataba/llw", plain)).length);
// → 6673
// → 3494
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
// → 6673
// → 3494
```

In a compound of several preverbs, ἐς, ξυν-, ποτι-, and the like may stand on any preverb (ξυνεπέθετο), and the variants that depend on the sounds that follow are those of the last one. The nouns and adjectives of σύν have their forms in ξυ- too (ξύμμαχος), flagged `sigma-to-ci`.

The [exhaustive option](/guide/generation#all-that-analysis-recognizes) adds the variants that analysis finds whatever the verb: ἀπ- cut before any consonant (ἀπδίδωμι), the preverb kept whole (συνβάλλω, flagged `raw-preverb`), and a consonant doubled after it (συμββάλλω, `doubled-consonant`). Homer has some of these forms, as ἐπιήνδανε; most are in no text.

Before a vowel, a compound of ἀμφί has both spellings: ἀμφεκάλυψε, which Homer has, flagged `elided-preverb`, and ἀμφιεκάλυψε, which analysis also accepts. Three variants that analysis reads are not generated: the dissimilated ἀμπ-, as in ἀμπέχω; the elided ἀντ-, περ-, and προτ- where the engine would keep the vowel, as before an ο; and the elided ἀμφ- with an augment before it, as in ἠμφεγνόει. [The contract of generation](https://github.com/defense-humanites/libmorpheus/blob/main/docs/public-api.md#compound-verbs) gives the limits in full.
