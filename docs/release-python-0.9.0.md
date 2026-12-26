<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Python binding 0.9.0 release decision

Version 0.9.0 of the Python binding declares native libmorpheus **0.11.0**
(C ABI 2). It supersedes 0.8.0 for that native release. This document records the
intended contract and, in its last section, the publication.

## Why a new version

- **Native 0.11.0** ([release-0.11.0.md](release-0.11.0.md)).
  - With the option that ignores accents, Greek words are found without their breathing.
    Latin ones are found with *u* for *v*. *comedit* is read, and *conedit* no longer.
  - Flags are more complete, and a few wrong ones are gone. The geographic region is no
    longer always empty.
  - Generation gives the elided forms of ἀμφί, and leaves out forms that analysis does not
    read, and the nouns and adjectives under a verb. In Latin, more compounds have
    `has-preverb` on none of their forms.
  - A stem library without `stemsrc/vbs.cmp.ml` is refused when it opens. Those that
    the package acquires have the file.
  - `libmorpheus-native` and `libmorpheus-setup` acquire the `v0.11.0` archives.
- **The data of `@libmorpheus/data` 0.6.0** ([release-data-0.6.0.md](release-data-0.6.0.md)), which
  this package prepares itself, with the same corrections.
  - 36 Greek lemmas, 57 Latin names in *-as*, and a few others are analyzed for the first
    time. Σάτυρος, Καῖσαρ and *Cyclops* have their singular,
    with the indexes of 0.6.0. `libmorpheus-data --gener-index` takes these, `daaeecf5…`
    for Greek and `d3c6a63f…` for Latin, and refuses the former ones.
  - *revertit* is under *reverto*, and 37 Greek names without a right breathing are corrected
    or taken out.
  - `libmorpheus-data --subset runtime` leaves out the files that the runtime never opens,
    of which `stemsrc/lemlist`. `libmorpheus-setup` still writes the full subset.
- **The options of `analyze()` are named `AnalysisOption`** (#229). `Option` is
  deprecated, and stays as another name of the same object until the next major version. `repr()` and
  the pickled options have the new name, which an earlier version cannot load.

The minor version follows the project's rule within 0.x: labels and paradigms change
for callers that give no option. No function is added, changed or removed.

## Distribution, behavioral and licensing contracts

Unchanged from [0.8.0](release-python-0.8.0.md), except for the points above. It is
qualified on Python 3.11, 3.14 and 3.15.
The data prepared for 0.8.0 stay valid, without the corrections above. To have everything, acquire
the native library and the data again, in new directories: installing the package replaces
neither, and 0.9.0 opens native 0.10.0 without a warning, with its readings.

## Qualification and publication

As for 0.8.0:

1. Tagged Linux CI runs on the exact commit, with Python 3.11, 3.14 and 3.15.
2. `python-release.yml` verifies that `v0.11.0` is published, then publishes
   through PyPI trusted publishing.
3. It creates the `python-v0.9.0` GitHub release from
   `docs/release-notes/python-v0.9.0.md` and the distributions PyPI serves.
4. It triggers the published PyPI smoke test.

`v0.11.0` must be published first, and the digests of its archives written with
`tools/pin-native-archives.py`.

## Publication record

- Tag: `python-v0.9.0`, created by the maintainer on 2026-12-26 on
  `01f6c1abfb47883c149f5ebefbc4c5b8d8786c3d`, the merge of this decision.
- Tagged Linux CI: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51972331497),
  with Python 3.11, 3.14 and 3.15.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51972331496).
  `libmorpheus` 0.9.0 is on PyPI.

  | File | SHA-256 |
  | --- | --- |
  | `libmorpheus-0.9.0-py3-none-any.whl` | `db81f09f377b788fc1b26fac5921fb52d19f9b6cba4d83016945c0e18e16de67` |
  | `libmorpheus-0.9.0.tar.gz` | `938be36274d6cd262f7141fe0dc8b56ed418769c9d0b161261df99a90b7d8838` |
- GitHub release: [`python-v0.9.0`](https://github.com/defense-humanites/libmorpheus/releases/tag/python-v0.9.0),
  published at 16:15 UTC with the two distributions PyPI serves and
  `SHA256SUMS`.
- Published PyPI smoke test: [passed](https://github.com/defense-humanites/libmorpheus/actions/runs/51973895823).
- Check from PyPI under CPython 3.13: the wheel installed in an empty environment
  reports binding 0.9.0, and `libmorpheus-setup` acquires the `v0.11.0` archive and the
  Alpheios data. Over the data of the check from npm, it gives the same counts
  ([release-node-0.9.0.md](release-node-0.9.0.md#publication-record)).
