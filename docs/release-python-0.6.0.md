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

- Tag: `python-v0.6.0`, created by the maintainer on 2026-12-19 on
  `b4e03f4c32444909bf30a30a3f4145740966e1e1`, the merge of this decision,
  together with `node-v0.6.0`.
- Tagged Linux CI: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50545622380),
  with Python 3.11, 3.14 and 3.15.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50545622363).
  `libmorpheus` 0.6.0 is on PyPI.

  | File | SHA-256 |
  | --- | --- |
  | `libmorpheus-0.6.0-py3-none-any.whl` | `a0c0d84f559e202bcc4c6d5e0291a2c6b664afd59a70fc6bb4d6a62085746cbd` |
  | `libmorpheus-0.6.0.tar.gz` | `5c1a717b11fa12e254f3d6227c570a331f40212ee847621b9a12cd68585355d6` |
- GitHub release: [`python-v0.6.0`](https://github.com/defense-humanites/libmorpheus/releases/tag/python-v0.6.0),
  published at 22:15 UTC with the two distributions PyPI serves and
  `SHA256SUMS`.
- Published PyPI smoke test: [passed](https://github.com/defense-humanites/libmorpheus/actions/runs/50546667307).
- Check from PyPI under CPython 3.13: the wheel installed in an empty
  environment reports binding 0.6.0 and native 0.8.0, and
  `libmorpheus-native` acquires the `v0.8.0` archive. Over the corrected data,
  prepared from local archives of the pinned revisions:
  - `lo/gos?`, *nostra?* and `"*)axilleu/s` have their analyses, EVACVATVR
    gives *evacuo*, and λίθου gives λίθος alone with `Option.QUICK`;
  - Ἀπόλλων, *obsidis*, *itur* and *entis* are read, and ἐξέδειρε is
    `e)kde/rw`;
  - `libmorpheus-data` accepts the index `25ec6c82…`.
