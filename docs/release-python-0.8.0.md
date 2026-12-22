<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Python binding 0.8.0 release decision

Version 0.8.0 of the Python binding declares native libmorpheus **0.10.0**
(C ABI 2). It supersedes 0.7.1 for that native release. This document records the
intended contract and, in its last section, the publication.

## Why a new version

- **Native 0.10.0** ([release-0.10.0.md](release-0.10.0.md)).
  - Greek is analyzed about three times as fast, Latin nearly twice, and
    generating the paradigms of many Greek lemmas takes a little less than half
    the time.
  - A generation request for a dialect no longer misses forms: with `ionic`, there
    was no unaugmented ἔχον. Such a form now comes again, in its other dialects,
    by default too.
  - An exhaustive request has every form of the default again. In Latin, leaving out
    the variants of a preverb no longer changes the flag `no-comparison` of the
    other forms, and 24 compounds change this flag by default.
  - Some Greek analyses change their dialects or the flag `unaspirated-preverb`
    (ἐπανίσταται, κατελεῖν). Without an option of dialect, none is added or lost.
  - `libmorpheus-native` and `libmorpheus-setup` acquire the `v0.10.0` archives.
- **The author of the package** is Antoine Boquet: PyPI named Défense des humanités.

The minor version follows the project's rule within 0.x: labels and paradigms change
for callers that give no option. The functions are the same.

## Distribution, behavioral and licensing contracts

Unchanged from [0.7.1](release-python-0.7.1.md), except for the points above. It is
qualified on Python 3.11, 3.14 and 3.15.
The data and the indexes prepared for 0.7.1 stay valid. The native library has to be
acquired again, in a new directory: installing the package does not replace it, and
0.8.0 opens native 0.9.1 without a warning, with its speed and its labels.

## Qualification and publication

As for 0.7.1:

1. Tagged Linux CI runs on the exact commit, with Python 3.11, 3.14 and 3.15.
2. `python-release.yml` verifies that `v0.10.0` is published, then publishes
   through PyPI trusted publishing.
3. It creates the `python-v0.8.0` GitHub release from
   `docs/release-notes/python-v0.8.0.md` and the distributions PyPI serves.
4. It triggers the published PyPI smoke test.

`v0.10.0` must be published first, and the digests of its archives written with
`tools/pin-native-archives.py`.

## Publication record

Pending.
