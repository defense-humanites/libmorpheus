<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Node.js binding 0.8.0 release decision

Version 0.8.0 of the Node.js binding declares native libmorpheus **0.10.0**
(C ABI 2) and keeps `@libmorpheus/data` **0.5.0**. It supersedes 0.7.1 for that
native release. This document records the intended contract and, in its last
section, the publication.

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
- **`libmorpheus-setup --dataset perseids --with-gener`** (#240), and
  `setupMorpheus()` with these options, prepare the Latin data with the index that
  generation needs. They refused it.
- **The author of the packages** is named: npm showed none.

The minor version follows the project's rule within 0.x: labels and paradigms change
for callers that give no option. The functions are the same.

## Distribution, behavioral and licensing contracts

Unchanged from [0.7.1](release-node-0.7.1.md), except for the points above.
The data and the indexes prepared for 0.7.1 stay valid. The native library has to be
acquired again, in a new directory: installing the package does not replace it, and
0.8.0 opens native 0.9.1 without a warning, with its speed and its labels.

## Qualification and publication

As for 0.7.1, but for the first step:

1. The platform workflow passes with `package_artifacts` on the merge of this
   decision, before the tag. The run that qualified `v0.10.0` cannot serve, since
   the setup command has changed since.
2. Tagged Linux CI passes on the exact commit.
3. `node-release.yml` verifies that `v0.10.0` is published, and takes the three
   addons of the platform run.
4. It publishes the three platform packages before the facade, through npm OIDC
   with provenance.
5. It creates the `node-v0.8.0` GitHub release from
   `docs/release-notes/node-v0.8.0.md` and the tarballs npm serves.
6. It triggers the published npm smoke test.

`v0.10.0` must be published first, and the digests of its archives written with
`tools/pin-native-archives.py`.

## Publication record

Pending.
