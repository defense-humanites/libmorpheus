<br>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/libmorpheus-logo-sombre.svg">
    <img src="docs/assets/libmorpheus-logo-clair.svg" alt="libmorpheus" width="484">
  </picture>
</p>

<p align="center">
  <b>A modernization of the Morpheus morphological analyzer for Ancient Greek
  and Latin, as a thread-safe library for C, Python, Node.js, and WebAssembly.</b>
</p>

<p align="center">
  <a href="https://github.com/defense-humanites/libmorpheus/releases"><img src="https://img.shields.io/github/v/release/defense-humanites/libmorpheus" alt="Release"></a>
  <a href="https://github.com/defense-humanites/libmorpheus/actions/workflows/test.yml"><img src="https://github.com/defense-humanites/libmorpheus/actions/workflows/test.yml/badge.svg" alt="CI"></a>
  <a href="#license"><img src="https://img.shields.io/badge/license-MPL--2.0%20and%20AGPL--3.0--or--later-blue.svg" alt="License: MPL-2.0 and AGPL-3.0-or-later"></a>
</p>

<p align="center">
  <a href="https://libmorpheus.humanites.fr/"><b>Documentation</b></a>
</p>

<br>

`libmorpheus` finds the lemma and the grammar of a Greek or Latin word. It is
[Morpheus](https://github.com/PerseusDL/morpheus), the analyzer that Gregory
Crane developed for the Perseus Project, made into a thread-safe library:

- **Analysis**, for Ancient Greek and Latin: from a form as a text writes it to
  its lemmas, with the stem, the ending, and the morphology of each reading.
- **Generation**, for Ancient Greek and Latin: from a lemma to the forms that
  the analyzer accepts for it. It is experimental, and not a reference paradigm.
- **Scansion**, for Ancient Greek and Latin: the quantity of each vowel and the
  weight of each syllable, and the meter of hexameters, pentameters and iambic
  trimeters. It is experimental; [how it works](docs/scansion.md).

The historical C programs kept their state in global variables, and printed
their results. The library keeps their engine and their linguistic rules, behind
a small C interface with a stable ABI: each context has its own state, so that
an application analyzes in parallel, with one context for each thread.

## Distributions

| Distribution | Install | Documentation |
| --- | --- | --- |
| Python 3.11+ | `pip install libmorpheus` | [The Python package](https://libmorpheus.humanites.fr/packages/python) |
| Node.js 20+ | `npm install @libmorpheus/node` | [The Node.js package](https://libmorpheus.humanites.fr/packages/node) |
| Browsers, Deno, Bun, edge runtimes | `npm install @libmorpheus/wasm` | [WebAssembly](https://libmorpheus.humanites.fr/wasm/module-and-data) |
| C | [Release archives](https://github.com/defense-humanites/libmorpheus/releases) for Linux x86-64, Linux aarch64, and macOS arm64 | [Install and link](https://libmorpheus.humanites.fr/c/install-and-link) |

No distribution contains linguistic data: a command acquires a stem library, the
stems and endings of a language, from its publisher. [Stem
data](https://libmorpheus.humanites.fr/guide/stem-data) presents them.

## Examples

In Python, with `greek` and `latin` open on their stem libraries. Greek is
written in [Beta Code](https://libmorpheus.humanites.fr/guide/greek-text).

**Analysis**: the lemma and the grammar of ἔλυσα.

```python
for analysis in greek.analyze("e)/lusa"):
    print(analysis.lemma, analysis.tense, analysis.mood)
# → lu/w aorist indicative
```

**Generation**: the plural of *rosa*. `_` marks a long vowel, and `^` a short
one.

```python
from libmorpheus import GenerationOptions, Number

for form in latin.generate("rosa", GenerationOptions(number=Number.PLURAL)):
    print(form.surface, *form.grammatical_cases)
# → ro^si_s ablative
# → ro^sa_s accusative
# → ro^si_s dative
# → ro^sa_rum genitive
# → ro^sae nominative vocative
```

**Scansion**: the first verse of the *Aeneid*. `-` is a heavy syllable, `u` a
light one, and `x` the last of the verse.

```python
from libmorpheus import Meter, ScansionOptions

verse = "Arma virumque cano, Troiae qui primus ab oris"
scansions = latin.scan(verse, ScansionOptions(meter=Meter.HEXAMETER))
print(scansions[0].pattern)  # the likeliest
# → -uu-uu-----uu-x
```

[Getting started](https://libmorpheus.humanites.fr/guide/getting-started) gives
a whole program, in Python, JavaScript, and C. Generation needs [an
index](https://libmorpheus.humanites.fr/guide/generation#the-index), which is
prepared with the data.

## Documentation

- [The documentation site](https://libmorpheus.humanites.fr/), for all the
  languages: the guides, recipes to [lemmatize a
  text](https://libmorpheus.humanites.fr/guide/recipes/lemmatize-a-text) and to
  [search it by
  lemma](https://libmorpheus.humanites.fr/guide/recipes/search-by-lemma), the [C
  library](https://libmorpheus.humanites.fr/c/install-and-link), and the
  reference.
- In this repository, the contracts and the evidence behind them: the [public C
  API](docs/public-api.md), the [data and their pinned
  revisions](docs/runtime-data.md), the [benchmarks](docs/benchmarks.md), and
  the [changelog](CHANGELOG.md).

## Performance

The figures below come from the release benchmark
([`bench/compare.mjs`](docs/benchmarks.md)), run on the same 12-core Apple
Silicon host for every release with the pinned Alpheios stem library. Analysis
times cover the 24 Greek words of the test corpus. They give orders of
magnitude, not guarantees: the reports are retained in
[`bench/release-evidence/`](bench/release-evidence/).

**Since the first release.** Analysis time per word, warm:

| | 0.1.0 (August 2026) | 0.4.6 (November 2026) |
| --- | ---: | ---: |
| `cruncher`, one process | 668 µs | 202 µs |
| Library, one context | 662 µs | 215 µs |
| Library, four contexts in parallel | 284 µs | 88 µs |

Four contexts thus analyze about 11,000 words per second, where a single
`cruncher` process of the first release analyzed 1,500. Most of the gain comes
from 0.4.6, which removed thread-local reads and repeated file opening from the
search for candidate stems ([release notes](docs/release-0.4.6.md)).

[Performance](https://libmorpheus.humanites.fr/guide/performance) gives the
speed of each distribution.

## Build from source

Building requires CMake 3.25 or newer, Ninja and a C17 compiler. Clone
recursively, then configure, build and test the development preset:

```sh
git clone --recurse-submodules \
  https://github.com/defense-humanites/libmorpheus.git
cd libmorpheus
cmake --preset dev
cmake --build --preset dev
ctest --preset dev
```

[Building from source](docs/building.md) covers the other presets, the
preparation and rebuilding of the stem libraries, the Alpine container image,
the bindings, and the test suites.

## Releases and platform support

Each distribution is versioned independently. Native `v<version>` tags provide
data-free archives and SHA-256 files for the platforms listed under
[Distributions](#distributions); the bindings and the data package use
`python-v`, `node-v`, `wasm-v` and `data-v` tags, and each binding declares the
native runtime release and ABI it supports. The checksum detects corruption; it
is not a release signature.

See [platform support](docs/portability.md) for the complete qualification
matrix and [release qualification](docs/releasing.md) for the checks required
before a tag. Release changes are recorded in the [changelog](CHANGELOG.md).

## Architecture and provenance

The current implementation derives from the `perseids-tools` fork, the only
baseline known to compile before this modernization. The repository bundles its
Greek and Latin stemlib and pins a newer Alpheios Greek stemlib for additional
testing and validation.

Further documentation:

- [Architecture baseline](docs/architecture.md)
- [C17 port notes](docs/c17-port.md)
- [Source provenance](docs/provenance.md)
- [Historical utility policy](docs/historical-utilities.md)

The inherited Makefiles remain as a compatibility check for `libs` and
`cruncher`, but new consumers should use CMake and the public ABI. Other
historical programs below `src/` are quarantined and excluded from supported
builds.

## License

This is a mixed-license repository:

- inherited engine, bridge, compatibility, and derived internal code remain
  under [MPL-2.0](LICENSE);
- the normalized public API, the bindings, and marked independently written
  support files use [AGPL-3.0-or-later](LICENSE-AGPL-3.0-or-later).

A file's SPDX identifier controls when present; otherwise the root MPL-2.0
license applies. See the [licensing guide](docs/licensing.md) for the precise
file-level boundary and the [license inventory](docs/license-inventory.md) for
its rationale and provenance.

The libmorpheus logos under `docs/assets/` are not covered by these licenses:
all rights are reserved, as recorded in
[`LicenseRef-libmorpheus-marks`](LICENSES/LicenseRef-libmorpheus-marks.txt).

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
