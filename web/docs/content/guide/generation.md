---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Generation"
description: "From a lemma to its forms: the index it needs, its filters, its limit, and what its forms are and are not. Experimental, for Ancient Greek."
keywords: "inflection, inflect, declension, decline, conjugation, conjugate, paradigm, inflected forms"
---

# Generation

Generation returns the forms that analysis would attribute to a lemma. Use it to find a word in texts under all its forms, to make a table from form to lemma, or to check the stem library. It is for Ancient Greek alone.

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

:in[python]{Open it in place of `morpheus-data`: `greek = library.context("greek-data", Language.GREEK)`. On a computer without Node.js, the Python command can install an index prepared elsewhere, with `--gener-index`. }A context reads the index at its first generation, then keeps it. Without it, generation fails, and analysis works.

## Generate, with filters

A request takes a lemma, and filters, which a form must all match: part of speech, person, number, gender, case, tense, mood, voice, degree, dialect, region.

**A name without a number stands for its homographs.** The stem library numbers them: λέγω is `le/gw2`, and ξένος `ce/nos1` or `ce/nos2`. `le/gw` gives the forms of `le/gw2`, and `ce/nos` those of both, each under its own lemma; `ce/nos2` gives its own alone. [Search a text by lemma](/guide/recipes/search-by-lemma#a-name-and-its-homographs) shows how to keep those of one word.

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

- A **dialect filter** keeps the forms of the dialect, and those that belong to none in particular, which are most of them.
- A **gender, case, voice, dialect, or region** is a mask, and a form matches when it shares one of its values: the middle also returns the medio-passive forms, and the medio-passive returns the middle and the passive ones too.
- A form that several readings share comes once for each.
- The duals come with the rest, unless you leave them out or filter by number. Asking for the dual while leaving the duals out is an invalid argument.
- An unknown lemma gives an empty result, as does a request whose filters match no form.

The surfaces carry [quantities](/guide/greek-text#quantities), to remove before you compare them with a text.

## The limit

Without filters, a verb has thousands of readings: λύω has 2,233, for about 1,360 distinct spellings, and some compounds have more than 10,000. The request takes a limit, :n[result_limit / resultLimit / resultLimit / result_limit], of 65,536 at most, which is also the default. It is a guard, not a page size: beyond it, the request fails, and returns no partial result.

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

Generation returns what analysis accepts, not what texts attest. Beside the usual forms come:

- those of every dialect, with the late and the poetic ones, each with its dialects and its flags;
- the indicatives without augment, as Homer has them, flagged `unaugmented`;
- the irregular forms with a movable ν, and the clitics with the accent that a following enclitic gives them;
- regular forms that no text may contain.

**It is not a paradigm to learn from.** To show one, choose among the forms with a dialect filter and the flags, and check them in a grammar. The same form may also belong to another lemma: to search a text, confirm each match by an analysis, as [Search a text by lemma](/guide/recipes/search-by-lemma) does.

## Known limits

On the verbs, nouns, adjectives, and pronouns of the Perseus treebank (AGDT 2.1), generation returns 95.2 % of the readings that analysis gives. The rest are mostly readings that analysis gives without regard to accent, compounds that it makes up, and marks of running text, such as a second accent. In the other direction, more than 99.5 % of the generated forms, on samples, analyze back to their lemma.

The verbal adjective in -τός is a lemma of its own, and is not among the forms of its verb. [The contract of generation](https://github.com/defense-humanites/libmorpheus/blob/main/docs/public-api.md#greek-lemma-generation) describes every case, and [the measurements](https://github.com/defense-humanites/libmorpheus/blob/main/docs/gener-derivations.md#measures) say how these figures were obtained.
