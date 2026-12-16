---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Getting started"
description: "Install libmorpheus, acquire a stem library, and analyze a first Greek form, in Python, JavaScript, or C."
---

# Getting started

libmorpheus takes an inflected form of Ancient Greek or Latin and returns its lemmas, with the morphology of each. This page installs it, acquires the data it reads, and analyzes a first form.

Every example of this documentation comes in three languages: pick yours above any of them, or in the header, and all the others follow.

::: for node wasm
JavaScript has two packages: `@libmorpheus/node`, for Node.js, calls the native library; `@libmorpheus/wasm` runs in browsers, Deno, Bun, and edge runtimes, and in Node.js where no native library is published.
:::

## Install

```sh [python]
pip install libmorpheus
```

```sh [node]
npm install @libmorpheus/node
```

```sh [wasm]
npm install @libmorpheus/wasm      # npm, Bun, bundlers
deno add jsr:@libmorpheus/wasm     # Deno
```

```sh [c]
# Linux x86-64; the releases page has the other archives
release=https://github.com/defense-humanites/libmorpheus/releases/download
archive=libmorpheus-0.6.0-Linux-x86_64-glibc.tar.gz
curl -LO "$release/v0.6.0/$archive" -LO "$release/v0.6.0/$archive.sha256"
sha256sum --check "$archive.sha256"
mkdir morpheus-native
tar -xzf "$archive" --strip-components=1 -C morpheus-native
```

::: for python
The package requires Python 3.11 or later, and has no dependencies. It is typed.
:::

::: for node
The package requires Node.js 20 or later, and is ESM-only. It ships its type declarations.
:::

::: for wasm
The package is ESM-only, and ships its type declarations and the compiled module, which has the library in it.
:::

::: for c
[Install and link](/c/install-and-link) covers CMake, `pkg-config`, and the other platforms.
:::

## Acquire the data

The analyzer reads a **stem library**: the stems, endings, and rules of a language, compiled in a directory of binary files. No package contains one. A command downloads a pinned version from its publisher, verifies it, and writes it into a new directory. For Greek, take the Alpheios stem library:

```sh [python]
libmorpheus-setup --dataset alpheios
```

```sh [node]
npx libmorpheus-setup --dataset alpheios --with-gener
```

```sh [wasm]
npx @libmorpheus/data --dataset alpheios --with-gener --manifest \
  --output ./morpheus-data
```

```sh [c]
npx @libmorpheus/data --dataset alpheios --with-gener \
  --output ./morpheus-data
```

::: for python
The command also acquires the native library, which the package does not contain either. It writes two directories, `morpheus-native` and `morpheus-data`. [Generation](/guide/generation) needs an index besides, which its page acquires.
:::

::: for node
The command also acquires the native library, which the package does not contain either. It writes two directories, `morpheus-native` and `morpheus-data`. `--with-gener` adds the index that [generation](/guide/generation) needs.
:::

::: for wasm
The command, which needs Node.js, writes `morpheus-data`. `--with-gener` adds the index that [generation](/guide/generation) needs, and `--manifest` the list of the files. Without Node.js, the `libmorpheus-data` command of the Python package does the same, but for the index.
:::

::: for c
The command writes `morpheus-data`, and `--with-gener` adds the index that [generation](/guide/generation) needs. The tool comes from npm, and needs Node.js where you prepare the data; your program does not. Without Node.js, the `libmorpheus-data` command of the [Python package](/packages/python) does the same, but for the index.
:::

[Stem data](/guide/stem-data) describes the two datasets, and [Latin](/guide/latin) acquires the other one, for that language.

## Analyze a form

Open a context on the stem library for one language, then analyze a form. Greek is written in [Beta Code](/guide/greek-text): `e)/lusa` is ἔλυσα.

```python
import json
from pathlib import Path

from libmorpheus import Language, Library

native = Path("morpheus-native")
receipt = json.loads((native / "MORPHEUS-NATIVE.json").read_text())

with Library(native / receipt["libraryPath"]) as library:
    with library.context("morpheus-data", Language.GREEK) as greek:
        for analysis in greek.analyze("e)/lusa"):
            print(analysis.lemma, analysis.tense, analysis.mood)
# → lu/w aorist indicative
```

```js [node]
import { MorpheusLanguage, MorpheusLibrary } from "@libmorpheus/node";
import { nativeLibraryPath } from "@libmorpheus/node/native";

const library = new MorpheusLibrary(nativeLibraryPath("morpheus-native"));
const greek = library.createContext(
  "morpheus-data",
  MorpheusLanguage.Greek,
);

try {
  for (const analysis of await greek.analyze("e)/lusa")) {
    console.log(analysis.lemma, analysis.tense, analysis.mood);
  }
} finally {
  await greek.close();
  library.close();
}
// → lu/w aorist indicative
```

```js [wasm]
import { createMorpheus, MorpheusLanguage } from "@libmorpheus/wasm";

const morpheus = await createMorpheus();
const greek = morpheus.open({
  stemlib: morpheus.mountDirectory("morpheus-data"),
  language: MorpheusLanguage.Greek,
});

for (const analysis of greek.analyze("e)/lusa")) {
  console.log(analysis.lemma, analysis.tense, analysis.mood);
}
greek.close();
// → lu/w 4 4
```

```c
#include <morpheus/morpheus.h>
#include <stdio.h>
#include <string.h>

int main(void) {
  const char *path = "morpheus-data", *form = "e)/lusa";
  morpheus_context *greek = NULL;
  morpheus_result *result = NULL;
  morpheus_analysis analysis;

  morpheus_status status = morpheus_open_path(
    MORPHEUS_ABI_VERSION, (const uint8_t *)path, strlen(path),
    MORPHEUS_LANGUAGE_GREEK, &greek);
  if (status == MORPHEUS_OK)
    status = morpheus_analyze(
      greek, (const uint8_t *)form, strlen(form), 0, &result);
  if (status != MORPHEUS_OK)
    fprintf(stderr, "%s\n", morpheus_status_message(status));

  for (size_t i = 0; i < morpheus_result_count(result); i++)
    if (morpheus_result_get(result, i, &analysis) == MORPHEUS_OK)
      printf("%s %u %u\n", analysis.lemma, analysis.tense, analysis.mood);

  morpheus_result_free(result);
  morpheus_close(greek);
  return status == MORPHEUS_OK ? 0 : 1;
}
// → lu/w 4 4
```

ἔλυσα is a form of λύω (`lu/w`), in the aorist indicative.

::: for wasm
WebAssembly returns the numeric codes of the C library rather than names: tense 4 is the aorist, and mood 4 the indicative. [Values and codes](/reference/values) lists them. `mountDirectory()` reads the data from the disk, in Node.js, Deno, and Bun: it suits a first try or a script, and [a server](/wasm/servers) or [a browser](/wasm/browsers) loads the files in memory.
:::

::: for c
Compile the program against the archive, and run it:

```sh
cc analyze.c -o analyze \
  $(PKG_CONFIG_PATH=morpheus-native/lib/pkgconfig \
    pkg-config --cflags --libs libmorpheus) \
  -Wl,-rpath,"$PWD/morpheus-native/lib"
./analyze
```

Tense 4 is the aorist, and mood 4 the indicative: [Values and codes](/reference/values) lists the codes, each with its constant (`MORPHEUS_TENSE_AORIST`).
:::

The examples of the other pages go on from this program: they call `greek`, the context opened here, and `latin`, the one of the page on [Latin](/guide/latin).

## One form, several analyses

A form often has more than one analysis. The analyzer returns all those that its data allow, and chooses none: λύομεν may be a present or an imperfect without augment, as in Homer, with a short or a long υ.

```python
for analysis in greek.analyze("lu/omen"):
    print(analysis.stem, analysis.tense, *analysis.dialects)
# → lu present epic
# → lu_ present
# → lu imperfect epic
# → lu_ imperfect ionic homeric
```

```js [node]
for (const analysis of await greek.analyze("lu/omen")) {
  console.log(analysis.stem, analysis.tense, ...analysis.dialects);
}
// → lu present epic
// → lu_ present
// → lu imperfect epic
// → lu_ imperfect ionic homeric
```

```js [wasm]
for (const analysis of greek.analyze("lu/omen")) {
  console.log(analysis.stem, analysis.tense, analysis.dialect);
}
// → lu 1 72
// → lu_ 1 0
// → lu 2 72
// → lu_ 2 24
```

```c
morpheus_result *result = NULL;
morpheus_analysis a;
if (morpheus_analyze(greek, (const uint8_t *)"lu/omen", 7, 0, &result)
    == MORPHEUS_OK) {
  for (size_t i = 0; i < morpheus_result_count(result); i++)
    if (morpheus_result_get(result, i, &a) == MORPHEUS_OK)
      printf("%s %u %u\n", a.stem, a.tense, a.dialect);
}
morpheus_result_free(result);
// → lu 1 72
// → lu_ 1 0
// → lu 2 72
// → lu_ 2 24
```

A form that the analyzer does not know is no error: the result is empty.

## Next steps

- [How it works](/guide/how-it-works) presents the library, its contexts, and its data.
- [Reading an analysis](/guide/reading-an-analysis) goes through the fields of a result.
- [Greek text](/guide/greek-text) converts Greek script to Beta Code and back: given in Greek script, a form has no analysis.
- [Generation](/guide/generation) goes the other way, from a lemma to its forms.
- [Lemmatize a text](/guide/recipes/lemmatize-a-text) puts these together.
