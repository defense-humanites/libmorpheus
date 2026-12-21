<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Python binding 0.7.0 release decision

Version 0.7.0 of the Python binding declares native libmorpheus **0.9.0**
(C ABI 2). It supersedes 0.6.0 for the scansion and the generation of that
release, and for the corrected Latin data. This document records the intended
contract and, in its last section, the publication.

## Why a new version

- **Native 0.9.0** ([release-0.9.0.md](release-0.9.0.md)).
  - `scan()` on a context (#227), with `Meter` and `ScansionOptions`: the
    quantity, the evidence, the weight and the flags of each syllable are
    named, and each scansion has its `pattern`. It is experimental.
  - `generate()` works on a Latin context.
  - Greek generation gives every homograph of a name without a number, and
    more of the forms that texts have. `GenerationOptions(exhaustive=True)`
    adds all that analysis recognizes, with the flag `mixed-dialects`.
  - Analysis gives the same records as 0.8.0 over the same data.
  - `libmorpheus-native` and `libmorpheus-setup` acquire the `v0.9.0`
    archives.
- **The Latin data are corrected further**, with the rules of
  `@libmorpheus/data` 0.5.0, which write the same files
  ([analysis-data-corrections.md](analysis-data-corrections.md#latin-ending-tables)):
  *ferrem* is a subjunctive, and *redeunt* is under `redeo`.
- **The generation indexes** that `libmorpheus-data --gener-index` takes are
  those that `@libmorpheus/data` 0.5.0 prepares: the Greek one, `b3e0f813…`,
  with `alpheios`, and the Latin one, `a90c1f6f…`, with `perseids`. The former
  Greek index is refused.

The package still opens a native library 0.8.0, and `scan()` alone then fails.

The minor version follows the project's rule within 0.x: results change for
callers that give no option, here those of a generation by a name without a
number, and the functions grow.

## Distribution, behavioral and licensing contracts

Unchanged from [0.6.0](release-python-0.6.0.md), except for the additions
above. It is qualified on Python 3.11, 3.14 and 3.15. The data and the index
already prepared can be kept and read, without the new corrections and the
forms that the new index brings. An application that stores Latin lemma names
must know that some compounds change theirs.

## Qualification and publication

As for 0.6.0:

1. Tagged Linux CI runs on the exact commit, with Python 3.11, 3.14 and
   3.15.
2. `python-release.yml` verifies that `v0.9.0` is published, then publishes
   through PyPI trusted publishing.
3. It creates the `python-v0.7.0` GitHub release from
   `docs/release-notes/python-v0.7.0.md` and the distributions PyPI serves.
4. It triggers the published PyPI smoke test.

## Publication record

Pending.
