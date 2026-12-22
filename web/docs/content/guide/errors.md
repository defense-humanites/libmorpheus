---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Errors"
description: "What fails and how: the status of an error, the message it carries, what each status means, and what to do about it."
keywords: "exception, troubleshooting, debugging, crash, failure"
---

# Errors

A call that fails says why with a status, the same in every language. This page says how to read it, and what each status means. If you start from what you see, take [Troubleshooting](/guide/troubleshooting).

```python
from libmorpheus import MorpheusError, Status

try:
    greek.analyze("a" * 300)
except MorpheusError as error:
    print(error.status == Status.INPUT_TOO_LONG, error)
# → True input is too long
```

```js [node]
import { MorpheusError, MorpheusStatus } from "@libmorpheus/node";

try {
  await greek.analyze("a".repeat(300));
} catch (error) {
  if (!(error instanceof MorpheusError)) throw error;
  console.log(error.status === MorpheusStatus.InputTooLong, error.message);
}
// → true input is too long
```

```js [wasm]
import { MorpheusError, MorpheusStatus } from "@libmorpheus/wasm";

try {
  greek.analyze("a".repeat(300));
} catch (error) {
  if (!(error instanceof MorpheusError)) throw error;
  console.log(error.status === MorpheusStatus.InputTooLong);
}
// → true
```

```c
char form[300];
memset(form, 'a', sizeof form);
morpheus_result *result = NULL;
morpheus_status status = morpheus_analyze(
  greek, (const uint8_t *)form, sizeof form, 0, &result);
if (status != MORPHEUS_OK)
  printf("%d %s\n", status, morpheus_status_message(status));
// → 4 input is too long
```

Test the status, not the message, whose words may change. An unknown form or lemma is not an error: the result is empty.

## Statuses

| Status | Meaning, and what to do |
| --- | --- |
| :n[Status.INVALID_ARGUMENT / MorpheusStatus.InvalidArgument / MORPHEUS_INVALID_ARGUMENT] | An empty form, a NUL character, an unknown option, or an option that the language does not have, such as a Greek dialect for Latin. A generation asked of an Italian context also gives this status, as does one that asks for the dual while leaving the duals out, and a scansion of a text in Greek script. |
| :n[Status.ABI_MISMATCH / MorpheusStatus.AbiMismatch / MORPHEUS_ABI_MISMATCH] | The program and the native library do not have the same ABI: acquire the release that the package declares. In C, a structure given without its version or its size also gives this status. |
| :n[Status.NO_MEMORY / MorpheusStatus.NoMemory / MORPHEUS_NO_MEMORY] | Memory is exhausted. |
| :n[Status.INPUT_TOO_LONG / MorpheusStatus.InputTooLong / MORPHEUS_INPUT_TOO_LONG] | The form or the lemma is longer than 59 bytes, or the path of the stem library than 511. A text was perhaps given whole: give one word at a time. A scansion takes a whole text, of 4,096 bytes at most. |
| :n[Status.OUT_OF_RANGE / MorpheusStatus.OutOfRange / MORPHEUS_OUT_OF_RANGE] | A result has no record at this index. Only a C program can meet it. |
| :n[Status.INTERNAL_ERROR / MorpheusStatus.InternalError / MORPHEUS_INTERNAL_ERROR] | The engine failed. A missing file of the data is the first cause to look for, when the files were copied by hand or are loaded in WebAssembly: give the library [the whole set](/wasm/module-and-data#the-files). Otherwise, [report it](https://github.com/defense-humanites/libmorpheus/issues) with the form. |
| :n[Status.BUFFER_TOO_SMALL / MorpheusStatus.BufferTooSmall / MORPHEUS_BUFFER_TOO_SMALL] | The memory given for a record is too small. Only a C program can meet it. |
| :n[Status.STEMLIB_ERROR / MorpheusStatus.StemlibError / MORPHEUS_STEMLIB_ERROR] | Files are missing or unreadable: the path is wrong, the dataset does not have the language, or, for generation, the index is absent. |
| :n[Status.RESULT_LIMIT_EXCEEDED / MorpheusStatus.ResultLimitExceeded / MORPHEUS_RESULT_LIMIT_EXCEEDED] | A generation has more forms than its limit: raise it, or add filters. |

## Other errors

::: for python
A context or a library used after it is closed raises `RuntimeError`. A form that contains a NUL character, or a limit or a value out of range, as `tense=2**32`, raises `ValueError`, and a form that is not a string `AttributeError`. A value that is not a whole number, as `tense=1.9`, raises `TypeError`. The commands raise `AcquisitionError` when a download or a verification fails, and remove what they had written.
:::

::: for node
A context used after it is closed rejects with an `Error`, as does a form that is not a string. Filters of the wrong type give a `TypeError`, as does a language such as `NaN`, and a limit out of range a `RangeError`.
:::

::: for wasm
A context used after it is closed throws a `MorpheusError`. An argument of the wrong type throws a `TypeError`, and a limit or flags out of range a `RangeError`. A path of the data that leaves their root throws an `Error`.
:::

::: for c
The library writes nothing on the standard output or the standard error, except in [the compatibility API](/c/cruncher#the-compatibility-api): the status is all it says. A function that fails leaves the pointer to its result as `NULL`, which every `…_free()` accepts.
:::

## Truncated fields

A record has room for 63 characters in each text field, and for 23 in the domains. A longer text, which no ordinary word gives, is cut, and :n[truncated_fields / truncatedFields / truncatedFields / morpheus_result_truncated_fields()] says which fields were.
