---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Getting started"
description: "Install libmorpheus, acquire a stem library, and analyze a first Greek form, in Python, JavaScript, or C."
keywords: "installation, quickstart, quick start, pip, npm, download"
---

# Getting started

libmorpheus takes a word as a text writes it, in Ancient Greek or Latin, and returns its **lemmas**, the words under which a dictionary has it, with the grammar of each reading. This page installs it, acquires the data it reads, and analyzes a first form.

The examples of this documentation come in three languages: pick yours above any of them, or in the header, and all the others follow. Where yours is missing, the first one shows.:in[node wasm]{ JavaScript has two packages: `@libmorpheus/node`, for Node.js, calls the native library; `@libmorpheus/wasm` runs in browsers, Deno, Bun, and edge runtimes, and in Node.js where no native library is published.}

## Install

```sh [python]
python3 -m venv .venv
. .venv/bin/activate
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
archive=libmorpheus-0.11.0-Linux-x86_64-glibc.tar.gz
curl -LO "$release/v0.11.0/$archive" -LO "$release/v0.11.0/$archive.sha256"
sha256sum --check "$archive.sha256"
mkdir morpheus-native
tar -xzf "$archive" --strip-components=1 -C morpheus-native
```

::: for python
The package requires Python 3.11 or later, has no dependencies, and is typed. It calls a native library, which is published for Linux with glibc and for macOS on Apple Silicon. There is none for Windows, where the one for Linux [works in WSL 2](/reference/platforms#windows), nor for Intel Macs. The [WebAssembly package](/wasm/module-and-data) runs on both, from JavaScript.
:::

::: for node
The package requires Node.js 20 or later, is ESM-only, and ships its type declarations. It calls a native library, which is published for Linux with glibc and for macOS on Apple Silicon. On Windows, use it [in WSL 2](/reference/platforms#windows), or take the [WebAssembly package](/wasm/module-and-data), which also runs on an Intel Mac.
:::

::: for wasm
The package is ESM-only, and runs on every system. It ships its type declarations and the compiled module, which has the library in it.
:::

::: for c
There are archives for Linux with glibc and for macOS on Apple Silicon, and none for Windows or Intel Macs: [Install and link](/c/install-and-link) lists them, and covers CMake and `pkg-config`.
:::

The packages are under the AGPL-3.0-or-later, a license that also covers use over a network. If you do not publish the sources of your application, read [Licensing](/reference/licensing) before you build on them.

## Acquire the data

The analyzer reads a **stem library**: the stems, endings, and rules of a language, compiled in a directory of binary files. No package contains one. **If you work on Latin alone**, [Latin](/guide/latin#for-latin-alone) has the commands and the first program: go there now. A command downloads a given version from its publisher, verifies it, and writes it to a new directory. For Greek, take the Alpheios stem library:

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
The command also acquires the native library, which the package does not contain either. It writes two directories, `morpheus-native` and `morpheus-data`. To generate forms, you will also need an index, which a tool for Node.js, Bun, or Deno prepares, once: [Generation](/guide/generation#the-index) says how. Analysis and scansion do without it.
:::

::: for node
The command also acquires the native library, which the package does not contain either. It writes two directories, `morpheus-native` and `morpheus-data`. `--with-gener` adds the index that [generation](/guide/generation) needs.
:::

::: for wasm
The command writes `morpheus-data`. `--with-gener` adds the index that [generation](/guide/generation) needs, and `--manifest` the list of the files. With Deno, run `deno run -A jsr:@libmorpheus/data` with the same options.
:::

::: for c
The command writes `morpheus-data`, and `--with-gener` adds the index that [generation](/guide/generation) needs. The tool comes from npm, and needs Node.js, Bun, or [Deno](/packages/data) where you prepare the data; your program does not. The `libmorpheus-data` command of the [Python package](/packages/python) does nearly the same without them: it does not prepare the index, and its version 0.8.0 makes [fewer corrections](/guide/stem-data#corrections).
:::

Latin has data of its own, which [Latin](/guide/latin) acquires. [Stem data](/guide/stem-data) describes both.

## Analyze a form

Open a context on the stem library for one language, then analyze a form. Greek is written in [Beta Code](/guide/greek-text), its transcription in ASCII: `e)/lusa` is ἔλυσα. You do not have to write it yourself, since [the next page](/guide/greek-text#convert-a-text) converts Greek script. But a word in Greek script has no analysis, and no error says so.:in[python]{ Save this program as `first.py`, beside the two directories that the command wrote, and run `python first.py`:}:in[node]{ Save this program as `first.mjs`, beside the two directories that the command wrote, and run `node first.mjs`:}:in[wasm]{ Save this program as `first.mjs`, beside the directory that the command wrote, and run `node first.mjs`:}:in[c]{ Save this program as `analyze.c`, beside the directories of the library and of the data:}

```python
import json
from pathlib import Path

from libmorpheus import Language, Library

native = Path("morpheus-native")
receipt = json.loads((native / "MORPHEUS-NATIVE.json").read_text())

library = Library(native / receipt["libraryPath"])
greek = library.context("morpheus-data", Language.GREEK)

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

for (const analysis of await greek.analyze("e)/lusa")) {
  console.log(analysis.lemma, analysis.tense, analysis.mood);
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

::: for c
Compile it against the archive, and run it:

```sh
cc analyze.c -o analyze \
  $(PKG_CONFIG_PATH=morpheus-native/lib/pkgconfig \
    pkg-config --cflags --libs libmorpheus) \
  -Wl,-rpath,"$PWD/morpheus-native/lib"
./analyze
```
:::

ἔλυσα is a form of λύω (`lu/w`), “to release”, in the aorist indicative.:in[python]{ The program finds the native library through `MORPHEUS-NATIVE.json`, which the setup command wrote, since the name of the library depends on the system.}:in[node]{ `nativeLibraryPath()` finds the native library in its directory, since its name depends on the system.}:in[wasm c]{ The library returns numeric codes rather than names: tense 4 is the aorist, and mood 4 the indicative. [Values and codes](/reference/values) lists them}:in[wasm]{.}:in[c]{, each with its constant, such as `MORPHEUS_TENSE_AORIST`.}

::: for wasm
`mountDirectory()` reads the data from the disk, in Node.js, Deno, and Bun: it suits a first try or a script, and [a server](/wasm/servers) or [a browser](/wasm/browsers) loads the files in memory.
:::

**The other examples go on from this program**, on this page and on the next ones: they use `greek`, the context that it opens.:in[python node wasm]{ For each page, take a copy of it, and add the examples of the page at its end, one after the other, but before the lines that [close the context](#close-the-context), which come last.}:in[node wasm]{ An example imports only the names that the program does not have yet.}:in[c]{ Put them in `main()`, after `morpheus_open_path()` and before `morpheus_close()`, in place of the analysis of ἔλυσα, each in a block of its own, `{ … }`, since they use the same names. An example that goes on from another goes in its block.}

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

A form that the analyzer does not know is not an error: the result is empty.

## Close the context

::: for python node wasm
Keep a context open as long as you analyze, and close it when the program ends.:in[python]{ The library and its contexts also work with `with`, which closes them even after an error.}

```python
greek.close()
library.close()
```

```js [node]
await greek.close();
library.close();
```

```js [wasm]
greek.close();
```
:::

::: for c
The program closes its context at the end, with `morpheus_close()`, after it has freed the results: [Memory and ownership](/c/memory-and-ownership) gives the rules.
:::

## Next steps

- [Greek text and Beta Code](/guide/greek-text) converts Greek script to Beta Code, which the analyzer reads, and back. [Latin](/guide/latin) says how Latin is written.
- [Lemmatize a text](/guide/recipes/lemmatize-a-text) finds the lemmas of each of its words, and [Annotate a text](/guide/recipes/annotate-a-text) makes a table of them, with their grammar. [Analyze a corpus](/guide/recipes/analyze-a-corpus) does it for a directory of texts.
- [Reading an analysis](/guide/reading-an-analysis) goes through the fields of a result.
- [Troubleshooting](/guide/troubleshooting) says what to look at when a word has no analysis, or when a program fails.
- [Generation](/guide/generation) goes the other way, from a lemma to its forms, and [Scansion](/guide/scansion) scans verse.

::: for python
- [The Python package](/packages/python) has the commands, the types, and the raw records.
:::

::: for node
- [The Node.js package](/packages/node) has the commands, the promises, and the platforms.
:::

::: for wasm
- [Browsers](/wasm/browsers) analyzes words in a web page, [Servers](/wasm/servers) in a service, and [Cloudflare Workers](/wasm/cloudflare-workers) on the edge.
:::

::: for c
- [Install and link](/c/install-and-link) begins the section on C, with CMake, the ownership of the results, and the bindings.
:::
