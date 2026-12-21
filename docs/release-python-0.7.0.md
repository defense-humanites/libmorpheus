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

- Tag: `python-v0.7.0`, created by the maintainer on 2026-12-21 on
  `bf4c4e9fa116c35fc2583df20e8ab9a3ac61a594`, the merge of this decision,
  together with `node-v0.7.0`.
- Tagged Linux CI: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50889593875),
  with Python 3.11, 3.14 and 3.15. With each, the package's commands acquired the
  native release and both datasets.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50889593516).
  `libmorpheus` 0.7.0 is on PyPI.

  | File | SHA-256 |
  | --- | --- |
  | `libmorpheus-0.7.0-py3-none-any.whl` | `3e4490f4d35a33d1a0af199c2c9032181767b859415385f7e8a4aee96cb61c71` |
  | `libmorpheus-0.7.0.tar.gz` | `37f2fe4054948c814fe455902e10969ef7e24a1281acfd01e9f2241d4c6edc03` |
- GitHub release: [`python-v0.7.0`](https://github.com/defense-humanites/libmorpheus/releases/tag/python-v0.7.0),
  published at 20:31 UTC with the two distributions PyPI serves and
  `SHA256SUMS`.
- Published PyPI smoke test: [passed](https://github.com/defense-humanites/libmorpheus/actions/runs/50892434176).
- Check from PyPI under CPython 3.13: the wheel installed in an empty
  environment reports binding 0.7.0 and native 0.9.0, and
  `libmorpheus-native` acquires the `v0.9.0` archive. `libmorpheus-data` was not
  tried there, for the network of that machine refuses its downloads. Over
  the data that `@libmorpheus/data` 0.5.0 prepares, with both indexes:
  - δίδωμι generates 3,317 records, καταβάλλω 6,605 and λύω 2,233; an exhaustive
    request gives 3,811, 11,655 and 2,305;
  - `le/gw` gives the forms of `le/gw2`, and `dico` those of `dico#1` and `dico#2`;
  - *ferrem* is under `fero`, and *redeunt* under `redeo`;
  - the first verses of the Iliad and of the Aeneid are scanned rightly.
