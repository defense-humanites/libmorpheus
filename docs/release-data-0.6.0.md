<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Data acquisition package 0.6.0 release decision

`@libmorpheus/data` 0.6.0 supersedes 0.5.0. It corrects more errors in the Greek
and the Latin data, and prepares new generation indexes for both. Its `runtime`
subset is lighter. The package still contains no linguistic data. This document
records the contract, and its last section the publication.

## Release record

- Package version: **0.6.0**
- Datasets: the pinned revisions are unchanged from 0.5.0.
  - Alpheios Greek at `4632415fe93c85e9fdca47a0c5a13f31385f0023`, with the
    corrections `undeclared-classes`, `compound-verbs`, `mislabeled-records`, and,
    new, `unread-entries`, `lost-labels`, `wrong-headwords`, and
    `future-perfect-participles`.
  - Perseids Greek and Latin at `ab6898ffed335fc6169fa02c9940657a9b5a78e0`, with the
    seven Latin corrections of 0.5.0, and, new, `latin-unread-entries` and
    `latin-lost-labels`.
- Greek generation index: **changed**, from `b3e0f813…` to
  `daaeecf5eddb7dd09812db54d0e740c1ddd639ebed75fa8a8f72e2933edca18d`.
- Latin generation index: **changed**, from `a90c1f6f…` to
  `d3c6a63f932c2a508e1f159f73b3e0f3fb9b95f2b8c04debc5af6c901714b4ec`.

## Why a new version

[analysis-data-corrections.md](analysis-data-corrections.md) gives the evidence of
each correction. A correction only establishes what the sources themselves say.

**Greek**

- Entries that analysis never found (#276, #277, #278, #281): ἀλάλυγξ, ἀγλαόπαις,
  Βεθήλ, the plural of Χόες, the singular of Ἀκτορίων. 36 lemmas have an analysis and a
  paradigm for the first time.
- Labels that the source gives and the entries lacked (#280, #282): genders, dialects,
  persons. λιπεῖν is no longer a form of λιπάω, but only of λείπω.
- Headwords without their breathing (#291): ἰσόδομος, Ἱεραπολίτης.
- The active participles of the future perfect were indicatives (#303): ἑστήξουσα.

**Latin**

- Entries that analysis never found (#277, #278): 57 names in *-as* (*Antagoras*),
  *Adiatorix*, *progener*, *licenter*. *Herbesus* was read under *Hegeas*.
- Labels (#280): *lis* is feminine, *compos* has its three genders.
- *revertit* is read under *reverto*, and no longer *revorto* (#275).

**Generation.** The same records are corrected in both indexes. 39 Greek lemmas and four
Latin ones now have their singular, such as Σάτυρος, Καῖσαρ, and *Cyclops* (#286).
Three doubtful Greek patches are withdrawn: `dein-` under δινεύω, `melitt-` under
μελιτόομαι, `sten-` under στείνω (#304).

**The `runtime` subset** leaves out six files that the runtime never opens (#283), of which
`Greek/stemsrc/lemlist` is the only large one. The Greek files of Alpheios take 399 KB
less, about 120 KB once compressed.

**Effect**, against data 0.5.0, with native 0.10.0:

| | Greek treebanks | Latin treebanks | Six Latin corpora |
| --- | ---: | ---: | ---: |
| Words | 1,228,287 | 272,029 | 958,229 |
| change | 1,713 | 184 | 315 |
| gain their first analysis | 2 | 1 | 3 |
| lose every analysis | 3 | 0 | 0 |
| gain the lemma of the annotators | 1 | 4 | 6 |
| lose it | 5 | 3 | 46 |

The three words that lose every analysis are written without a breathing, or with a
misplaced one, in their editions (`*iapetou=`). The Latin words that lose the lemma of
the annotators are all forms of *reverto*, which these call *revorto*. In Greek, they are
two of the three words above, and three λιπεῖν under λιπάω.

The version is a minor one: without an option, the files written change, and so do some
analyses and some paradigms.

## Compatibility

- The corrected data and the indexes work with the native library 0.10.0 and the
  WebAssembly binding 0.7.1, already published. No engine has to be updated.
- The data prepared by earlier versions stay valid. To get the corrections, acquire the
  data again, with `--with-gener` for generation. Keep the data and the index of one
  version together: they are corrected in the same way.
- An application that stores lemma names must look some of them up again. *revorto* is now
  *reverto*. 37 Greek names without their breathing, or with a misplaced one or a stray
  sign, are corrected or taken out: `iso/domos` is now `i)so/domos`, and `*euripi/dhs` gives
  way to `*eu)ripi/dhs`. Generation no longer knows the former Greek names. Nor does it know
  `Arista.rete`, `L.junius`, and `Sex.aurelius` in Latin.
- A program that reads `stemsrc/lemlist` itself must ask for the `full` subset.
- The Node.js binding pins this package exactly, and picks it up in its next release.
  The Python package has its own implementation, with the same corrections, in its next
  release. Until then, `libmorpheus-data --gener-index` of Python 0.8.0 refuses the new
  indexes, whose digests it does not know.

## Qualification and publication

As for 0.5.0, `data-release.yml` does the following:

1. It waits for the tagged Linux CI and repeats the package checks.
2. It acquires a dataset with the command installed from the `npm pack`
   tarball.
3. It publishes to npm through OIDC with provenance, and to JSR.
4. It attaches the tarball and its digest to a pre-release, created from
   `docs/release-notes/data-v0.6.0.md`.

## Publication record

- Tag: `data-v0.6.0`, created by the maintainer on 2026-12-25 on
  `5e16821149065bb4b2cf040fc71e0f131c87862f`, the merge of #313.
- Tagged Linux CI: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51821231964).
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51821232001).
  - The package checks passed, and the command installed from the tarball
    acquired a dataset.
  - npm accepted the version, with tarball integrity
    `sha512-fdMYstg1RHzMdJg80lgISt5dzlOTlVXXiagDll9AM93SnldvwLDl0eNqarnCgovLwsjB98ykdYwjypXqYwB4qw==`.
  - JSR shows the version as its latest.
  - The [`data-v0.6.0` pre-release](https://github.com/defense-humanites/libmorpheus/releases/tag/data-v0.6.0)
    carries `libmorpheus-data-0.6.0.tgz` and `SHA256SUMS`. The tarball's
    SHA-256 is
    `ccf09418b579f077b23bcb2a1e7ee9f3938fd0c468eca892edee2aa677074887`, and
    npm serves the same file.
- npm check, with downloads: the command of `@libmorpheus/data@0.6.0` installed
  from npm acquired both datasets with `--subset runtime --with-gener`. The two
  indexes have the digests given above, and the files are those with which the
  effect was measured. The library of the `v0.10.0` archive analyzes and
  generates with them.
- JSR end-to-end check (with Deno): to be done by the maintainer, and recorded
  here.
