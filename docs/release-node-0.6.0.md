<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Node.js binding 0.6.0 release decision

Version 0.6.0 of the Node.js binding declares native libmorpheus **0.8.0**
(C ABI 2) and pins `@libmorpheus/data` **0.4.0**. It supersedes 0.5.0 for the
corrected analyses of 0.8.0 and the corrected data. This document records the
intended contract and, in its last section, the publication.

## Why a new version

- **Native 0.8.0** ([release-0.8.0.md](release-0.8.0.md)).
  - A word followed by a question mark has its analyses: `nostra?` and
    `lo/gos?` had none. So has a capitalized Greek word after a quotation mark
    or a bracket.
  - The late and poetic marks of a Greek form are given dialect by dialect:
    χρυσέῃ is epic, and poetic in Ionic.
  - Latin inscription capitals such as EQVITATV and EVACVATVR are read.
  - `MorpheusOption.Quick` leaves out the verbs without augment too, once the
    form is found as another word.
  - Generation fails, with a `MorpheusError`, when a data file cannot be read.
    It could return a part of the paradigm. A relative data path keeps working
    when the process changes directory.
  - `libmorpheus-native` and `libmorpheus-setup` acquire the `v0.8.0`
    archives.
- **`@libmorpheus/data` 0.4.0** ([release-data-0.4.0.md](release-data-0.4.0.md)).
  `libmorpheus-data` and `libmorpheus-setup` correct the data that they
  download: Ἀπόλλων, *obses* or *itur* had no analysis. `--no-corrections`, or
  `corrections: false`, writes them as published.

The minor version follows the project's rule within 0.x: results change for
callers that give no option.

## Distribution, behavioral and licensing contracts

Unchanged from [0.5.0](release-node-0.5.0.md), except for the corrections
above. The functions do not change. The generation index does, from
`8ba328ca…` to `25ec6c82…`: the data and the index prepared for 0.5.0 can be
kept, without the corrections. The corrected analyses are in the native runtime
and in the data, which must both be acquired again to get them. An application
that stores lemma names must know that some Greek compound verbs change theirs.

## Qualification and publication

The steps are those of 0.5.0:

1. Tagged Linux CI and platform runs pass on the exact commit.
2. `node-release.yml` verifies that `v0.8.0` is published.
3. It publishes the three platform packages before the facade, through
   npm OIDC with provenance.
4. It creates the `node-v0.6.0` GitHub release from
   `docs/release-notes/node-v0.6.0.md` and the tarballs npm serves.
5. It triggers the published npm smoke test.

`v0.8.0` and `data-v0.4.0` must be published first.

## Publication record

Pending.
