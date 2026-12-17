---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "The Node.js package"
description: "What @libmorpheus/node contains, its commands, its prebuilt addons, its raw records, and the platforms on which it runs."
---

# The Node.js package

`@libmorpheus/node` calls the C library through an addon, compiled beforehand for three platforms. This page describes what belongs to it alone, and [Functions and classes](/reference/functions) gives its interface. For another platform, or a browser, take [`@libmorpheus/wasm`](/wasm/module-and-data).

## What it contains

| Part | In the package |
| --- | --- |
| The interface and its types | yes |
| The addon for this platform | yes, as an optional dependency |
| The native library | no: `libmorpheus-setup`, or `libmorpheus-native` |
| A stem library | no: `libmorpheus-setup`, or `libmorpheus-data` |

The addons are for Linux x86-64 and aarch64, with glibc 2.34 or later on x86-64, and for macOS on Apple Silicon: see [Platforms](/reference/platforms). npm chooses the one for the platform among the optional dependencies: do not install with `--omit=optional`. No script runs at the installation.

## The commands

| Command | Acquires |
| --- | --- |
| `npx libmorpheus-setup --dataset <name>` | The native library, in `morpheus-native`, and a dataset, in `morpheus-data`. `--native-output` and `--data-output` change the directories, and `--with-gener` prepares the generation index. |
| `npx libmorpheus-native --output <directory>` | The native library alone, for this computer. |
| `npx libmorpheus-data --dataset <name> --output <directory>` | A dataset alone. [Stem data](/guide/stem-data#the-command) gives its options. |

Each is also a function, from an entry point of its own:

```js [node] no-run
import { setupMorpheus } from "@libmorpheus/node/setup";

const receipt = await setupMorpheus({
  dataset: "alpheios",
  withGener: true,
  nativeOutput: "./native",
  dataOutput: "./greek-data",
});
console.log(receipt.nativeLibraryPath, receipt.dataOutput);
```

`@libmorpheus/node/native` has `acquireMorpheusNative()` and `nativeLibraryPath()`, which gives the path of the shared library in its directory, whatever the system. `@libmorpheus/node/data` is [`@libmorpheus/data`](/packages/data).

## Promises

`analyze()` and `generate()` return promises, and work outside the main thread. The calls on one context are made one after the other, in order. `context.close()` waits for them, and `library.close()` throws while a context is open:

```js [node]
try {
  library.close();
} catch (error) {
  console.log(error.message);
}
// → Close all Morpheus contexts before the library
```

## Results

The results are plain objects. Their arrays, such as `genders`, are frozen, and shared between the records with the same values: copy one before you change it, `[...analysis.genders]`. The array that `generate()` returns has the property `skippedRecords`, which is not enumerable.

`analyzeRaw()` and `generateRaw()` return the codes of the C library, in place of the names:

```js [node]
import { MorpheusCase } from "@libmorpheus/node";

const [raw] = await greek.analyzeRaw("dw=ron");
console.log(raw.grammaticalCase);
console.log((raw.grammaticalCase & MorpheusCase.Accusative) !== 0);
// → 50
// → true
```
