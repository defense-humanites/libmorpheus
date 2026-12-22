<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Python binding 0.7.1 release decision

Version 0.7.1 of the Python binding declares native libmorpheus **0.9.1**
(C ABI 2). It supersedes 0.7.0 for the corrections of that native release. This
document records the intended contract and, in its last section, the publication.

## Why a new version

- **Native 0.9.1** ([release-0.9.1.md](release-0.9.1.md)). A short made-up Latin
  word can no longer keep a thread busy for minutes, and the Linux x86-64 library
  runs on processors without AVX2. `libmorpheus-native` and `libmorpheus-setup`
  acquire the `v0.9.1` archives.
- **The package carries the SHA-256 of the three native archives.** The commands
  compared an archive with the checksum published beside it, so that whoever could
  replace one in the GitHub release could replace both. The `.sha256` file is no
  longer downloaded, and only the owner of an installed file may write to it.
- **A value that no code can be is refused** with `TypeError` or `ValueError`:
  `tense=2**32` was no filter, `tense=1.9` was the present, and a language of
  `2**32` was Greek. A number given as a string or a float is no longer accepted.
- **A download that stops halfway** raises `AcquisitionError`. It was a checksum
  mismatch, or `IncompleteRead`, which ended the commands with a traceback.

The version is a patch: the analyses of real words and the generated forms are
those of 0.7.0, and the functions are the same.

## Distribution, behavioral and licensing contracts

Unchanged from [0.7.0](release-python-0.7.0.md), except for the points above. It
is qualified on Python 3.11, 3.14 and 3.15. The data and the indexes prepared for
0.7.0 stay valid. The native library has to be acquired again, in a new directory:
installing the package does not replace it, and 0.7.1 opens native 0.9.0 without a
warning, faults included.

## Qualification and publication

As for 0.7.0:

1. Tagged Linux CI runs on the exact commit, with Python 3.11, 3.14 and 3.15.
2. `python-release.yml` verifies that `v0.9.1` is published, then publishes
   through PyPI trusted publishing.
3. It creates the `python-v0.7.1` GitHub release from
   `docs/release-notes/python-v0.7.1.md` and the distributions PyPI serves.
4. It triggers the published PyPI smoke test.

`v0.9.1` must be published first, and the digests of its archives written with
`tools/pin-native-archives.py`.

## Publication record

- Tag: `python-v0.7.1`, created by the maintainer on 2026-12-22 on
  `96181d00d6fcef7ce18ddaf055b16cf9f4f1841f`, the merge of this decision,
  together with `node-v0.7.1`.
- Tagged Linux CI: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51040003279),
  with Python 3.11, 3.14 and 3.15.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51040003123).
  `libmorpheus` 0.7.1 is on PyPI.

  | File | SHA-256 |
  | --- | --- |
  | `libmorpheus-0.7.1-py3-none-any.whl` | `ef985b0cab6a65a6be6d38b829cea28280bbbec0e0e8a473fe608004acc79798` |
  | `libmorpheus-0.7.1.tar.gz` | `84aa79bfa625de2885b3b6491017c4f13ffe14ff4ff0af7e535448b757838d44` |
- GitHub release: [`python-v0.7.1`](https://github.com/defense-humanites/libmorpheus/releases/tag/python-v0.7.1),
  published at 11:10 UTC with the two distributions PyPI serves and
  `SHA256SUMS`.
- Published PyPI smoke test: [passed](https://github.com/defense-humanites/libmorpheus/actions/runs/51042521014).
- Check from PyPI under CPython 3.13: the wheel installed in an empty
  environment reports binding 0.7.1, and `libmorpheus-native` acquires the
  `v0.9.1` archive. `libmorpheus-data` was not tried there, for the network of that
  machine refuses its downloads. Over the corrected data, with both indexes:
  - δίδωμι generates 3,317 records, καταβάλλω 6,605 and λύω 2,233; an exhaustive
    request gives 3,811, 11,655 and 2,305;
  - `le/gw` gives the forms of `le/gw2`, and `dico` those of `dico#1` and `dico#2`;
  - *ferrem* is under `fero`, and *redeunt* under `redeo`;
  - the first verses of the Iliad and of the Aeneid are scanned rightly;
  - a made-up Latin word of 28 bytes takes 0.02 s;
  - `tense=2**32` raises `ValueError`.
