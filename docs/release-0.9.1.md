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
- Benchmark evidence: **accepted**
- Pre-release platform qualification: **passed** on the merge of the
  preparation, `4247fc1d`
  ([run 51026397910](https://github.com/defense-humanites/libmorpheus/actions/runs/51026397910):
  macOS arm64, Linux x86-64 and aarch64, Alpine on both)
- Tagged Linux CI: [passed on `189fefcb`](https://github.com/defense-humanites/libmorpheus/actions/runs/51031104715)
- Tagged platform run and release publication: [passed on `189fefcb`](https://github.com/defense-humanites/libmorpheus/actions/runs/51031104644)
- Release: [`v0.9.1`](https://github.com/defense-humanites/libmorpheus/releases/tag/v0.9.1),
  created on 2026-12-22 on `189fefcb0c68679647fea84bd1b6a7201d12bf68`

## Benchmark evidence

The schema 3 report from source revision
`4247fc1d5221b6fc32dfb7a68a8e0faf410aaaa8` (the merge of the release
preparation) uses the pinned Alpheios stemlib revision
`4632415fe93c85e9fdca47a0c5a13f31385f0023` on the controlled Apple Silicon
host, with the tree's Node.js binding, 0.7.0. It is retained as
[`benchmark-0.9.1.json`](../bench/release-evidence/benchmark-0.9.1.json);
its SHA-256 is
`f69dbfd374d1a7fbdda747c8a355cd0a288d2bf343d94d8b5d0fe82cc3b59419`. The
release validator passes with the recorded source revision and compiler, and
the comparison with
[`benchmark-0.9.0.json`](../bench/release-evidence/benchmark-0.9.0.json) has
`complete` scope. The compiler, the system and Node.js (26.15.1) are those of
the baseline.

The result counts equal the baseline's: 740 analyses, 360, 720, 1,440 and 180
records for `lo/gos`, and 58,980, 117,960, 235,920 and 29,490 for `i(/hmi`.

| Row | 0.9.0 (µs) | 0.9.1 (µs) | Change |
| --- | --- | --- | --- |
| `node`, 1 context | 209 | 197 | −6.1 % |
| `node`, 2 contexts | 125 | 124 | −1.0 % |
| `node`, 4 contexts | 82 | 83 | +0.4 % |
| `cruncher-persistent` | 195 | 191 | −2.4 % |
| `cruncher-cold` | 2,734 | 2,739 | +0.2 % |
| maximal generation, warm, 1 / 2 / 4 contexts | 6,143 / 3,203 / 1,735 | 6,104 / 3,128 / 1,716 | −0.6 / −2.3 / −1.1 % |
| small generation, warm, 1 / 2 / 4 contexts | 51 / 30 / 13 | 49 / 28 / 13 | −4.7 / −6.6 / −3.6 % |
| maximal / small generation, cold | 26,934 / 19,833 | 26,864 / 20,029 | −0.3 / +1.0 % |

No row shows a regression, and none is more than 1 % slower. This release changes
nothing that should make the engine faster: the lower figures are the variation
of the measure.

Peak RSS stays within 2.4 %, but for the generation row at four contexts and the
two cold ones, which take 3.7 to 5.0 % more, some 5 to 7 MB. All the rows share one
process, whose peak never goes down: the cold rows start from what the row at four
contexts left. The report gives +171 % for the RSS growth of the cold maximal row,
3.1 MB instead of 1.1; it was 3.0 MB with 0.8.0.

The words of the benchmark are Greek. The limit on the spellings of a Latin word
is not in it.

This report replaces `benchmark-0.9.0.json` as the baseline of the next native
release.

## Publication record

The tag was created by the maintainer on 2026-12-22 on `189fefcb`, the merge of
the accepted benchmark evidence. That commit descends from the measured
revision `4247fc1d` and differs from it only by that evidence, its
documentation, and the checks that read it. Linux CI, the platform run and
[WebAssembly](https://github.com/defense-humanites/libmorpheus/actions/runs/51031104641)
passed at their first attempt.

| Asset | SHA-256 |
|---|---|
| `libmorpheus-0.9.1-Linux-x86_64-glibc.tar.gz` | `80dea579f26f3513b13131a679090267c53f795f35e84fd11de10c355f777a0b` |
| `libmorpheus-0.9.1-Linux-aarch64-glibc.tar.gz` | `25babfd5a1380f9c44529e1e0906911155168be45b28796181cf2a0286f743ec` |
| `libmorpheus-0.9.1-macOS-arm64.tar.gz` | `4ff79a4185cfd38b2d3bc403d84b91fa921be7f69d2720f9923fd58a112e27a3` |
| `benchmark-0.9.1.json` | `f69dbfd374d1a7fbdda747c8a355cd0a288d2bf343d94d8b5d0fe82cc3b59419` |

After publication, the three archives were downloaded and checked against their
sidecars; none holds linguistic data. The Linux x86-64 one was exercised, against
a 0.9.0 library built from `main`:

- `cruncher -S -d` prints the same over 63,492 Greek and 27,409 Latin forms, and
  the library gives the same records for 1,500 Greek and 12,860 Latin lemmas;
- a made-up Latin word of 28 bytes takes 0.02 s;
- `cruncher` returns 1 when its output cannot be written;
- the library, `cruncher` and `scando` hold no instruction above the x86-64
  baseline.

The aarch64 and macOS archives were inspected, not run.

WebAssembly binding 0.6.1 was tagged afterwards on the same commit
([`release-wasm-0.6.1.md`](release-wasm-0.6.1.md)), then Node.js and Python 0.7.1
on `96181d00` ([`release-node-0.7.1.md`](release-node-0.7.1.md),
[`release-python-0.7.1.md`](release-python-0.7.1.md)).
