<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Python binding 0.6.0 release decision

Version 0.6.0 of the Python binding declares native libmorpheus **0.8.0**
(C ABI 2). It supersedes 0.5.0 for the corrected analyses of that release and
the corrected data. This document records the intended contract and, in its
last section, the publication.

## Why a new version

- **Native 0.8.0** ([release-0.8.0.md](release-0.8.0.md)).
  - A word followed by a question mark has its analyses: `nostra?` and
    `lo/gos?` had none. So has a capitalized Greek word after a quotation mark
    or a bracket.
  - The late and poetic marks of a Greek form are given dialect by dialect:
    χρυσέῃ is epic, and poetic in Ionic.
  - Latin inscription capitals such as EQVITATV and EVACVATVR are read.
  - Under a Turkish locale, which Python applies when the user has it, the
    Latin words with a capital I keep their analyses.
  - `Option.QUICK` leaves out the verbs without augment too, once the form is
    found as another word.
  - Generation raises a `MorpheusError` when a data file cannot be read. It
    could return a part of the paradigm. A relative data path keeps working
    when the process changes directory.
  - `libmorpheus-native` and `libmorpheus-setup` acquire the `v0.8.0`
    archives.
- **The data are corrected**, with the rules of `@libmorpheus/data` 0.4.0, which
  write the same files
  ([analysis-data-corrections.md](analysis-data-corrections.md)).
  `libmorpheus-data` and `libmorpheus-setup` correct the data that they
  download: Ἀπόλλων, *obses* or *itur* had no analysis. `--no-corrections`, or
  `corrections=False`, writes them as published.
- **The generation index** that `libmorpheus-data --gener-index` takes is the new
  one, `25ec6c82…`, which `@libmorpheus/data` 0.4.0 prepares. The former one is
  refused.

The minor version follows the project's rule within 0.x: results change for
callers that give no option.

## Distribution, behavioral and licensing contracts

Unchanged from [0.5.0](release-python-0.5.0.md), except for the corrections
above. It is qualified on Python 3.11, 3.14 and 3.15. The data and the index
already prepared can be kept and read, without the corrections. The corrected
analyses are in the native runtime and in the data, which must both be acquired
again to get them. An application that stores lemma names must know that some
Greek compound verbs change theirs.

## Qualification and publication

As for 0.5.0:

1. Tagged Linux CI runs on the exact commit, with Python 3.11, 3.14 and
   3.15.
2. `python-release.yml` verifies that `v0.8.0` is published, then publishes
   through PyPI trusted publishing.
3. It creates the `python-v0.6.0` GitHub release from
   `docs/release-notes/python-v0.6.0.md` and the distributions PyPI serves.
4. It triggers the published PyPI smoke test.

## Publication record

Pending.
