<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Data acquisition package 0.7.0 release decision

`@libmorpheus/data` 0.7.0 supersedes 0.6.0. It gives Greek analysis the flags that only native
0.11.0 can read rightly, names *comedo*, and corrects the quantity of three Latin nouns. The
package still contains no linguistic data. This document records the contract, and its last
section the publication.

## Release record

- Package version: **0.7.0**
- Engine: the Greek data of `alpheios` need native libmorpheus **0.11.0**, or `@libmorpheus/wasm` **0.8.0**
  ([compatibility](#compatibility)).
- Datasets: the pinned revisions are unchanged from 0.6.0.
  - Alpheios Greek at `4632415fe93c85e9fdca47a0c5a13f31385f0023`, with the
    corrections of 0.6.0; `lost-labels` has 57 more entries.
  - Perseids Greek and Latin at `ab6898ffed335fc6169fa02c9940657a9b5a78e0`, with the
    Latin corrections of 0.6.0, of which `latin-compound-verbs` has one more line and the number
    of three others, and, new, `latin-short-cases`.
- Greek generation index: **unchanged**,
  `daaeecf5eddb7dd09812db54d0e740c1ddd639ebed75fa8a8f72e2933edca18d`.
- Latin generation index: **changed**, from `d3c6a63f…` to
  `6fa62f92d39c96eae98e80e1470f42984250133800bb8309bc1ed342177fb342`.

## Why a new version

[analysis-data-corrections.md](analysis-data-corrections.md) gives the evidence of
each correction.

- **Greek flags** (#289). 57 entries have `apocope`, `dissimilation`, or
  `unaspirated-preverb`, as in generation: κάδ, ἀμβολή, τριχός. Data 0.6.0 left them out, because
  the engines of that time also gave them to other words.
- ***comedo*** (#295). Native 0.11.0 finds *comedit*, but named it `con-edo#1`. It is
  `comedo`, in analysis and in generation, which had nothing under this name. *exedo*, *ambedo*,
  and *interfundo* have their name on all their forms.
- ***abies*, *aries*, *paries*** (#327). Their *e* is long in the nominative alone: *abiĕtis*.
  *aries* is masculine; it gains *arietium*, and loses the Greek accusative *arieta*.

**Effect**, against data 0.6.0, with native 0.11.0:

| | Greek treebanks | Latin treebanks | Six Latin corpora |
| --- | ---: | ---: | ---: |
| Words | 1,228,287 | 272,029 | 958,229 |
| change, in any field | 204 | 63 | not counted |
| change a lemma | 0 | 32 | 121 |
| gain or lose every analysis | 0 | 0 | 0 |
| gain the lemma of the annotators | 0 | 25 | 0 |
| lose it | 0 | 0 | 0 |

The Greek words change by the three flags alone, without an option. When a request for analysis
includes Homeric forms, a reading with `apocope` that names no dialect is now `homeric`: 104 words. In the six corpora, *comedo* gains nothing, for
the tool that compares them already took `con-edo#1` for it.

The version is a minor one: without an option, the files written change, and so do some
analyses and some paradigms.

## Compatibility

- **The Greek data of `alpheios` need native 0.11.0, or `@libmorpheus/wasm` 0.8.0.** The Node.js and
  Python bindings declare this native version from 0.9.0. Earlier engines read them,
  without losing an analysis, but give some words a flag that belongs to another entry: with
  0.10.0, 12 forms of the Greek corpora, 51 words in all. τρίχα, "in three", has the
  `dissimilation` of θρίξ, and κάρ the `apocope` of κατά. With an earlier engine, keep data
  0.6.0 for Greek. The Greek data of `perseids` are not corrected, and do not change.
- The Latin data work with native 0.10.0 and `@libmorpheus/wasm` 0.7.1. These do not read
  *comedit* at all.
- The data prepared by earlier versions stay valid. To get the corrections, acquire the
  data again, with `--with-gener` for generation. Keep the Latin data and the index of one
  version together.
- An application that stores `con-edo#1`, `ex-edo#1`, `amb-edo#1`, or `inter-fundo#1` must look these
  lemmas up again: generation no longer knows these names. Nor does it know `exedo#1`, `ambedo#1`,
  and `interfundo#1`, which it alone gave: ask for the name without a number.
- The Node.js binding pins this package exactly, and picks it up in its next release.
  The Python package has its own implementation, with the same corrections, in its next
  release. Until then, `libmorpheus-data --gener-index` of Python 0.9.0 refuses the new
  Latin index, whose digest it does not know: prepare it with `npx @libmorpheus/data@0.6.0`. The
  Greek one is the same.

## Qualification and publication

As for 0.6.0, `data-release.yml` does the following:

1. It waits for the tagged Linux CI and repeats the package checks.
2. It acquires a dataset with the command installed from the `npm pack`
   tarball.
3. It publishes to npm through OIDC with provenance, and to JSR.
4. It attaches the tarball and its digest to a pre-release, created from
   `docs/release-notes/data-v0.7.0.md`.

## Publication record

- Tag: `data-v0.7.0`, created by the maintainer on 2026-12-27 on
  `d5f7233dde95715b77fc7a618fa27e14daf42b75`, the merge of #337.
- Tagged Linux CI: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/52094790893).
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/52094790668).
  - npm accepted the version, with tarball integrity
    `sha512-9UaWm0Ng4wwZ9+mS0dXeF5N2pcKVG0bWbhKe7E1a+KVZmXBelpbQl2gNOpTWraunCibto+bP5oSIdXz27JVEAg==`.
  - The [`data-v0.7.0` pre-release](https://github.com/defense-humanites/libmorpheus/releases/tag/data-v0.7.0)
    carries `libmorpheus-data-0.7.0.tgz` and `SHA256SUMS`. The tarball's
    SHA-256 is
    `96d0bd755f05859b56176bef8e1c4cc98ecf86f5f0edafcc8bc606b44f164736`, and
    npm serves the same file.
- npm check, with downloads: the command of `@libmorpheus/data@0.7.0` installed
  from npm acquired both datasets with `--subset runtime --with-gener`. The two
  indexes have the digests given above, and the files are those with which the
  effect was measured.
- The step that publishes to JSR succeeded in the same workflow. On
  2026-12-27, the maintainer reported that `@libmorpheus/data@0.7.0`, as JSR
  serves it, works.
