---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "The data tool"
description: "@libmorpheus/data acquires the stem libraries for any of the packages, from the command line or from a program, and prepares the generation index."
---

# The data tool

`@libmorpheus/data` downloads a stem library from its publisher, verifies it, and writes it. It serves every package, and has no data in it. It needs Node.js 20 or later, Deno, or Bun.

```sh
npx @libmorpheus/data --dataset alpheios --with-gener \
  --output ./morpheus-data
```

```sh
deno run -A jsr:@libmorpheus/data --dataset alpheios --with-gener \
  --output ./morpheus-data
```

[Stem data](/guide/stem-data) describes the datasets, the options, and what the command writes. `@libmorpheus/node` installs this tool, as `libmorpheus-data`: its version 0.10.0 installs data 0.7.0. The Python package has a command of the same name and the same options, except `--with-gener`; its version 0.10.0 makes the corrections of data 0.7.0. The Greek data of 0.7.0 [need the library 0.11.0](/guide/upgrading#the-data-of-libmorpheus-data-0-7-0).

## From a program

```js no-run
import { acquireMorpheusData } from "@libmorpheus/data";

const receipt = await acquireMorpheusData({
  dataset: "perseids",
  output: "./latin-data",
  languages: ["lat"],
  subset: "runtime",
  manifest: true,
});
console.log(receipt.source.revision, receipt.subset.count);
```

The function rejects, and removes what it wrote, when a download or a verification fails, and when the directory exists. `MORPHEUS_DATASETS` describes the datasets that the version pins, and `isRuntimeFile()` says whether the library reads a file:

```js
import { isRuntimeFile, MORPHEUS_DATASETS } from "@libmorpheus/data";

console.log(MORPHEUS_DATASETS.perseids.languages);
console.log(isRuntimeFile("Latin/steminds/nomind", ["lat"]));
console.log(isRuntimeFile("Latin/stemsrc/ls.nom", ["lat"]));
// → [ 'grc', 'lat' ]
// → true
// → false
```

## What it checks

The archive comes from GitHub, at a revision that the package pins. The tool compares the number of the files, the digest of the whole tree, and that of the license with those that the package knows, before it writes anything. It then [corrects some errors](/guide/stem-data#corrections); `corrections: false` leaves the data as they are. With `--with-gener`, it also compares the index that it prepares with the one of the release.

The receipt, `MORPHEUS-DATA.json`, records all this. The manifest, `stemlib-manifest.json`, lists every file with its size and its digest.
