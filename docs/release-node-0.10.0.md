<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Node.js binding 0.10.0 release decision

Version 0.10.0 of the Node.js binding depends on `@libmorpheus/data` **0.7.0**, and declares
native libmorpheus **0.11.0** (C ABI 2), as 0.9.0. It supersedes 0.9.0 for that native
release. This document records the intended contract and, in its last section, the
publication.

## Why a new version

- **`@libmorpheus/data` 0.7.0** ([release-data-0.7.0.md](release-data-0.7.0.md)).
  - 57 Greek entries have the flag `apocope`, `dissimilation`, or `unaspirated-preverb`: κάδ,
    ἀμβολή, τριχός. When a request for analysis includes Homeric forms, a reading with
    `apocope` that names no dialect is `homeric`.
  - *comedit* is read under *comedo*, and no longer `con-edo#1`; it keeps its second reading,
    `con-edo#2`. *exedo*, *ambedo*, and *interfundo* no longer have a part of their forms under
    another name. Generation no longer knows `conedo#1`, and `con-edo` alone gives the other
    verb.
  - The *e* of *abiete*, *ariete*, and *pariete* is short. *aries* is masculine.
- The native library stays **0.11.0**, which these data need.

The minor version follows the project's rule within 0.x: labels and paradigms change
for callers that give no option. No function is added, changed or removed.

## Distribution, behavioral and licensing contracts

Unchanged from [0.9.0](release-node-0.9.0.md), except for the points above.
The data prepared for 0.9.0 stay valid, without the corrections above. To have them, acquire the
data again, in a new directory: installing the package replaces nothing. The native library of
0.9.0 can stay. With an earlier one, acquire it again too: the new Greek data give a few words a
wrong flag with native 0.10.0.

## Qualification and publication

As for 0.9.0, but for the first step:

1. A platform run, with `package_artifacts`, passes on `d5f7233d` or later, dispatched before the
   tag, and the tag takes its three addons: this preparation only changes paths that
   `.github/scripts/qualified-run.cjs` allows. The run of `v0.11.0` cannot serve: the data
   package, among others, has changed since.
2. Tagged Linux CI passes on the exact commit.
3. `node-release.yml` verifies that `v0.11.0` is published.
4. It publishes the three platform packages before the facade, through npm OIDC
   with provenance.
5. It creates the `node-v0.10.0` GitHub release from
   `docs/release-notes/node-v0.10.0.md` and the tarballs npm serves.
6. It triggers the published npm smoke test.

`data-v0.7.0` must be published first.

## Publication record

Not yet published.
