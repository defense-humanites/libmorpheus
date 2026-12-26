---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Reading an analysis"
description: "The fields of an analysis: the lemma, the parts of the form, its morphology, its dialects, and its flags, and what a value that is absent means."
---

# Reading an analysis

An analysis has the lemma of the form, the parts into which it was cut, its morphology, the dialects to which it belongs, and flags. This page goes through them; [Fields](/reference/fields) lists them all.

## A whole analysis

Here is all that the analysis of ἀπέδωκε, “he gave back”, says.:in[python node]{ The other fields are empty:}:in[wasm c]{ The other fields are empty, or 0, but for [the flags](#flags), and the numbers are codes:}

```python
from dataclasses import asdict

for name, value in asdict(greek.analyze("a)pe/dwke")[0]).items():
    if value:
        print(name, value)
# → part_of_speech verb
# → person third
# → grammatical_number singular
# → tense aorist
# → mood indicative
# → voices ('active',)
# → raw a)pe/dwke
# → workword a)pe/dwke
# → lemma a)podi/dwmi
# → preverb a)po/
# → augment e)
# → stem dwk
# → ending e
# → morph_flags ('has-augment', 'has-preverb')
```

```js [node]
const [whole] = await greek.analyze("a)pe/dwke");
for (const [name, value] of Object.entries(whole)) {
  if (value?.length > 0) console.log(name, value);
}
// → partOfSpeech verb
// → person third
// → grammaticalNumber singular
// → tense aorist
// → mood indicative
// → voices [ 'active' ]
// → raw a)pe/dwke
// → workword a)pe/dwke
// → lemma a)podi/dwmi
// → preverb a)po/
// → augment e)
// → stem dwk
// → ending e
// → morphFlags [ 'has-preverb', 'has-augment' ]
```

```js [wasm]
const [whole] = greek.analyze("a)pe/dwke");
for (const [name, value] of Object.entries(whole)) {
  if (value && name !== "structSize" && name !== "morphFlags") {
    console.log(name, value);
  }
}
// → partOfSpeech 2
// → person 3
// → number 1
// → tense 4
// → mood 4
// → voice 1
// → raw a)pe/dwke
// → workword a)pe/dwke
// → lemma a)podi/dwmi
// → preverb a)po/
// → augment e)
// → stem dwk
// → ending e
```

## The parts of the form

ἀπέδωκε comes from ἀποδίδωμι: the preverb, the augment, the stem, and the ending have a field each. The augment is `e)`, or, when it lengthens the first vowel, that vowel before and after: `a)>h)` in ἤκουσα.

```python
a = greek.analyze("a)pe/dwke")[0]
print(a.lemma)
print(a.preverb, a.augment, a.stem, a.ending)
# → a)podi/dwmi
# → a)po/ e) dwk e
```

```js [node]
const [a] = await greek.analyze("a)pe/dwke");
console.log(a.lemma);
console.log(a.preverb, a.augment, a.stem, a.ending);
// → a)podi/dwmi
// → a)po/ e) dwk e
```

```js [wasm]
const [a] = greek.analyze("a)pe/dwke");
console.log(a.lemma);
console.log(a.preverb, a.augment, a.stem, a.ending);
// → a)podi/dwmi
// → a)po/ e) dwk e
```

```c
morpheus_result *result = NULL;
morpheus_analysis a;
if (morpheus_analyze(greek, (const uint8_t *)"a)pe/dwke", 9, 0, &result)
      == MORPHEUS_OK &&
    morpheus_result_get(result, 0, &a) == MORPHEUS_OK) {
  puts(a.lemma);
  printf("%s %s %s %s\n", a.preverb, a.augment, a.stem, a.ending);
}
morpheus_result_free(result);
// → a)podi/dwmi
// → a)po/ e) dwk e
```

An irregular form that the stem library lists whole, such as ἐστί, has it all in its stem, and no ending. A part that the form does not have is an empty string.

The **workword** is the form that the engine analyzed, with its quantities. It differs from the form given when an elision, a crasis, or an enclitic was undone: ἀπ’ has the workword `a)po/`, κἀγώ has `e)gw/`, with the crasis `kai/`, and the Latin *virumque* has `virum`. A capital or a grave accent that the analyzer changed is changed there too.

## Morphology

::: for python
Each trait has a field, which holds names: part of speech, person, number, gender, case, tense, mood, voice, and degree. A trait with one value is a string, or `None` where it does not apply, such as the tense of a noun. A trait that can have several is a tuple, empty where it does not apply: `genders`, `grammatical_cases`, `voices`, `dialects`.
:::

::: for node
Each trait has a field, which holds names: part of speech, person, number, gender, case, tense, mood, voice, and degree. A trait with one value is a string, or `null` where it does not apply, such as the tense of a noun. A trait that can have several is an array, empty where it does not apply: `genders`, `grammaticalCases`, `voices`, `dialects`. The arrays are frozen, and shared between the records that have the same values: copy one before you change it.
:::

::: for wasm c
Each trait has a field: part of speech, person, number, gender, case, tense, mood, voice, and degree. It holds a code, which [Values and codes](/reference/values) explains, or 0 where the trait does not apply.:in[wasm]{ [`@libmorpheus/wasm/names`](/wasm/module-and-data#names-for-the-codes) turns the codes into names, and tests the flags by name.} The gender, the case, the voice, and the dialect are masks: test each value with `&`.

The voice needs one more precaution. The medio-passive, 6, has the bits of the middle, 4, and of the passive, 2; the deponent, 5, those of the middle and of the active. Compare the voice with 6 and 5 before you test its bits.
:::

τῶν serves for the three genders. Its masculine and its neuter come in one analysis, and its feminine in another:

```python
for a in greek.analyze("tw=n"):
    print(a.part_of_speech, a.grammatical_number, a.genders,
          a.grammatical_cases, a.tense)
# → article plural ('feminine',) ('genitive',) None
# → article plural ('masculine', 'neuter') ('genitive',) None
```

```js [node]
for (const a of await greek.analyze("tw=n")) {
  console.log(a.partOfSpeech, a.grammaticalNumber, a.genders, a.tense);
}
// → article plural [ 'feminine' ] null
// → article plural [ 'masculine', 'neuter' ] null
```

```js [wasm]
const NEUTER = 8;
for (const a of greek.analyze("tw=n")) {
  console.log(a.partOfSpeech, a.number, a.gender, a.tense);
  console.log((a.gender & NEUTER) !== 0);
}
// → 5 3 2 0
// → false
// → 5 3 12 0
// → true
```

```c
morpheus_result *result = NULL;
morpheus_analysis a;
if (morpheus_analyze(greek, (const uint8_t *)"tw=n", 4, 0, &result)
    == MORPHEUS_OK) {
  for (size_t i = 0; i < morpheus_result_count(result); i++) {
    if (morpheus_result_get(result, i, &a) != MORPHEUS_OK) continue;
    printf("%u %u %s\n", a.part_of_speech, a.gender,
           a.gender & MORPHEUS_GENDER_NEUTER ? "neuter" : "-");
  }
}
morpheus_result_free(result);
// → 5 2 -
// → 5 12 neuter
```

:in[python node]{The medio-passive is one voice, and not two: :n[('medio-passive',) / ['medio-passive'] / 6 / MORPHEUS_VOICE_MEDIO_PASSIVE]. }The **deponent** voice is not the mark of a deponent verb: *loquitur* is passive, and γίγνομαι medio-passive. Only a few Latin forms have it, such as the perfect participle *hortatus*. An **adverb** made from an adjective, as καλῶς, is an adjective, whose gender is `adverbial`: do not look for it among the adverbs.

## Dialects

The dialects are those to which the stem library restricts the form. **No dialect means no restriction**: λόγου is found in every dialect, and λόγοιο is `epic`. They do not say where a form is attested. A reading without a dialect may still be restricted by its flags, to late or poetic Greek: γινώσκει is read both as `ionic` and as `late`.

Read them with two reservations. They come from the marks that the stem library puts on its stems and its endings, and **a mark may be missing**: ἀβᾷ, for ἡβᾷ, has no dialect, though its ᾱ is not Attic. An empty field says that the data restrict nothing, not that the form is ordinary Attic. And a form that is **late or poetic** has a flag for it, `late` or `poetic`, and often no dialect. Of all the fields, the dialects are those that a correction of the data or of the engine changes most: see [Upgrading](/guide/upgrading#compare-your-results).

## Flags

The flags tell the rest: that the form has its augment or lacks it, that its preverb is elided, that it ends in a [movable ν](/guide/glossary#movable-nu). They matter most when you filter analyses: in Attic prose, an analysis that is `unaugmented` is seldom the right one. But a flag that is absent denies nothing: ᾔει has neither `has-augment` nor `unaugmented`. [What the flags do not say](/reference/morphology-flags#limits) lists such cases.

```python
from libmorpheus import has_morph_flag

for a in greek.analyze("lu/omen"):
    print(a.tense, has_morph_flag(a, "unaugmented"))
# → present False
# → present False
# → imperfect True
# → imperfect True
```

```js [node]
import { hasMorpheusMorphFlag } from "@libmorpheus/node";

for (const a of await greek.analyze("lu/omen")) {
  console.log(a.tense, hasMorpheusMorphFlag(a, "unaugmented"));
}
// → present false
// → present false
// → imperfect true
// → imperfect true
```

```js [wasm]
const UNAUGMENTED = 79;
const hasFlag = ({ morphFlags }, flag) =>
  (morphFlags[flag >> 3] & (1 << (flag & 7))) !== 0;

for (const a of greek.analyze("lu/omen")) {
  console.log(a.tense, hasFlag(a, UNAUGMENTED));
}
// → 1 false
// → 1 false
// → 2 true
// → 2 true
```

```c
const unsigned flag = MORPHEUS_MORPH_FLAG_UNAUGMENTED;
morpheus_result *result = NULL;
morpheus_analysis a;
if (morpheus_analyze(greek, (const uint8_t *)"lu/omen", 7, 0, &result)
    == MORPHEUS_OK) {
  for (size_t i = 0; i < morpheus_result_count(result); i++) {
    if (morpheus_result_get(result, i, &a) != MORPHEUS_OK) continue;
    int unaugmented = a.morph_flags[flag / 8] >> (flag % 8) & 1;
    printf("%u %d\n", a.tense, unaugmented);
  }
}
morpheus_result_free(result);
// → 1 0
// → 1 0
// → 2 1
// → 2 1
```

[Morphology flags](/reference/morphology-flags) lists them, with their meanings and examples.

## Several analyses, or none

The analyses are sorted by lemma, not by likelihood, and two may differ only by a quantity, a dialect, or a flag. To keep the lemmas of a form, remove the duplicates, as [Lemmatize a text](/guide/recipes/lemmatize-a-text) does.

A form without analysis may be a word that the stem library lacks, a misspelling, a form in Greek script rather than in Beta Code, or a form whose accent or capital the analyzer does not accept, which [the options](/guide/analysis-options) can relax.
