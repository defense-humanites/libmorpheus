---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "The Python package"
description: "What libmorpheus on PyPI contains, its commands, its types, its raw records, and how to acquire the library and the data from a program."
---

# The Python package

`libmorpheus` on PyPI calls the C library through `ctypes`, from the standard library. It is pure Python, without dependencies, for Python 3.11 and later. This page describes what belongs to it alone, and [Functions and classes](/reference/functions) gives its interface. The native library that it calls is published for [some platforms](/reference/platforms) only.

## What it contains

The package has the interface, its types, and three commands. It has neither the native library nor a stem library, and installing it downloads nothing else. It looks for no library in the system, and reads no environment variable: a program gives both paths.

## The commands

| Command | Acquires |
| --- | --- |
| `libmorpheus-setup --dataset <name>` | The native library, in `morpheus-native`, and a dataset, in `morpheus-data`. `--native-output` and `--data-output` change the directories. |
| `libmorpheus-native --output <directory>` | The native library alone, for this computer. |
| `libmorpheus-data --dataset <name> --output <directory>` | A dataset alone. [Stem data](/guide/stem-data#the-command) gives its options. |

Each is also a module, `python -m libmorpheus.setup`, and a function:

```python no-run
from libmorpheus import setup_morpheus

receipt = setup_morpheus(
    "alpheios",
    native_output="native",
    data_output="greek-data",
)
print(receipt["nativeLibraryPath"], receipt["dataOutput"])
```

`acquire_native()` and `acquire_data()` do each part. They raise `AcquisitionError` when a download or a verification fails, and leave nothing behind.

## The path of the library

The receipt of the native library, `MORPHEUS-NATIVE.json`, gives the path of the shared library in its directory, whose name depends on the system:

```python
import json
from pathlib import Path

native = Path("morpheus-native")
receipt = json.loads((native / "MORPHEUS-NATIVE.json").read_text())
print(receipt["nativeVersion"], receipt["abiVersion"])
library_path = native / receipt["libraryPath"]
# → 0.10.0 2
```

## Types

The package is typed, and editors know every field. The results are frozen dataclasses: `Analysis` and `Generation`, in tuples. `generate()` returns a `Generations`, a tuple with the property `skipped_records`.

The enumerations (`Case`, `Tense`…) are for the filters and the raw records. The named fields hold strings: compare `analysis.tense` with `"aorist"`.

## Raw records

`analyze_raw()` and `generate_raw()` return the codes of the C library, in place of the names:

```python
from libmorpheus import Case, Tense

raw = greek.analyze_raw("dw=ron")[0]
print(raw.tense == Tense.NONE, raw.grammatical_case)
print(Case.ACCUSATIVE in Case(raw.grammatical_case))
# → True 50
# → True
```

## Threads

The calls release the interpreter's lock while the engine works. One context takes one call at a time, and several work in parallel: [Contexts and threads](/guide/contexts) has an example with `ThreadPoolExecutor`.
