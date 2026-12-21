---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Memory and ownership"
description: "Who owns and frees the contexts and the results of the C library, how long they live, and what threads may share."
---

# Memory and ownership

The library gives two kinds of objects, contexts and results, which the caller owns and frees. This page gives the rules, which hold for every function.

## What to free, and with what

| Made by | Freed by |
| --- | --- |
| `morpheus_open()`, `morpheus_open_path()` | `morpheus_close()` |
| `morpheus_analyze()` | `morpheus_result_free()` |
| `morpheus_generate()` | `morpheus_generation_result_free()` |
| `morpheus_scan()` | `morpheus_scansion_result_free()` |
| `morpheus_compat_analyze()` | `morpheus_compat_output_free()` |

- **Free a result even when it is empty.** No analysis is a success, with a result of count zero.
- **A failure gives nothing to free.** The function returns its status and no object. With the pointer set to `NULL` beforehand, the same code serves for both: every function that frees accepts `NULL`.
- **Never free with `free()`**: the library may have an allocator other than that of the program.

## How long things live

- **A result does not depend on its context.** It can be read, and freed, after the context is closed, or from another thread.
- **A record belongs to you.** `morpheus_result_get()` copies it into your structure, texts included, which lives on when the result is freed.
- **The text of `morpheus_status_message()`** belongs to the library, and never changes: do not free it.
- **The data of `morpheus_compat_output_data()`** belongs to its output: copy it before you free this.

```c
/* A result read after its context is closed. */
morpheus_result *result = NULL;
morpheus_analysis a;
morpheus_status status =
  morpheus_analyze(greek, (const uint8_t *)"lo/gon", 6, 0, &result);
morpheus_close(greek);

if (status == MORPHEUS_OK && morpheus_result_count(result) > 0)
  status = morpheus_result_get(result, 0, &a);
morpheus_result_free(result);

if (status == MORPHEUS_OK) printf("%s\n", a.lemma);
// → lo/gos
```

## Inputs

A form, a lemma, and a path are given by a pointer and a length in bytes. They need no final NUL, and must not contain one, so that you can give a part of a larger buffer without copying it. The library keeps no pointer to them after the call.

## Threads

Distinct contexts can work at the same time, each in its thread. The calls on one context, `morpheus_close()` included, must come one after the other: protect it with a lock, or give each thread its own, as [Contexts and threads](/guide/contexts) shows. Several threads can read a result at the same time, as long as none frees it.
