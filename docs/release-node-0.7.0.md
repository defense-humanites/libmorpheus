<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Node.js binding 0.7.0 release decision

Version 0.7.0 of the Node.js binding declares native libmorpheus **0.9.0**
(C ABI 2) and pins `@libmorpheus/data` **0.5.0**. It supersedes 0.6.0 for the
scansion and the generation of 0.9.0, and for the corrected Latin data. This
document records the intended contract and, in its last section, the
publication.

## Why a new version

- **Native 0.9.0** ([release-0.9.0.md](release-0.9.0.md)).
  - `scan()` on a context (#227), with `MorpheusMeter`: the quantity, the
    evidence, the weight and the flags of each syllable are named, and each
    scansion has its `pattern`. It is experimental.
  - `generate()` works on a Latin context.
  - Greek generation gives every homograph of a name without a number, and
    more of the forms that texts have. The option `exhaustive` adds all that
    analysis recognizes, with the flag `mixed-dialects`.
  - Analysis gives the same records as 0.8.0 over the same data.
  - `libmorpheus-native` and `libmorpheus-setup` acquire the `v0.9.0`
    archives.
- **`@libmorpheus/data` 0.5.0** ([release-data-0.5.0.md](release-data-0.5.0.md)).
  `libmorpheus-data --dataset perseids --with-gener` prepares the Latin index,
  and the Latin data are corrected further: *ferrem* is a subjunctive, and
  *redeunt* is under `redeo`. The Greek index changes too.

The addon is built again: `scan()` needs functions that the addon of 0.6.0
does not have. The facade still opens a native library 0.8.0, and `scan()`
alone then fails.

The minor version follows the project's rule within 0.x: results change for
callers that give no option, here those of a generation by a name without a
number, and the functions grow.

## Distribution, behavioral and licensing contracts

Unchanged from [0.6.0](release-node-0.6.0.md), except for the additions above.
The data and the Greek index prepared for 0.6.0 can be kept, without the new
corrections and the forms that the new index brings. Latin generation needs
the data of 0.5.0. An application that stores Latin lemma names must know that
some compounds change theirs.

## Qualification and publication

The steps are those of 0.6.0:

1. Tagged Linux CI and platform runs pass on the exact commit.
2. `node-release.yml` verifies that `v0.9.0` is published.
3. It publishes the three platform packages before the facade, through
   npm OIDC with provenance.
4. It creates the `node-v0.7.0` GitHub release from
   `docs/release-notes/node-v0.7.0.md` and the tarballs npm serves.
5. It triggers the published npm smoke test.

`v0.9.0` and `data-v0.5.0` must be published first.

## Publication record

Pending.
