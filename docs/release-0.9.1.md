<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# libmorpheus 0.9.1

This native release corrects 0.9.0. A short Latin word can no longer keep the
analyzer busy for minutes, and the Linux x86-64 package runs again on
processors without AVX2. The analyses of real words do not change. It is the
release WebAssembly binding 0.6.1 is compiled from and declares
([release-wasm-0.6.1.md](release-wasm-0.6.1.md)).

## Why a new version

- **The search of Latin spellings has a limit** (#249). Analysis reads a Latin
  word again with *i* for *j*, *u* for *v*, another assimilation of its preverb,
  or without an enclitic, and each of these changes multiplied the others: 28
  bytes took 3 seconds, and 59 several minutes. The analyzer now tries 1,000
  spellings of a word at most. A word that reaches the limit keeps the analyses
  found so far, usually none, with the status `MORPHEUS_OK`.
- **The Linux x86-64 package runs on every x86-64 processor** (#242, #244).
  From 0.4.4 to 0.9.0, its compiler targeted x86-64-v3 unless told otherwise.
  The release is now refused if a file needs more than the baseline.
- **Two overflows and a leak** (#249) that only damaged data, or a lexicon of
  one's own, could reach: a field of 80 bytes or more in an index of stems, and a
  record whose key no table knows.
- **Faults that looked like successes** (#249). `cruncher` returns 1 when its
  output cannot be written, and `morpheus_compat_analyze()` returns
  `MORPHEUS_NO_MEMORY` when memory fails at the very end. `cruncher -P -e` gives a
  word without inflection no longer the features of the word before it.

The version is a patch: no function, option or default changes.

## Results and compatibility

A library built from this tree was compared with one of 0.9.0, by the same
compiler and over the same data:

| | Compared | Differences |
| --- | ---: | ---: |
| Greek forms of the treebanks, `cruncher` | 63,492 | 0 |
| Latin forms of the treebanks, `cruncher` | 27,409 | 0 |
| Records generated from 14,610 Greek lemmas | 6,005,563 | 0 |
| Records generated from 12,860 Latin lemmas | 1,457,774 | 0 |

The options of `cruncher` were `-S`, `-n`, `-V` and `-d`. With `-P -e`, the words
without inflection change, by the correction above.

The Latin forms were also written in capitals, with *u* and *v* exchanged, and
with *que* or *cumque* added. None of those that have an analysis needs more than
about a hundred spellings. The slowest word found takes 0.7 s. A text of 4,096
bytes made of such words, scanned without a meter, still takes about half a
minute: a public service must limit the texts that it accepts.

**ABI.** The C ABI stays **2** and the SONAME **1**. The header declares the same
functions, types and constants. A program cannot tell a word that reached the
limit from an unknown one.

**Bindings.** The native archives contain no stemlib data. The Node.js and
Python bindings keep declaring native 0.9.0 until their next releases, 0.7.1,
which carry the SHA-256 of the archives of this release: they can be written only
once it is published ([releasing.md](releasing.md#6-publish-and-verify)).
`@libmorpheus/data` 0.5.0 stays current: its preparer, built again from this
tree, prepares the same Greek index.

## Known limits

Those of [0.9.0](release-0.9.0.md#known-limits).

## Release record

- Project version: **0.9.1**
- C ABI: **2**
- SONAME major: **1**
- Previous release tag: `v0.9.0`
- Benchmark evidence: **pending**
- Pre-release platform qualification: pending
- Tagged Linux CI: pending
- Tagged platform run and release publication: pending
