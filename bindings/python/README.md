<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

<br>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/defense-humanites/libmorpheus/main/docs/assets/libmorpheus-logo-sombre.svg">
    <img src="https://raw.githubusercontent.com/defense-humanites/libmorpheus/main/docs/assets/libmorpheus-logo-clair.svg" alt="libmorpheus" width="390">
  </picture>
</p>

<p align="center">
  <b>A Python package that analyzes Ancient Greek and Latin word forms, generates
  the inflected forms of a lemma, and scans verse.</b><br>
  It modernizes Morpheus, the morphological analyzer of the Perseus Digital Library.
</p>

<p align="center">
  <a href="https://pypi.org/project/libmorpheus/"><img src="https://img.shields.io/pypi/v/libmorpheus" alt="PyPI"></a>
  <a href="https://github.com/defense-humanites/libmorpheus/actions/workflows/test.yml"><img src="https://github.com/defense-humanites/libmorpheus/actions/workflows/test.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/defense-humanites/libmorpheus/blob/main/LICENSE-AGPL-3.0-or-later"><img src="https://img.shields.io/badge/license-AGPL--3.0--or--later-blue.svg" alt="License: AGPL-3.0-or-later"></a>
</p>

<p align="center">
  <a href="https://libmorpheus.humanites.fr/guide/getting-started?code=python"><b>Documentation</b></a>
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
  trimeters. It is [experimental](https://libmorpheus.humanites.fr/guide/scansion?code=python).

The package is a typed binding of the native library, without dependencies:
results are immutable Python objects, and calls release the interpreter's lock,
so that several contexts analyze in parallel.

## Installation

```sh
pip install libmorpheus
libmorpheus-setup --dataset alpheios
```

The package requires Python 3.11 or later. The second command downloads what it
does not contain, the native library and the stems and endings that it reads,
verifies them, and writes them to `morpheus-native` and `morpheus-data`.
`alpheios` is for Greek, and `perseids` for Latin.

Python binding `0.10.0` targets
native runtime `0.11.0`, which is published for Linux (x86-64 and aarch64, with
glibc) and macOS on Apple Silicon. There is none for Windows, where the one for
Linux works in WSL 2. Take Ubuntu 24.04 there: Ubuntu 22.04 has Python 3.10.

## Examples

Greek is written in [Beta
Code](https://libmorpheus.humanites.fr/guide/greek-text?code=python): `e)/lusa`
is ἔλυσα.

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

With [the generation
index](https://libmorpheus.humanites.fr/guide/generation?code=python#the-index),
which `libmorpheus-setup` does not prepare, the dual of λόγος:

```python
from libmorpheus import GenerationOptions, Number

for form in greek.generate("lo/gos", GenerationOptions(number=Number.DUAL)):
    print(form.surface, *form.grammatical_cases)
# → lo/goin dative genitive
# → lo/goii+n dative genitive
# → lo/gw accusative nominative vocative
```

The first verse of the *Iliad*, where `-` is a heavy syllable, `u` a light one,
and `x` the last of the verse:

```python
from libmorpheus import Meter, ScansionOptions

verse = r"mh=nin a)/eide qea\ *phlhi+a/dew *)axilh=os"
scansions = greek.scan(verse, ScansionOptions(meter=Meter.HEXAMETER))
print(scansions[0].pattern)  # the likeliest
# → -uu-uu---uu-uu-x
```

## Main functions

| You want to… | Use |
| --- | --- |
| Open a stem library, for one language | `library.context(path, language)` |
| Analyze a form | `context.analyze(form, options)` |
| Generate the forms of a lemma | `context.generate(lemma, options)` |
| Scan a verse, or a text, from libmorpheus 0.9.0 | `context.scan(text, options)` |
| Get the numeric codes of the C library | `context.analyze_raw()`, `context.generate_raw()` |
| Acquire the native library and a dataset | `libmorpheus-setup`, or `setup_morpheus()` |
| …one of them alone | `libmorpheus-native`, `libmorpheus-data` |

## Documentation

- [Getting
  started](https://libmorpheus.humanites.fr/guide/getting-started?code=python),
  then [Reading an
  analysis](https://libmorpheus.humanites.fr/guide/reading-an-analysis?code=python),
  [Greek text and Beta
  Code](https://libmorpheus.humanites.fr/guide/greek-text?code=python), and
  [Latin](https://libmorpheus.humanites.fr/guide/latin?code=python).
- Recipes: [Lemmatize a
  text](https://libmorpheus.humanites.fr/guide/recipes/lemmatize-a-text?code=python)
  and [Search a text by
  lemma](https://libmorpheus.humanites.fr/guide/recipes/search-by-lemma?code=python).
- [Generation](https://libmorpheus.humanites.fr/guide/generation?code=python):
  the forms of a lemma, and its limits.
- [Scansion](https://libmorpheus.humanites.fr/guide/scansion?code=python): the
  syllables of a text, the meter of a verse, and what it cannot do.
- [The Python package](https://libmorpheus.humanites.fr/packages/python): its
  commands, typing, and threads.
- [Functions and
  classes](https://libmorpheus.humanites.fr/reference/functions?code=python),
  then the rest of the reference: the
  [fields](https://libmorpheus.humanites.fr/reference/fields?code=python), the
  [values](https://libmorpheus.humanites.fr/reference/values?code=python), and
  the
  [platforms](https://libmorpheus.humanites.fr/reference/platforms?code=python).

Every page of the site is also in Markdown, which
[`llms.txt`](https://libmorpheus.humanites.fr/llms.txt) lists.

To build the native library, or to work on this package, see [Building from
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
