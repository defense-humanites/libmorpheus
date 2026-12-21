<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Data acquisition package 0.5.0 release decision

`@libmorpheus/data` 0.5.0 supersedes 0.4.0. It prepares the Latin generation
index, corrects three more kinds of error in the Latin data, and prepares a new
Greek generation index, with the preparer built from the engine of native
0.9.0. The package still contains no linguistic data. This document records
the intended contract and, in its last section, the publication.

## Release record

- Package version: **0.5.0**
- Datasets: the pinned revisions are unchanged from 0.4.0.
  - Alpheios Greek at `4632415fe93c85e9fdca47a0c5a13f31385f0023`, with the
    corrections `undeclared-classes`, `compound-verbs`, and `mislabeled-records`.
  - Perseids Greek and Latin at `ab6898ffed335fc6169fa02c9940657a9b5a78e0`, with
    the Latin corrections `latin-classes-without-endings`, `latin-unknown-classes`,
    `latin-mislabeled-records`, `latin-empty-stem`, and, new,
    `latin-ending-tables`, `latin-wrong-records`, and `latin-compound-verbs`.
- Greek generation index: **changed**, from `25ec6c82…` to
  `b3e0f8130a0e9a11c46039417a312e9cb4f56a2a4fe612995d57f908a03b7f23`.
- Latin generation index: **new**,
  `a90c1f6f88a50a4711a831b888c10178073328b0fcb422a67ede411f16c8aba1`.

## Why a new version

**Latin generation** (#219). With `--dataset perseids --with-gener`, the command
prepares `Latin/gener.index` from the sources that the archive already holds,
and checks that it obtains the index with which native 0.9.0 was qualified.
`--with-gener` requires Latin among the languages. The receipt,
`MORPHEUS-DATA.json`, names the language of the index (`generation.language`).

**The Latin data are corrected further** (#220). The paradigms of Latin
generation brought these errors to light;
[analysis-data-corrections.md](analysis-data-corrections.md#latin-ending-tables)
gives the evidence of each.

- `latin-ending-tables`: the passive imperatives *amator* and *amantor*,
  *audire* for *audiere*, the supine as an accusative and an ablative, the
  vocatives of *consul*, *manus* and *res*, *audaci*, *acris*, and the gender of
  *acerrima*.
- `latin-wrong-records`: *ferrem* is a subjunctive, *fiebam* an imperfect,
  *animalia* belongs to *animal*, *natus* is the participle of *nascor*;
  *pepulsi* and *ferreretur* are gone.
- `latin-compound-verbs`: the list of compounds is in order and names no nouns.
  *redeunt* is `redeo`, and no longer `re-eo#1`; *senatat* and *divisa* are no
  longer forms of *senator* and *divisor*.

Over six annotated Latin corpora, 388 more words have the lemma that the
annotators chose, and 37 lose it, nearly all by the loss of a wrong reading.
75 words, nearly all medieval spellings such as *alie*, lose their only reading,
the vocative of a neuter that does not exist.

**The Greek generation index changes**, for two reasons. The compounds of ἵημι
(ἀφίημι, συνίημι, καθίημι and 67 others) receive all their forms: the preparer wrote
the stems that only compounds have under a damaged name. And the index marks
the derivation rules that may be another verb's, which native 0.9.0 keeps for
an exhaustive request (#221).

**The preparer modules are rebuilt** from the tree, Greek and Latin. They
prepare the same indexes, byte for byte, as the native tools.

The version is a minor one: without an option, the files written change, and
so do some analyses and some paradigms. The Greek data are written as before.

## Compatibility

- The corrected data work with the native library and the WebAssembly module
  already published. Earlier libraries read the new Greek index, but take the
  rules that it keeps for an exhaustive request for ordinary ones: native 0.8.0
  then gives νομίξω beside νομίσω by default. With native 0.8.0, keep the
  index of `@libmorpheus/data` 0.4.0. Only native 0.9.0 reads the Latin
  index; an earlier library refuses Latin generation whatever the data.
- The data prepared by earlier versions stay valid. To get the corrections and
  the indexes, acquire the data again, with `--with-gener`. An application that
  stores Latin lemma names must know that some compounds change theirs.
- The Node.js binding pins this package exactly, and picks it up in its next
  release (0.7.0). The Python package has its own implementation, with the
  same corrections, in its next release (0.7.0), which installs both indexes
  with `--gener-index`. Python 0.6.0 refuses the new indexes, whose digests it
  does not know.

## Qualification and publication

As for 0.4.0, `data-release.yml` does the following:

1. It waits for the tagged Linux CI and repeats the package checks.
2. It acquires a dataset with the command installed from the `npm pack`
   tarball.
3. It publishes to npm through OIDC with provenance, and to JSR.
4. It attaches the tarball and its digest to a pre-release, created from
   `docs/release-notes/data-v0.5.0.md`.

## Publication record

Pending.
