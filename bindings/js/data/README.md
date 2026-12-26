<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

<br>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/defense-humanites/libmorpheus/main/docs/assets/libmorpheus-logo-sombre.svg">
    <img src="https://raw.githubusercontent.com/defense-humanites/libmorpheus/main/docs/assets/libmorpheus-logo-clair.svg" alt="libmorpheus" width="390">
  </picture>
</p>

<p align="center">
  <b>A command that downloads and verifies the stems and endings that libmorpheus
  reads for Ancient Greek and Latin, and prepares the index that generation needs.</b>
</p>

<p align="center">
  <a href="https://www.npmjs.com/package/@libmorpheus/data"><img src="https://img.shields.io/npm/v/@libmorpheus/data" alt="npm"></a>
  <a href="https://jsr.io/@libmorpheus/data"><img src="https://jsr.io/badges/@libmorpheus/data" alt="JSR"></a>
  <a href="https://github.com/defense-humanites/libmorpheus/actions/workflows/test.yml"><img src="https://github.com/defense-humanites/libmorpheus/actions/workflows/test.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/defense-humanites/libmorpheus/blob/main/LICENSE-AGPL-3.0-or-later"><img src="https://img.shields.io/badge/license-AGPL--3.0--or--later-blue.svg" alt="License: AGPL-3.0-or-later"></a>
</p>

<p align="center">
  <a href="https://libmorpheus.humanites.fr/guide/stem-data"><b>Documentation</b></a>
</p>

<br>

`@libmorpheus/data` acquires the data of
[libmorpheus](https://github.com/defense-humanites/libmorpheus), for any of its
packages and for the C library. It downloads a pinned version of a dataset from
its publisher, verifies each file and the license, and writes them to a new
directory, with a receipt that says where they come from.

The package **contains no linguistic data**, and acquires none when it is
installed.

## Usage

```sh
# Greek, with the index that generation needs
npx @libmorpheus/data --dataset alpheios --with-gener --output ./morpheus-data

# Latin, the files that the library reads, with the index and their list
npx @libmorpheus/data --dataset perseids --languages lat --with-gener \
  --subset runtime --manifest --output ./latin-data
```

The Greek data of `alpheios` need the native library 0.11.0, or `@libmorpheus/wasm` 0.8.0. An
earlier one reads them, but gives a few words a flag that belongs to another: τρίχα, "in
three", the `dissimilation` of θρίξ. With it, use `npx @libmorpheus/data@0.6.0`.

It also runs with `bunx @libmorpheus/data` and `deno run -A
jsr:@libmorpheus/data`.

| Option | Effect |
| --- | --- |
| `--dataset <alpheios\|perseids>` | `alpheios`: Greek, for analysis and generation. `perseids`: Greek and Latin, for analysis, and Latin for generation. |
| `--output <directory>` | The directory to create. An existing one is refused. |
| `--languages <grc,lat>` | Keeps only these languages. |
| `--subset <full\|runtime>` | `full`, the default, writes every file of the languages kept; `runtime`, only those that the library reads. |
| `--with-gener` | Prepares the index for generation: Greek with `alpheios`, Latin with `perseids`. |
| `--no-corrections` | Writes the data exactly as their publisher has them. By default, [a few errors](https://github.com/defense-humanites/libmorpheus/blob/main/docs/analysis-data-corrections.md) of `alpheios`, and of the Latin of `perseids`, are corrected. |
| `--manifest` | Also writes `stemlib-manifest.json`, the list of the files, with their sizes and digests. |

From a program:

```js
import { acquireMorpheusData } from "@libmorpheus/data";

const receipt = await acquireMorpheusData({
  dataset: "perseids",
  output: "./latin-data",
  languages: ["lat"],
  subset: "runtime",
  manifest: true,
});
console.log(receipt.subset.count, receipt.source.revision);
```

## The datasets

| Dataset | Source | Languages | Generation |
| --- | --- | --- | --- |
| `alpheios` | [alpheios-project/morpheus](https://github.com/alpheios-project/morpheus) at `4632415` | Greek | experimental |
| `perseids` | [perseids-tools/morpheus](https://github.com/perseids-tools/morpheus) at `ab6898f` | Greek, Latin | experimental, for Latin |

They stay under the terms of their publishers: read
[Licensing](https://libmorpheus.humanites.fr/reference/licensing) before you
redistribute them.

## Documentation

- [Stem data](https://libmorpheus.humanites.fr/guide/stem-data): the two
  datasets, and how to open them.
- [The data tool](https://libmorpheus.humanites.fr/packages/data): the command,
  its receipt, and its functions.
- [The module and its
  data](https://libmorpheus.humanites.fr/wasm/module-and-data), for WebAssembly.

## License

The package is under the
[AGPL-3.0-or-later](https://github.com/defense-humanites/libmorpheus/blob/main/LICENSE-AGPL-3.0-or-later).
The module that prepares the index also has files under the MPL-2.0, and the
runtime of Emscripten, under the MIT license: see `NOTICE` and `LICENSES/`.

The libmorpheus logos are not covered by this license: all rights are reserved,
as recorded in
[`LicenseRef-libmorpheus-marks`](https://github.com/defense-humanites/libmorpheus/blob/main/LICENSES/LicenseRef-libmorpheus-marks.txt).

<br>

<p align="center"><sub>A project of</sub></p>

<p align="center">
  <a href="https://humanites.fr/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://humanites.fr/logos/logo-horizontal-dark.svg">
      <img src="https://humanites.fr/logos/logo-horizontal-light.svg" alt="Association pour la défense des humanités" width="184">
    </picture>
  </a>
</p>
