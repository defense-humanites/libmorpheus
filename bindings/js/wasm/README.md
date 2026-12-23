<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

<br>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/defense-humanites/libmorpheus/main/docs/assets/libmorpheus-logo-sombre.svg">
    <img src="https://raw.githubusercontent.com/defense-humanites/libmorpheus/main/docs/assets/libmorpheus-logo-clair.svg" alt="libmorpheus" width="390">
  </picture>
</p>

<p align="center">
  <b>A WebAssembly package that analyzes Ancient Greek and Latin word forms,
  generates the inflected forms of a lemma, and scans verse.</b><br>
  It modernizes Morpheus, the morphological analyzer of the Perseus Digital Library.
</p>

<p align="center">
  <a href="https://www.npmjs.com/package/@libmorpheus/wasm"><img src="https://img.shields.io/npm/v/@libmorpheus/wasm" alt="npm"></a>
  <a href="https://jsr.io/@libmorpheus/wasm"><img src="https://jsr.io/badges/@libmorpheus/wasm" alt="JSR"></a>
  <a href="https://github.com/defense-humanites/libmorpheus/actions/workflows/wasm.yml"><img src="https://github.com/defense-humanites/libmorpheus/actions/workflows/wasm.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/defense-humanites/libmorpheus/blob/main/LICENSE-AGPL-3.0-or-later"><img src="https://img.shields.io/badge/license-AGPL--3.0--or--later-blue.svg" alt="License: AGPL-3.0-or-later"></a>
</p>

<p align="center">
  <a href="https://libmorpheus.humanites.fr/wasm/module-and-data"><b>Documentation</b></a>
</p>

<br>

`libmorpheus` turns [Morpheus](https://github.com/PerseusDL/morpheus), which
Gregory Crane developed, into a thread-safe library with three operations:

- **Analysis**, for Ancient Greek and Latin: from a form as a text writes it to
  its lemmas, with the stem, the ending, and the morphology of each reading.
- **Generation**, for Ancient Greek and Latin: from a lemma to the forms that
  the analyzer accepts for it. It is experimental, and not a reference paradigm.
- **Scansion**, for Ancient Greek and Latin: the quantity of each vowel and the
  weight of each syllable, and the meter of hexameters, pentameters and iambic
  trimeters. It is [experimental](https://libmorpheus.humanites.fr/guide/scansion?code=wasm).

The compiled module is in the package, behind a small typed facade. It needs no
native library, and runs in browsers, Deno, Bun, edge runtimes, and Node.js.
Calls are synchronous, and return the numeric codes of the C library. On a
server where [`@libmorpheus/node`](https://www.npmjs.com/package/@libmorpheus/node)
has a native library, prefer it: it returns names, and runs outside the main
thread.

## Installation

```sh
npm install @libmorpheus/wasm      # Node.js, Bun, bundlers
deno add jsr:@libmorpheus/wasm     # Deno
npx @libmorpheus/data --dataset alpheios --with-gener --output ./morpheus-data
```

The last command downloads the stems and endings that the analyzer reads, which
the package does not contain. `--with-gener` prepares the index that generation
needs. `alpheios` is for Greek, and `perseids`, with the same option, for Latin.
With Deno, run `deno run -A jsr:@libmorpheus/data`.

## Examples

Greek is written in [Beta
Code](https://libmorpheus.humanites.fr/guide/greek-text?code=wasm): `e)/lusa` is
ἔλυσα. In Node.js, Deno, or Bun:

```js
import {
  createMorpheus,
  MorpheusLanguage,
  MorpheusMeter,
} from "@libmorpheus/wasm";

const morpheus = await createMorpheus();
const greek = morpheus.open({
  stemlib: morpheus.mountDirectory("morpheus-data"),
  language: MorpheusLanguage.Greek,
});

for (const analysis of greek.analyze("e)/lusa")) {
  console.log(analysis.lemma, analysis.tense, analysis.mood);
}
// → lu/w 4 4

// The dual (number 2) of λόγος
for (const form of greek.generate("lo/gos", { number: 2 })) {
  console.log(form.surface);
}
// → lo/goin
// → lo/goii+n
// → lo/gw

// The first verse of the Iliad: the likeliest scansion comes first
const verse = String.raw`mh=nin a)/eide qea\ *phlhi+a/dew *)axilh=os`;
const hexameter = { meter: MorpheusMeter.Hexameter };
const [scansion] = greek.scan(verse, hexameter);
console.log(scansion.pattern);
// → -uu-uu---uu-uu-x
```

In the pattern, `-` is a heavy syllable, `u` a light one, and `x` the last of
the verse.

Tense 4 is the aorist, and mood 4 the indicative: [Values and
codes](https://libmorpheus.humanites.fr/reference/values?code=wasm) lists them.
`@libmorpheus/wasm/names` gives the names instead, and the constants for the
filters:

```js
import { MorpheusNumber, nameMorpheusAnalysis } from "@libmorpheus/wasm/names";

const [named] = greek.analyze("e)/lusa").map(nameMorpheusAnalysis);
console.log(named.tense, named.mood);
// → aorist indicative
console.log(greek.generate("lo/gos", { number: MorpheusNumber.Dual }).length);
// → 3
```

## Main functions

| You want to… | Use |
| --- | --- |
| Create an instance of the module | `createMorpheus(options)` |
| Give it the data of a directory | `morpheus.mountDirectory(path)` |
| …held in memory, for a server | `morpheus.writeStemlib(files)` |
| …served to a browser | `morpheus.fetchStemlib(base, files)` |
| Open a stem library, for one language | `morpheus.open({ stemlib, language })` |
| Analyze a form | `context.analyze(form, options)` |
| Generate the forms of a lemma | `context.generate(lemma, options)` |
| Scan a verse, or a text | `context.scan(text, options)` |
| Name the codes of a record | `nameMorpheusAnalysis(analysis)`, from `@libmorpheus/wasm/names` |

## Where it runs

- [Servers](https://libmorpheus.humanites.fr/wasm/servers), with a worker for
  each core.
- [Browsers](https://libmorpheus.humanites.fr/wasm/browsers), with a bundler or
  without one.
- [Cloudflare
  Workers](https://libmorpheus.humanites.fr/wasm/cloudflare-workers), with the
  module of the data.

## Documentation

- [Getting
  started](https://libmorpheus.humanites.fr/guide/getting-started?code=wasm),
  then [Reading an
  analysis](https://libmorpheus.humanites.fr/guide/reading-an-analysis?code=wasm),
  [Greek text and Beta
  Code](https://libmorpheus.humanites.fr/guide/greek-text?code=wasm), and
  [Latin](https://libmorpheus.humanites.fr/guide/latin?code=wasm).
- Recipes: [Lemmatize a
  text](https://libmorpheus.humanites.fr/guide/recipes/lemmatize-a-text?code=wasm)
  and [Search a text by
  lemma](https://libmorpheus.humanites.fr/guide/recipes/search-by-lemma?code=wasm).
- [Generation](https://libmorpheus.humanites.fr/guide/generation?code=wasm): the
  forms of a lemma, and its limits.
- [Scansion](https://libmorpheus.humanites.fr/guide/scansion?code=wasm): the
  syllables of a text, the meter of a verse, and what it cannot do.
- [The module and its
  data](https://libmorpheus.humanites.fr/wasm/module-and-data): the two files,
  and where to put the data.
- [Functions and
  classes](https://libmorpheus.humanites.fr/reference/functions?code=wasm), then
  the rest of the reference: the
  [fields](https://libmorpheus.humanites.fr/reference/fields?code=wasm), the
  [values](https://libmorpheus.humanites.fr/reference/values?code=wasm), and the
  [platforms](https://libmorpheus.humanites.fr/reference/platforms?code=wasm).

Every page of the site is also in Markdown, which
[`llms.txt`](https://libmorpheus.humanites.fr/llms.txt) lists.

To build the module, see [WebAssembly
build](https://github.com/defense-humanites/libmorpheus/blob/main/docs/wasm.md)
and [Building from
source](https://github.com/defense-humanites/libmorpheus/blob/main/docs/building.md#the-bindings).

## License

The package is under the
[AGPL-3.0-or-later](https://github.com/defense-humanites/libmorpheus/blob/main/LICENSE-AGPL-3.0-or-later),
which also covers use over a network. The module also has files under the
MPL-2.0, and the runtime of Emscripten, under the MIT license: the texts are in
`LICENSES/`. The package contains no linguistic data. The datasets stay under
the terms of their publishers: read
[Licensing](https://libmorpheus.humanites.fr/reference/licensing) before you
redistribute them.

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
