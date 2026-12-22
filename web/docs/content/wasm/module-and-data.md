---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "The module and its data"
description: "What @libmorpheus/wasm contains, where it runs, how to load the module and give it a stem library, and how it differs from the Node.js package."
---

# The module and its data

`@libmorpheus/wasm` is the C library compiled to WebAssembly, behind a small JavaScript interface. It runs where no native library can go. This page says what it contains, and how to give it its data; the next pages cover [servers](/wasm/servers), [browsers](/wasm/browsers), and [Cloudflare Workers](/wasm/cloudflare-workers).

## When to use it

- **In a browser**, in a web worker, under Deno, and on edge runtimes, it is the only choice. Under Bun, it is the one that is tested.
- **In Node.js on Windows, on an Intel Mac, or on Alpine Linux**, for which no native library is published.
- **In Node.js elsewhere**, take [`@libmorpheus/node`](/packages/node): it is faster, takes less memory, and names the values.

The package is under the AGPL-3.0-or-later, which also covers use over a network. If you do not publish the sources of your application, read [Licensing](/reference/licensing) first.

## What differs from Node.js

| | `@libmorpheus/node` | `@libmorpheus/wasm` |
| --- | --- | --- |
| A call | returns a promise | returns the result |
| Values | by name | by [code](/reference/values) |
| Options of an analysis | bits | an object, or bits |
| Parallel work | several contexts | an instance for each worker |

A call blocks its thread for a millisecond or less, and much longer for a large generation: in a page, run the module in a web worker.

## Load the module

```js [wasm]
import { createMorpheus } from "@libmorpheus/wasm";

const morpheus = await createMorpheus();
console.log(morpheus.version, morpheus.abiVersion);
// → 0.9.1 2
```

The module is two files, `morpheus.mjs` and `morpheus.wasm`, of about 280 KiB together. The first finds the second beside it, on a disk, at an address, or in the JSR registry. Where this is not possible, give the module yourself:

| Option of `createMorpheus()` | For |
| --- | --- |
| `moduleUrl` | Files that you serve yourself: the address of `morpheus.mjs`. |
| `wasmModule` | A `WebAssembly.Module` already compiled, to share between workers, or where compiling is forbidden. |
| `factory` | The default export of `morpheus.mjs`, imported beforehand, where an address cannot be imported. |
| `moduleOptions` | Options for the loader of Emscripten. |

`@libmorpheus/wasm/module` is `morpheus.mjs`, and `@libmorpheus/wasm/morpheus.wasm` the module. Each [release on GitHub](https://github.com/defense-humanites/libmorpheus/releases) also has both files, with their digests.

## Give it the data

The module has a file system of its own, in which it looks for the stem library. Three methods put it there, and return the path to give to `open()`:

| Method | Data | For |
| --- | --- | --- |
| `fetchStemlib(address, paths)` | Downloaded, then kept in memory | Browsers |
| `writeStemlib(entries)` | Given by the program, kept in memory | Servers, Workers |
| `mountDirectory(path)` | Read from the disk at each access | Scripts and tests, in Node.js, Deno, and Bun |

`writeStemlib()` takes pairs of a path and its bytes. It keeps the arrays that it is given, without copying them: do not change them afterwards.

```js [wasm]
import { readFile } from "node:fs/promises";
import { createMorpheus, MorpheusLanguage } from "@libmorpheus/wasm";

const read = (path) => readFile(`morpheus-data/${path}`);
const { files } = JSON.parse(await read("stemlib-manifest.json"));
const entries = await Promise.all(
  files.map(async ({ path }) => [path, await read(path)]),
);

const morpheus = await createMorpheus();
const greek = morpheus.open({
  stemlib: morpheus.writeStemlib(entries),
  language: MorpheusLanguage.Greek,
});
console.log(greek.analyze("lo/gos")[0].lemma);
// → lo/gos
```

## Names for the codes

The records hold the codes of the C library. [`names.mjs`](https://libmorpheus.humanites.fr/names.mjs) gives them the names, and the fields, of the Node.js package, with constants for the filters. The next version of the package will have it, as `@libmorpheus/wasm/names`. Until then, put it beside your program, with its types if you use TypeScript:

```sh
curl -O https://libmorpheus.humanites.fr/names.mjs
curl -O https://libmorpheus.humanites.fr/names.d.mts
```

```js [wasm] goes-on
import {
  hasMorpheusMorphFlag,
  MorpheusNumber,
  nameMorpheusAnalysis,
} from "./names.mjs";

const [strong] = greek.analyze("a)pe/dwke").map(nameMorpheusAnalysis);
console.log(strong.lemma, strong.tense, strong.mood, strong.voices);
console.log(hasMorpheusMorphFlag(strong, "has-preverb"));
// → a)podi/dwmi aorist indicative [ 'active' ]
// → true

const dual = { number: MorpheusNumber.Dual };
console.log(greek.generate("lo/gos", dual).map((form) => form.surface));
// → [ 'lo/goin', 'lo/goii+n', 'lo/gw' ]
```

`nameMorpheusGeneration()` and `nameMorpheusScansion()` do the same for a generated form and for a scansion. [Fields](/reference/fields) describes the named records under the Node.js tab.

## Two languages

An instance can hold several stem libraries, each in a directory of its own, `root` or `mountPoint`: the default one, `/stemlib`, is for one alone.

```js [wasm]
import { createMorpheus, MorpheusLanguage } from "@libmorpheus/wasm";

const morpheus = await createMorpheus();
const greek = morpheus.open({
  stemlib: morpheus.mountDirectory("morpheus-data", "/greek"),
  language: MorpheusLanguage.Greek,
});
const latin = morpheus.open({
  stemlib: morpheus.mountDirectory("latin-data", "/latin"),
  language: MorpheusLanguage.Latin,
});
console.log(greek.analyze("lo/gos").length, latin.analyze("rosam").length);
// → 1 2
```

`fetchStemlib()` and `writeStemlib()` take it too: `{ root: "/latin" }` for the first, and `"/latin"`, after the entries, for the second.

## The files

Acquire them with `--subset runtime`, which leaves out what the library does not read, and `--manifest`, which lists the rest:

```sh
npx @libmorpheus/data --dataset alpheios --with-gener \
  --subset runtime --manifest --output ./greek-data
```

| Language | Dataset | Size |
| --- | --- | ---: |
| Greek | Alpheios | 7 MiB |
| Generation index | Alpheios | 16 MiB |
| Latin | Perseids | 3 MiB |
| Generation index | Perseids | 6 MiB |

Give the module the whole set for a language. `open()` checks a few files, which `Morpheus.requiredFiles()` lists, and the others are read when a form needs them: one that is missing makes these forms fail, with `InternalError`. Leave out `gener.index` if you do not generate.

## Closing

`context.close()` frees a context. An instance is freed with the object that holds it: keep one, rather than create one for each request.
