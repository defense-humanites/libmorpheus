---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Writing a binding"
description: "Call the C library from a language that has no package yet: the functions made for it, the order of the calls, and what to check."
keywords: "FFI, Rust, Go, Java, C#, .NET, Ruby, PHP, Julia, R, Perl, Lua, wrapper"
---

# Writing a binding

The C interface was made to be called from other languages: no callback, no variable arguments, no pointer inside a result. This page gives the functions to use, and shows them in Python with `ctypes`, as any language with a foreign function interface can call them.

## The functions to use

| Instead of | Use | Because |
| --- | --- | --- |
| `morpheus_open()` | `morpheus_open_path()` | It takes a path and its length, with no structure that holds a pointer. |
| `morpheus_result_get()` | `morpheus_result_copy()` | It copies a record into a buffer, whose size it checks. |
| `sizeof(morpheus_analysis)` | `morpheus_analysis_size()` | It is the size that the library writes. |

## The calls, in order

1. Load the library, and compare `morpheus_abi_version()` with the version that you support, 2.
2. Compare `morpheus_analysis_size()` with the size that you decode, 852 bytes, and `morpheus_generation_size()` with 188. To scan, compare `morpheus_scansion_size()` with 20 and `morpheus_syllable_size()` with 44.
3. Open a context with `morpheus_open_path()`.
4. Analyze: give the bytes of the form, their length, the options on 64 bits, and the address of a pointer for the result.
5. Read the count, then copy each record into one buffer, and decode it.
6. Free the result, even after an error in the decoding.

```python
import ctypes

morpheus = ctypes.CDLL("morpheus-native/lib/libmorpheus.so")
morpheus.morpheus_analysis_size.restype = ctypes.c_size_t
morpheus.morpheus_result_count.restype = ctypes.c_size_t
morpheus.morpheus_result_count.argtypes = [ctypes.c_void_p]
morpheus.morpheus_result_copy.argtypes = [
    ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t,
]
morpheus.morpheus_analyze.argtypes = [
    ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint64,
    ctypes.c_void_p,
]
morpheus.morpheus_open_path.argtypes = [
    ctypes.c_uint32, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint32,
    ctypes.c_void_p,
]
morpheus.morpheus_result_free.argtypes = [ctypes.c_void_p]
morpheus.morpheus_close.argtypes = [ctypes.c_void_p]

assert morpheus.morpheus_abi_version() == 2
size = morpheus.morpheus_analysis_size()
assert size == 852

context, result = ctypes.c_void_p(), ctypes.c_void_p()
path, form = b"morpheus-data", b"e)/lusa"
assert morpheus.morpheus_open_path(
    2, path, len(path), 0, ctypes.byref(context)) == 0
assert morpheus.morpheus_analyze(
    context, form, len(form), 0, ctypes.byref(result)) == 0

record = ctypes.create_string_buffer(size)
for index in range(morpheus.morpheus_result_count(result)):
    assert morpheus.morpheus_result_copy(result, index, record, size) == 0
    tense = int.from_bytes(record.raw[32:36], "little")
    lemma = record.raw[176:240].split(b"\0")[0].decode()
    print(lemma, tense)

morpheus.morpheus_result_free(result)
morpheus.morpheus_close(context)
# → lu/w 4
```

## The layout

A record begins with its twelve `uint32_t`, in the order of the structure, at the offsets 0 to 44. The texts follow from offset 48, each on 64 bytes, then the domains on 24 and the flags on 11; a byte completes the record.

| Field | Offset | Field | Offset |
| --- | ---: | --- | ---: |
| `struct_size` | 0 | `raw` | 48 |
| `part_of_speech` | 4 | `workword` | 112 |
| `dialect` | 8 | `lemma` | 176 |
| `geographic_region` | 12 | `preverb` | 240 |
| `person` | 16 | `augment` | 304 |
| `number` | 20 | `stem` | 368 |
| `gender` | 24 | `suffix` | 432 |
| `grammatical_case` | 28 | `ending` | 496 |
| `tense` | 32 | `crasis` | 560 |
| `mood` | 36 | `dictionary_form` | 624 |
| `voice` | 40 | `english_form` | 688 |
| `degree` | 44 | `raw_preverb` | 752 |
| | | `domains` | 816 |
| | | `morph_flags` | 840 |

The record of a generated form has the same twelve numbers, then `surface` at 48, `lemma` at 112, and `morph_flags` at 176.

To filter a generation, fill a `morpheus_generation_options`, of 64 bytes, all zero but for what you set, or pass `NULL` for no filter. Every field is on 32 bits, except `result_limit`, on 64:

| Field | Offset | Field | Offset |
| --- | ---: | --- | ---: |
| `version`: 1 | 0 | `number` | 36 |
| `struct_size`: 64 | 4 | `gender` | 40 |
| `result_limit` | 8 | `grammatical_case` | 44 |
| `flags` | 16 | `tense` | 48 |
| `part_of_speech` | 20 | `mood` | 52 |
| `dialect` | 24 | `voice` | 56 |
| `geographic_region` | 28 | `degree` | 60 |
| `person` | 32 | | |

To scan, fill a `morpheus_scansion_options`, of 24 bytes: `version`, 1, at 0; `struct_size`, 24, at 4; `meter` at 8; `flags` at 12; and `result_limit`, on 64 bits, at 16. The records of a scansion have 32-bit fields alone, one after the other: in `morpheus_scansion`, `struct_size`, `meter`, `penalty`, `syllable_count`, and `word_count`; in `morpheus_syllable`, `struct_size`, `word`, `word_offset`, `word_length`, `offset`, `length`, `quantity`, `evidence`, `weight`, `foot`, and `flags`.

The mask of the truncated fields is on 32 bits, and the options of an analysis on 64: [Values and codes](/reference/values#options) gives the bit of each option and of each flag.

## What a binding should keep

- **One context for a thread**, or a lock on each: the library has none.
- **The difference between an empty result and an error**: an unknown form is not an error.
- **The skipped records** of a generation, with their count.
- **The codes it does not know**: a later release may add a value. Give `unknown`, rather than fail.
- **No data in the package**: [Licensing](/reference/licensing#the-stem-data) says why.

The sources of the [Python package](https://github.com/defense-humanites/libmorpheus/tree/main/bindings/python) and of the [Node.js one](https://github.com/defense-humanites/libmorpheus/tree/main/bindings/js/node) are examples to start from.
