<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Data acquisition package 0.4.0 release decision

`@libmorpheus/data` 0.4.0 supersedes 0.3.1. It corrects errors of the
data before it writes them, in Greek and in Latin, and carries the preparer of the
generation index built from the engine of native 0.8.0. The package still
contains no linguistic data. This document records the intended contract and,
in its last section, the publication.

## Release record

- Package version: **0.4.0**
- Datasets: the pinned revisions are unchanged from 0.3.1.
  - Alpheios Greek at `4632415fe93c85e9fdca47a0c5a13f31385f0023`, with the
    corrections `undeclared-classes`, `compound-verbs`, and `mislabeled-records`.
  - Perseids Greek and Latin at `ab6898ffed335fc6169fa02c9940657a9b5a78e0`, with
    the Latin corrections `latin-classes-without-endings`, `latin-unknown-classes`,
    `latin-mislabeled-records`, and `latin-empty-stem`.
- Generation index: **changed**, from `8ba328ca…` to
  `25ec6c82622f9ae36bd73f308068102b7f9a98a9e7693b558872db1578f49f05`.

## Why a new version

**The data are corrected** (#197), from the sources that the downloaded archive
already holds. [analysis-data-corrections.md](analysis-data-corrections.md)
gives the evidence and the effect of each correction.

- Greek, `undeclared-classes`: Ἀπόλλων, Βαραββᾶς and the other nouns of six
  classes had no analysis.
- Greek, `compound-verbs`: the list that names the compound verbs was not in
  order. ἐξέδειρε is now `e)kde/rw`, and no longer `e)k-de/rw`.
- Greek, `mislabeled-records`: six records, such as νεῶν, the Attic genitive
  plural of ναῦς, which was written νεών.
- Latin, `latin-classes-without-endings`: *obses*, *praeses*, *discors* and
  the other words of four classes had no analysis.
- Latin, `latin-unknown-classes`: 53 records name a class that the data do not
  know. *crater*, *onager*, *character* and *paterfamilias* had no analysis.
- Latin, `latin-mislabeled-records`: *itur*, *eatur*, *ibitur* and *iretur* were
  kept for the compounds of *eo*.
- Latin, `latin-empty-stem`: no form of *ens*, *entis* had an analysis.

Over 1,228,287 Greek words, 348 gain their first analysis and 585 the lemma that
the annotators chose, which none loses. 77 lose another lemma: 60 had the name
of a compound verb with a hyphen, and 17 are νεών. Over 272,029 Latin words, 64
gain their first analysis. Over six annotated Latin corpora, 561 do, 455 of them
forms of *ens*, nearly all in Thomas Aquinas, and 604 words gain the lemma that the
annotators chose. No Latin word loses an analysis or that lemma.

**The generation index is corrected** in the same way, for five of the six
Greek records.

`--no-corrections`, or `corrections: false`, writes the data as published.

**The preparer module is rebuilt** from the tree. Its engine resolves
relative paths otherwise (#160), and no longer loops or stops on damaged
preverb tables (#162, #181). It prepares the same index, byte for byte, as the
native tools.

The version is a minor one: without an option, the files written change, and so
do some analyses and some paradigms. The Greek data of Perseids are written as
before.

## Compatibility

- The corrected data work with the native library and the WebAssembly module
  already published, and the data prepared by earlier versions stay valid. To
  get the corrections, acquire the data again, with `--with-gener` for
  generation. An application that stores lemma names must know that some
  compound verbs change theirs.
- The receipt, `MORPHEUS-DATA.json`, keeps its schema and gains the field
  `corrections`: the names of the corrections, and the number and the digest
  of the files that they change or add, or `null`. Cite it with the revision.
- The Node.js binding pins this package exactly, and picks it up in its next
  release (0.6.0). The Python package has its own implementation, with the
  same corrections, in its next release (0.6.0). Python 0.5.0 refuses the new
  index, whose digest it does not know.

## Qualification and publication

As for 0.3.1, `data-release.yml` does the following:

1. It waits for the tagged Linux CI and repeats the package checks.
2. It acquires a dataset with the command installed from the `npm pack`
   tarball.
3. It publishes to npm through OIDC with provenance, and to JSR.
4. It attaches the tarball and its digest to a pre-release, created from
   `docs/release-notes/data-v0.4.0.md`.

## Publication record

- Tag: `data-v0.4.0`, created by the maintainer on 2026-12-19 on
  `bf76e2fa193591975d6e0d9d61b000078168a0e4`, the commit of
  [`v0.8.0`](release-0.8.0.md) and [`wasm-v0.5.0`](release-wasm-0.5.0.md).
- Tagged Linux CI: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50544158394).
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50544158364).
  - The package checks passed, and the command installed from the tarball
    acquired the Perseids Latin runtime subset.
  - npm accepted the version: `latest` is now `0.4.0`, with tarball
    integrity
    `sha512-oew3P0zJ1g2HtY9K5VSQElw2fQsTuuPY+DhDHwuyKN2R+v/rqVtROxtqk2jIudEw9PDYOAJUb7QbcyM/m2S3hw==`.
    npm warned that it removed an invalid `bin` script name. It only writes
    `data.js` for `./data.js`: the command is installed, and runs.
  - JSR accepted the version.
  - The [`data-v0.4.0` pre-release](https://github.com/defense-humanites/libmorpheus/releases/tag/data-v0.4.0)
    carries `libmorpheus-data-0.4.0.tgz` and `SHA256SUMS`. The tarball's
    SHA-256 is
    `3261a7c085a986fe8562b62ba92d8875b4689e7ae2881928ece9681c7c6aed65`, and
    npm serves the same file.
- npm check: the preparer of `@libmorpheus/data@0.4.0` installed from npm, run
  on the pinned sources already present on the machine, gives the index
  `25ec6c82622f9ae36bd73f308068102b7f9a98a9e7693b558872db1578f49f05`. npm
  served the version a few minutes after the publication step.
- End-to-end check with downloads (`npx @libmorpheus/data@0.4.0 --dataset
  alpheios --with-gener`, then from JSR with Deno): to be done by the
  maintainer, and recorded here.
