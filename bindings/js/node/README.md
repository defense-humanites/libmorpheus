<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

<br>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/defense-humanites/libmorpheus/main/docs/assets/libmorpheus-logo-sombre.svg">
    <img src="https://raw.githubusercontent.com/defense-humanites/libmorpheus/main/docs/assets/libmorpheus-logo-clair.svg" alt="libmorpheus" width="390">
  </picture>
</p>

<p align="center">
  <b>A Node.js package that analyzes the morphology of Ancient Greek and Latin,
  with libmorpheus, a modernization of the Morpheus analyzer.</b>
</p>

<p align="center">
  <a href="https://www.npmjs.com/package/@libmorpheus/node"><img src="https://img.shields.io/npm/v/@libmorpheus/node" alt="npm"></a>
  <a href="https://github.com/defense-humanites/libmorpheus/actions/workflows/test.yml"><img src="https://github.com/defense-humanites/libmorpheus/actions/workflows/test.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/defense-humanites/libmorpheus/blob/main/LICENSE-AGPL-3.0-or-later"><img src="https://img.shields.io/badge/license-AGPL--3.0--or--later-blue.svg" alt="License: AGPL-3.0-or-later"></a>
</p>

<p align="center">
  <a href="https://libmorpheus.humanites.fr/guide/getting-started?code=node"><b>Documentation</b></a>
</p>

<br>

`@libmorpheus/node` finds the lemma and the grammar of a Greek or Latin word. It
is [Morpheus](https://github.com/PerseusDL/morpheus), the analyzer that Gregory
Crane developed for the Perseus Project, made into a thread-safe library:

- **Analysis**, for Ancient Greek and Latin: from a form as a text writes it to
  its lemmas, with the stem, the ending, and the morphology of each reading.
- **Generation**, for Ancient Greek and Latin: from a lemma to the forms that
  the analyzer accepts for it. It is experimental, and not a reference paradigm.
- **Scansion**, for Ancient Greek and Latin: the quantity of each vowel and the
  weight of each syllable, and the meter of hexameters, pentameters and iambic
  trimeters. It is [experimental](https://libmorpheus.humanites.fr/guide/scansion?code=node).

The package is a typed binding of the native library. Calls return promises, and
run outside the main thread. In browsers, Deno, Bun, and edge runtimes, or where
the native library is not published, use
[`@libmorpheus/wasm`](https://www.npmjs.com/package/@libmorpheus/wasm).

## Installation

```sh
npm install @libmorpheus/node
npx libmorpheus-setup --dataset alpheios --with-gener
```

The package requires Node.js 20 or later, and is ESM-only. The second command
downloads what it does not contain, the native library and the stems and endings
that it reads, verifies them, and writes them to `morpheus-native` and
`morpheus-data`. `--with-gener` prepares the index that generation needs.

`alpheios` is for Greek. For Latin alone, from version 0.8.0, write `perseids` in
its place, and open `morpheus-data` as Latin. For both languages, acquire the other dataset beside the
first, with its index:

```sh
npx libmorpheus-data --dataset perseids --languages lat --with-gener \
  --output ./latin-data
```

Binding `0.7.1` currently
acquires native runtime `0.9.1`, which is published for Linux (x86-64 and
aarch64, with glibc) and macOS on Apple Silicon.

## Examples

Greek is written in [Beta
Code](https://libmorpheus.humanites.fr/guide/greek-text?code=node): `e)/lusa` is
ἔλυσα.

```js
import {
  MorpheusLanguage,
  MorpheusLibrary,
  MorpheusMeter,
  MorpheusNumber,
} from "@libmorpheus/node";
import { nativeLibraryPath } from "@libmorpheus/node/native";

const library = new MorpheusLibrary(nativeLibraryPath("morpheus-native"));
const greek = library.createContext("morpheus-data", MorpheusLanguage.Greek);

for (const analysis of await greek.analyze("e)/lusa")) {
  console.log(analysis.lemma, analysis.tense, analysis.mood);
}
// → lu/w aorist indicative

// The dual of λόγος
const dual = { number: MorpheusNumber.Dual };
for (const form of await greek.generate("lo/gos", dual)) {
  console.log(form.surface, ...form.grammaticalCases);
}
// → lo/goin dative genitive
// → lo/goii+n dative genitive
// → lo/gw accusative nominative vocative

// The first verse of the Iliad: the likeliest scansion comes first
const verse = String.raw`mh=nin a)/eide qea\ *phlhi+a/dew *)axilh=os`;
const hexameter = { meter: MorpheusMeter.Hexameter };
const [scansion] = await greek.scan(verse, hexameter);
console.log(scansion.pattern);
// → -uu-uu---uu-uu-x

await greek.close();
library.close();
```

In the pattern, `-` is a heavy syllable, `u` a light one, and `x` the last of
the verse.

## Main functions

| You want to… | Use |
| --- | --- |
| Open a stem library, for one language | `library.createContext(path, language)` |
| Analyze a form | `context.analyze(form, options)` |
| Generate the forms of a lemma | `context.generate(lemma, options)` |
| Scan a verse, or a text, from libmorpheus 0.9.0 | `context.scan(text, options)` |
| Get the numeric codes of the C library | `context.analyzeRaw()`, `context.generateRaw()` |
| Acquire the native library and a dataset | `npx libmorpheus-setup`, or `@libmorpheus/node/setup` |
| …one of them alone | `npx libmorpheus-native`, `npx libmorpheus-data` |

## Documentation

- [Getting
  started](https://libmorpheus.humanites.fr/guide/getting-started?code=node),
  then [Reading an
  analysis](https://libmorpheus.humanites.fr/guide/reading-an-analysis?code=node),
  [Greek text and Beta
  Code](https://libmorpheus.humanites.fr/guide/greek-text?code=node), and
  [Latin](https://libmorpheus.humanites.fr/guide/latin?code=node).
- Recipes: [Lemmatize a
  text](https://libmorpheus.humanites.fr/guide/recipes/lemmatize-a-text?code=node)
  and [Search a text by
  lemma](https://libmorpheus.humanites.fr/guide/recipes/search-by-lemma?code=node).
- [Generation](https://libmorpheus.humanites.fr/guide/generation?code=node): the
  forms of a lemma, and its limits.
- [Scansion](https://libmorpheus.humanites.fr/guide/scansion?code=node): the
  syllables of a text, the meter of a verse, and what it cannot do.
- [The Node.js package](https://libmorpheus.humanites.fr/packages/node): its
  commands, modules, and threads.
- [Functions and
  classes](https://libmorpheus.humanites.fr/reference/functions?code=node), then
  the rest of the reference: the
  [fields](https://libmorpheus.humanites.fr/reference/fields?code=node), the
  [values](https://libmorpheus.humanites.fr/reference/values?code=node), and the
  [platforms](https://libmorpheus.humanites.fr/reference/platforms?code=node).

Every page of the site is also in Markdown, which
[`llms.txt`](https://libmorpheus.humanites.fr/llms.txt) lists.

To build the addon, or to work on this package, see [Building from
source](https://github.com/defense-humanites/libmorpheus/blob/main/docs/building.md#the-bindings).

## License

The package is under the
[AGPL-3.0-or-later](https://github.com/defense-humanites/libmorpheus/blob/main/LICENSE-AGPL-3.0-or-later),
which also covers use over a network. The native library, which it acquires
separately, also has files under the MPL-2.0. The package contains no linguistic
data. The datasets stay under the terms of their publishers: read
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
