<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Python binding 0.10.0 release decision

Version 0.10.0 of the Python binding prepares the data of `@libmorpheus/data` **0.7.0**, and
declares native libmorpheus **0.11.0** (C ABI 2), as 0.9.0. It supersedes 0.9.0 for that
native release. This document records the intended contract and, in its last section, the
publication.

## Why a new version

- **The data of `@libmorpheus/data` 0.7.0** ([release-data-0.7.0.md](release-data-0.7.0.md)), which
  this package prepares itself, with the same corrections.
  - 57 Greek entries have the flag `apocope`, `dissimilation`, or `unaspirated-preverb`: κάδ,
    ἀμβολή, τριχός. When a request for analysis includes Homeric forms, a reading with
    `apocope` that names no dialect is `homeric`.
  - *comedit* is read under *comedo*, and no longer `con-edo#1`; it keeps its second reading,
    `con-edo#2`. *exedo*, *ambedo*, and *interfundo* no longer have a part of their forms under
    another name. Generation no longer knows `conedo#1`, and `con-edo` alone gives the other
    verb.
  - The *e* of *abiete*, *ariete*, and *pariete* is short. *aries* is masculine.
  - `libmorpheus-data --gener-index` takes the new Latin index, `6fa62f92…`, and refuses that of
    data 0.6.0. The Greek one does not change.
- The native library stays **0.11.0**, which these data need.

The minor version follows the project's rule within 0.x: labels and paradigms change
for callers that give no option. No function is added, changed or removed.

## Distribution, behavioral and licensing contracts

Unchanged from [0.9.0](release-python-0.9.0.md), except for the points above. It is
qualified on Python 3.11, 3.14 and 3.15.
The data prepared for 0.9.0 stay valid, without the corrections above. To have them, acquire the
data again, in a new directory: installing the package replaces nothing. The native library of
0.9.0 can stay. With an earlier one, acquire it again too: the new Greek data give a few words a
wrong flag with native 0.10.0.

## Qualification and publication

As for 0.9.0:

1. Tagged Linux CI runs on the exact commit, with Python 3.11, 3.14 and 3.15.
2. `python-release.yml` verifies that `v0.11.0` is published, then publishes
   through PyPI trusted publishing.
3. It creates the `python-v0.10.0` GitHub release from
   `docs/release-notes/python-v0.10.0.md` and the distributions PyPI serves.
4. It triggers the published PyPI smoke test.

## Publication record

Not yet published.
