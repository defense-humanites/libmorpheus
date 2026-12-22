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

Pending.
