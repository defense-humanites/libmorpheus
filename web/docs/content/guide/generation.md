---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Generation"
description: "From a lemma to its forms, in Ancient Greek and Latin: the index it needs, its filters, its limit, all that analysis recognizes, and what its forms are and are not. Experimental."
keywords: "inflection, inflect, declension, decline, conjugation, conjugate, paradigm, inflected forms, exhaustive, mixed dialects"
---

# Generation

Generation returns the forms that analysis would attribute to a lemma. Use it to find a word in texts under all its forms, to make a table from form to lemma, or to check the stem library. It is for Ancient Greek and, since libmorpheus 0.9.0, for Latin.

::: warning Experimental
Its interface is tested, but the forms it returns for a lemma may still change from one version to the next. Its [known limits](#known-limits) are below.
:::

## The index

Generation reads `gener.index`, at the root of the Alpheios stem library. No one publishes this file: a tool prepares it from the sources of the stem library, and checks that it obtains the expected one.:in[python]{ Preparing it takes Node.js, Bun, or Deno, once. This command writes a complete dataset, index included, to a new directory:}

::: for node wasm c
If you followed [Getting started](/guide/getting-started#acquire-the-data), `morpheus-data` already has the index, which `--with-gener` prepared. Otherwise, remove or rename that directory, which the command would not overwrite, and run:
:::

```sh [python]
npx @libmorpheus/data --dataset alpheios --with-gener \
  --output ./greek-data
```

```sh [node]
npx libmorpheus-setup --dataset alpheios --with-gener
```

```sh [wasm c]
npx @libmorpheus/data --dataset alpheios --with-gener \
  --output ./morpheus-data
```

:in[python]{Open it in place of `morpheus-data`: `greek = library.context("greek-data", Language.GREEK)`. On a computer without Node.js, the Python command can install an index prepared elsewhere, with `--gener-index`. For the Python package 0.10.0, prepare it with `npx @libmorpheus/data@0.7.0`: it refuses an index that it does not know. }A context reads the index at its first generation, then keeps it. Without it, generation fails, and analysis works.

**Latin** has an index of its own, `Latin/gener.index`, which the same option prepares from the data of Perseids.:in[node wasm c]{ If you acquired them as [Latin](/guide/latin#acquire-the-latin-data) does, `latin-data` already has it.}

::: for python
The Python command does not prepare it. Remove or rename `latin-data`, and acquire the data again with this command, which writes the index with them:

```sh
npx @libmorpheus/data --dataset perseids --subset runtime \
  --languages lat --with-gener --output ./latin-data
```
:::

## Generate, with filters

A request takes a lemma, and filters, which a form must all match: part of speech, person, number, gender, case, tense, mood, voice, degree, dialect, region.

**A name without a number stands for its homographs.** The stem library numbers them: λέγω is `le/gw2`, and ξένος `ce/nos1` or `ce/nos2`. `le/gw` gives the forms of `le/gw2`, and `ce/nos` those of both, each under its own lemma; `ce/nos2` gives its own alone. Latin writes the number after `#`: `dico` gives the forms of *dicare*, `dico#1`, and of *dicere*, `dico#2`. [Search a text by lemma](/guide/recipes/search-by-lemma#a-name-and-its-homographs) shows how to keep those of one word.

Here is the present indicative active of λύω in Attic, without its duals:

```python
from libmorpheus import (
    Dialect, GenerationOptions, Mood, Tense, Voice,
)

present = greek.generate("lu/w", GenerationOptions(
    tense=Tense.PRESENT,
    mood=Mood.INDICATIVE,
    voice=Voice.ACTIVE,
    dialect=Dialect.ATTIC,
    exclude_duals=True,
))
for form in present:
    print(form.surface, form.person, form.grammatical_number)
# → lu_/w first singular
# → lu_/eis second singular
# → lu_/ei third singular
# → lu_/omen first plural
# → lu_/ete second plural
# → lu_/ousi third plural
# → lu_/ousin third plural
```

```js [node]
import {
  MorpheusDialect,
  MorpheusMood,
  MorpheusTense,
  MorpheusVoice,
} from "@libmorpheus/node";

const present = await greek.generate("lu/w", {
  tense: MorpheusTense.Present,
  mood: MorpheusMood.Indicative,
  voice: MorpheusVoice.Active,
  dialect: MorpheusDialect.Attic,
  excludeDuals: true,
});
for (const form of present) {
  console.log(form.surface, form.person, form.grammaticalNumber);
}
// → lu_/w first singular
// → lu_/eis second singular
// → lu_/ei third singular
// → lu_/omen first plural
// → lu_/ete second plural
// → lu_/ousi third plural
// → lu_/ousin third plural
```

```js [wasm]
const present = greek.generate("lu/w", {
  tense: 1, // present
  mood: 4, // indicative
  voice: 1, // active
  dialect: 2, // Attic
  excludeDuals: true,
});
for (const form of present) {
  console.log(form.surface, form.person, form.number);
}
// → lu_/w 1 1
// → lu_/eis 2 1
// → lu_/ei 3 1
// → lu_/omen 1 3
// → lu_/ete 2 3
// → lu_/ousi 3 3
// → lu_/ousin 3 3
```

```c
morpheus_generation_options options = {
  .version = MORPHEUS_GENERATION_OPTIONS_VERSION,
  .struct_size = sizeof options,
  .flags = MORPHEUS_GENERATION_EXCLUDE_DUALS,
  .tense = MORPHEUS_TENSE_PRESENT,
  .mood = MORPHEUS_MOOD_INDICATIVE,
  .voice = MORPHEUS_VOICE_ACTIVE,
  .dialect = MORPHEUS_DIALECT_ATTIC,
};
morpheus_generation_result *forms = NULL;
morpheus_generation form;
if (morpheus_generate(greek, (const uint8_t *)"lu/w", 4, &options, &forms)
    == MORPHEUS_OK) {
  for (size_t i = 0; i < morpheus_generation_result_count(forms); i++)
    if (morpheus_generation_result_get(forms, i, &form) == MORPHEUS_OK)
      printf("%s %u %u\n", form.surface, form.person, form.number);
}
morpheus_generation_result_free(forms);
// → lu_/w 1 1
// → lu_/eis 2 1
// → lu_/ei 3 1
// → lu_/omen 1 3
// → lu_/ete 2 3
// → lu_/ousi 3 3
// → lu_/ousin 3 3
```

- A **dialect filter** keeps the forms of the dialect, and those that belong to none in particular, which are most of them. Latin forms belong to none, and a dialect filter keeps them all.
- A **gender, case, voice, dialect, or region** is a mask, and a form matches when it shares one of its values: the middle also returns the medio-passive forms, and the medio-passive returns the middle and the passive ones too.
- A form that several readings share comes once for each. The same reading may also come several times, in other dialects or in the same ones: γράψα, without augment, is epic by one rule, and Homeric and Ionic by another. To list a paradigm, unite them.
- The duals come with the rest, unless you leave them out or filter by number. Asking for the dual while leaving the duals out is an invalid argument.
- An unknown lemma gives an empty result, as does a request whose filters match no form.

The surfaces carry [quantities](/guide/greek-text#quantities), to remove before you compare them with a text.

## Latin

`latin`, the context that [Latin](/guide/latin#acquire-the-latin-data) opens, generates, once its data have their index, with the same calls and the same filters, from the lemma as these data spell it, with *v* and *j*. Here is the third person singular of the present indicative active of two verbs:

```python
from libmorpheus import (
    GenerationOptions, Mood, Number, Person, Tense, Voice,
)

third = GenerationOptions(
    person=Person.THIRD,
    number=Number.SINGULAR,
    tense=Tense.PRESENT,
    mood=Mood.INDICATIVE,
    voice=Voice.ACTIVE,
)
for lemma in "dico", "affero":
    for form in latin.generate(lemma, third):
        print(form.surface, form.lemma, "raw-preverb" in form.morph_flags)
# → di^cat dico#1 False
# → di_cit dico#2 False
# → adfe^rt affero True
# → affe^rt affero False
```

```js [node] goes-on
import { MorpheusNumber, MorpheusPerson } from "@libmorpheus/node";

const third = {
  person: MorpheusPerson.Third,
  number: MorpheusNumber.Singular,
  tense: MorpheusTense.Present,
  mood: MorpheusMood.Indicative,
  voice: MorpheusVoice.Active,
};
for (const lemma of ["dico", "affero"]) {
  for (const form of await latin.generate(lemma, third)) {
    const variant = form.morphFlags.includes("raw-preverb");
    console.log(form.surface, form.lemma, variant);
  }
}
// → di^cat dico#1 false
// → di_cit dico#2 false
// → adfe^rt affero true
// → affe^rt affero false
```

```js [wasm]
const RAW_PREVERB = 62;
const hasFlag = ({ morphFlags }, flag) =>
  (morphFlags[flag >> 3] & (1 << (flag & 7))) !== 0;

// Third person, singular, present, indicative, active
const third = { person: 3, number: 1, tense: 1, mood: 4, voice: 1 };
for (const lemma of ["dico", "affero"]) {
  for (const form of latin.generate(lemma, third)) {
    console.log(form.surface, form.lemma, hasFlag(form, RAW_PREVERB));
  }
}
// → di^cat dico#1 false
// → di_cit dico#2 false
// → adfe^rt affero true
// → affe^rt affero false
```

```c
const char *path = "latin-data";
morpheus_context *latin = NULL;
if (morpheus_open_path(MORPHEUS_ABI_VERSION, (const uint8_t *)path,
                       strlen(path), MORPHEUS_LANGUAGE_LATIN, &latin)
    != MORPHEUS_OK)
  return 1;
const unsigned flag = MORPHEUS_MORPH_FLAG_RAW_PREVERB;
morpheus_generation_options third = {
  .version = MORPHEUS_GENERATION_OPTIONS_VERSION,
  .struct_size = sizeof third,
  .person = MORPHEUS_PERSON_THIRD,
  .number = MORPHEUS_NUMBER_SINGULAR,
  .tense = MORPHEUS_TENSE_PRESENT,
  .mood = MORPHEUS_MOOD_INDICATIVE,
  .voice = MORPHEUS_VOICE_ACTIVE,
};
const char *lemmas[] = {"dico", "affero"};
for (int l = 0; l < 2; l++) {
  morpheus_generation_result *forms = NULL;
  morpheus_generation form;
  if (morpheus_generate(latin, (const uint8_t *)lemmas[l],
                        strlen(lemmas[l]), &third, &forms) == MORPHEUS_OK)
    for (size_t i = 0; i < morpheus_generation_result_count(forms); i++)
      if (morpheus_generation_result_get(forms, i, &form) == MORPHEUS_OK)
        printf("%s %s %d\n", form.surface, form.lemma,
               form.morph_flags[flag / 8] >> (flag % 8) & 1);
  morpheus_generation_result_free(forms);
}
// → di^cat dico#1 0
// → di_cit dico#2 0
// → adfe^rt affero 1
// → affe^rt affero 0
```

- **Homographs**: `dico` gave both verbs, each under its own lemma.
- **Compounds** have the forms that their name spells, *affert*, and the other spellings that analysis reads, *adfert*, as variants of the preverb: :n[exclude_preverb_variants / excludePreverbVariants / MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS] leaves them out, as in [Greek](/guide/compound-verbs#variants-of-the-preverb). Among them are some spellings of late texts, as *abdedit* for *abdidit*.
- **Deponents** also have an active perfect, which analysis reads in late texts: *causavi*, from *causor*.
- Latin has no augment, no accent, no dual, and no dialect, and generation does not add the enclitics: *virumque* is not among the forms of *vir*.

## The limit

Without filters, a verb has thousands of readings: λύω has 2,233, for about 1,360 distinct spellings, and some compounds have more than 50,000. The request takes a limit, :n[result_limit / resultLimit / resultLimit / result_limit], of 65,536 at most, which is also the default. It is a guard, not a page size: beyond it, the request fails, and returns no partial result.

```python
from libmorpheus import GenerationOptions, MorpheusError, Status

print(len(greek.generate("lu/w")))
try:
    greek.generate("lu/w", GenerationOptions(result_limit=100))
except MorpheusError as error:
    print(error.status == Status.RESULT_LIMIT_EXCEEDED)
# → 2233
# → True
```

```js [node]
import { MorpheusStatus } from "@libmorpheus/node";

console.log((await greek.generate("lu/w")).length);
try {
  await greek.generate("lu/w", { resultLimit: 100 });
} catch (error) {
  console.log(error.status === MorpheusStatus.ResultLimitExceeded);
}
// → 2233
// → true
```

```js [wasm]
import { MorpheusStatus } from "@libmorpheus/wasm";

console.log(greek.generate("lu/w").length);
try {
  greek.generate("lu/w", { resultLimit: 100 });
} catch (error) {
  console.log(error.status === MorpheusStatus.ResultLimitExceeded);
}
// → 2233
// → true
```

```c
morpheus_generation_result *forms = NULL;
if (morpheus_generate(greek, (const uint8_t *)"lu/w", 4, NULL, &forms)
    == MORPHEUS_OK)
  printf("%zu\n", morpheus_generation_result_count(forms));
morpheus_generation_result_free(forms);

morpheus_generation_options options = {
  .version = MORPHEUS_GENERATION_OPTIONS_VERSION,
  .struct_size = sizeof options,
  .result_limit = 100,
};
forms = NULL;
morpheus_status status =
  morpheus_generate(greek, (const uint8_t *)"lu/w", 4, &options, &forms);
printf("%d\n", status == MORPHEUS_RESULT_LIMIT_EXCEEDED);
// → 2233
// → 1
```

## Skipped records

A lemma has one or more entries in the index, called records, each with a stem. The engine may be unable to use one, for instance when its class has no table of endings: it skips it, and generates the others. :n[skipped_records / skippedRecords / morpheus_generation_result_skipped_records()] gives the number of those it skipped. An empty result that skipped some is thus not that of an unknown lemma.

## What the forms are

Generation returns what analysis accepts, not what texts attest. By default, it returns the forms that the tables give the lemma: those whose parts agree in dialect, with the variants of the preverb that the tables name. Beside the usual forms come:

- those of every dialect, with the late and the poetic ones, each with its dialects and its flags;
- every rule that the tables give a principal part: πράττω beside πράσσω, τιμάσω beside τιμήσω;
- the indicatives without augment, as Homer has them, flagged `unaugmented`;
- the irregular forms with a movable ν, and the clitics with their own accent and with the one that a following enclitic gives them;
- regular forms that no text may contain.

No request returns what analysis only tolerates in a text: a crasis, an iota adscript, or the accent of another word, as τίνα under τις.

**It is not a paradigm to learn from.** To show one, choose among the forms with a dialect filter and the flags, and check them in a grammar. The same form may also belong to another lemma: to search a text, confirm each match by an analysis, as [Search a text by lemma](/guide/recipes/search-by-lemma) does.

## All that analysis recognizes

Analysis reads more than generation gives by default, since a text has chosen the form for it. :n[exhaustive / exhaustive / exhaustive / MORPHEUS_GENERATION_EXHAUSTIVE] asks for all that analysis recognizes of a Greek lemma by a preverb, a stem, and an ending, but for [a few compound forms](#known-limits). It adds:

- the forms of **mixed dialects**, whose parts name dialects with nothing in common;
- those of a rule that may be another verb's: νομίξω beside νομίσω, after στηρίξω;
- the variants of a preverb that the sounds which meet make, and that the tables do not name: ἀπδίδωμι, συμββάλλω, but also ἐπιήνδανε, which Homer has.

Here is the first person plural of the present indicative active of λύω, with all its forms:

```python
from libmorpheus import (
    GenerationOptions, Mood, Number, Person, Tense, Voice,
)

everything = GenerationOptions(
    person=Person.FIRST,
    number=Number.PLURAL,
    tense=Tense.PRESENT,
    mood=Mood.INDICATIVE,
    voice=Voice.ACTIVE,
    exhaustive=True,
)
for form in greek.generate("lu/w", everything):
    mixed = "mixed-dialects" in form.morph_flags
    print(form.surface, *form.dialects, mixed)
# → lu_/omen False
# → lu_/omes doric False
# → lu^/omen epic False
# → lu^/omes doric epic True
```

```js [node] goes-on
const everything = {
  person: MorpheusPerson.First,
  number: MorpheusNumber.Plural,
  tense: MorpheusTense.Present,
  mood: MorpheusMood.Indicative,
  voice: MorpheusVoice.Active,
  exhaustive: true,
};
for (const form of await greek.generate("lu/w", everything)) {
  const mixed = form.morphFlags.includes("mixed-dialects");
  console.log(form.surface, ...form.dialects, mixed);
}
// → lu_/omen false
// → lu_/omes doric false
// → lu^/omen epic false
// → lu^/omes doric epic true
```

```js [wasm] goes-on
const MIXED_DIALECTS = 84;

// First person, plural, present, indicative, active
const everything = {
  person: 1,
  number: 3,
  tense: 1,
  mood: 4,
  voice: 1,
  exhaustive: true,
};
for (const form of greek.generate("lu/w", everything)) {
  console.log(form.surface, form.dialect, hasFlag(form, MIXED_DIALECTS));
}
// → lu_/omen 0 false
// → lu_/omes 4 false
// → lu^/omen 72 false
// → lu^/omes 76 true
```

```c
const unsigned flag = MORPHEUS_MORPH_FLAG_MIXED_DIALECTS;
morpheus_generation_options everything = {
  .version = MORPHEUS_GENERATION_OPTIONS_VERSION,
  .struct_size = sizeof everything,
  .flags = MORPHEUS_GENERATION_EXHAUSTIVE,
  .person = MORPHEUS_PERSON_FIRST,
  .number = MORPHEUS_NUMBER_PLURAL,
  .tense = MORPHEUS_TENSE_PRESENT,
  .mood = MORPHEUS_MOOD_INDICATIVE,
  .voice = MORPHEUS_VOICE_ACTIVE,
};
morpheus_generation_result *forms = NULL;
morpheus_generation form;
if (morpheus_generate(greek, (const uint8_t *)"lu/w", 4, &everything,
                      &forms) == MORPHEUS_OK)
  for (size_t i = 0; i < morpheus_generation_result_count(forms); i++)
    if (morpheus_generation_result_get(forms, i, &form) == MORPHEUS_OK)
      printf("%s %u %d\n", form.surface, form.dialect,
             form.morph_flags[flag / 8] >> (flag % 8) & 1);
morpheus_generation_result_free(forms);
// → lu_/omen 0 0
// → lu_/omes 4 0
// → lu^/omen 72 0
// → lu^/omes 76 1
```

The default gives the first three. The last joins a stem that the data give to epic, with its short υ, and an ending that they give to Doric: it belongs to neither, and its flag, `mixed-dialects`, says so. A request that names a dialect leaves these forms out; if you sort the forms of an exhaustive request by their dialects yourself, look at the flag.

λύω has 2,233 forms by default, and 2,305 with this option. Most of those that it adds are forms that no Greek wrote: it serves to invert analysis, as for a table from form to lemma, and to test it, not to show forms to a reader. :n[exclude_preverb_variants / excludePreverbVariants / excludePreverbVariants / MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS] still leaves out the variants of the preverb. In Latin, the option changes nothing.

## Known limits

The figures of this section were measured with version 0.9.0. Of the words of the Perseus treebank (AGDT 2.1) whose lemma generation knows, 98.7 % are among the forms that it gives that lemma by default, and 98.8 % with an exhaustive request. Most of the others are another word for the data, as εἶπον, which is no form of λέγω, or a crasis, as κἀγώ. In the other direction, 99.9 % of the forms of 1,500 lemmas, and 97.6 % of those of 120 compounds, analyze back to their lemma with the same tense and mood.

In Latin, generation gives every reading that analysis gives the words of seven annotated corpora, but for 7 of 233,718, and analysis reads back 99.97 % of the 5.4 million forms of the lexicon.

**A few variants of a preverb are never given**, even by an exhaustive request, though analysis reads them: ἠμφεγνόει, of ἀμφιγνοέω, with an augment before the elided ἀμφ-, or the ἀμπ- of ἀμπέχω. [Compound verbs](/guide/compound-verbs#variants-of-the-preverb) has the other cases.

The verbal adjective in -τός is a lemma of its own, and is not among the forms of its verb. The contract of generation describes every case, for [Greek](https://github.com/defense-humanites/libmorpheus/blob/main/docs/public-api.md#greek-lemma-generation) and for [Latin](https://github.com/defense-humanites/libmorpheus/blob/main/docs/public-api.md#latin-lemma-generation), and the measurements, for [Greek](https://github.com/defense-humanites/libmorpheus/blob/main/docs/public-api.md#measures) and for [Latin](https://github.com/defense-humanites/libmorpheus/blob/main/docs/gener-latin.md#measures), say how these figures were obtained.
