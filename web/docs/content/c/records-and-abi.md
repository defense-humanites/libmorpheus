---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Records and ABI"
description: "The layout of the records, the masks and the flags, the truncated fields, and what the ABI version guarantees to a program compiled against another release."
---

# Records and ABI

A result holds records of a fixed size, which the program copies into its own structures. This page describes what they contain, and what stays the same from one release to the next.

## The record of an analysis

`morpheus_analysis` has twelve numbers, thirteen texts, and the flags. [Fields](/reference/fields) describes each.

- **The numbers** are `uint32_t`, and take the values of [Values and codes](/reference/values), 0 when the trait does not apply. Compare person, number, tense, mood, degree, and part of speech with `==`. Gender, case, voice, dialect, and region are masks: test them with `&`, but compare the voice with the [two combined values](/reference/values#voice) first.
- **The texts** are arrays of `MORPHEUS_TEXT_CAPACITY` bytes, 64, which end in NUL; `domains` has `MORPHEUS_DOMAIN_CAPACITY`, 24. They are in Beta Code for Greek.

```c
morpheus_result *result = NULL;
morpheus_analysis a;
if (morpheus_analyze(greek, (const uint8_t *)"dw=ron", 6, 0, &result)
    == MORPHEUS_OK) {
  for (size_t i = 0; i < morpheus_result_count(result); i++) {
    if (morpheus_result_get(result, i, &a) != MORPHEUS_OK) continue;
    if (a.grammatical_case & MORPHEUS_CASE_ACCUSATIVE)
      printf("%s can be an accusative\n", a.raw);
    if (a.number == MORPHEUS_NUMBER_SINGULAR) puts("singular");
  }
}
morpheus_result_free(result);
// → dw=ron can be an accusative
// → singular
```

`morpheus_generation`, the record of a generated form, has the same numbers and flags, with two texts, `surface` and `lemma`.

## Morphology flags

`morph_flags` is a set of bits, on 11 bytes. The constant of a flag is its index: flag *n* is bit `1 << (n % 8)` of byte `n / 8`.

```c
#include <stdbool.h>
#include <morpheus/morpheus.h>

static bool has_flag(const uint8_t *flags, morpheus_morph_flag flag) {
  return flags[flag / 8] & (1u << (flag % 8));
}

/* In main(), after Getting started: */
morpheus_result *result = NULL;
morpheus_analysis a;
if (morpheus_analyze(greek, (const uint8_t *)"e)/lusa", 7, 0, &result)
      == MORPHEUS_OK &&
    morpheus_result_get(result, 0, &a) == MORPHEUS_OK &&
    has_flag(a.morph_flags, MORPHEUS_MORPH_FLAG_HAS_AUGMENT))
  printf("%s has its augment, %s\n", a.raw, a.augment);
morpheus_result_free(result);
// → e)/lusa has its augment, e)
```

[Morphology flags](/reference/morphology-flags) lists the 85 of them.

## Truncated texts

A text longer than its field is cut, and still ends in NUL. `morpheus_result_truncated_fields()` gives a mask of the fields that were, `MORPHEUS_TRUNCATED_LEMMA` for the lemma. It is 0 for every ordinary word: check it where a cut text would do harm.

## What the ABI guarantees

`MORPHEUS_ABI_VERSION` is the version that the header describes, and `morpheus_abi_version()` the one of the library loaded. It is 2 today. Within a version:

- no function is removed, and none changes its parameters or its meaning;
- no constant takes another value;
- the records keep their size and their layout;
- functions, constants, and options may be added.

A program compiled against a release thus runs with a later one of the same ABI. `morpheus_open()` checks the version that the program gives, and fails with `MORPHEUS_ABI_MISMATCH` when it differs. The name of the shared library carries a number of its own, 1: `libmorpheus.so.1`.

The structures that the program fills, `morpheus_config`, `morpheus_generation_options`, and `morpheus_scansion_options`, begin with a version and a size: set both, with `sizeof`, and set the other fields that you do not use to zero, as a designated initializer does.

An option that a release adds is unknown to the earlier ones, which refuse it: `MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS` needs 0.6.0, and `MORPHEUS_GENERATION_EXHAUSTIVE` 0.9.0. To run with an earlier release, do not give it.
