<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Python binding 0.5.0 release decision

Version 0.5.0 of the Python binding declares native libmorpheus **0.7.0**
(C ABI 2). It supersedes 0.4.0 for the corrected analyses of that release,
and corrects two defects of the acquisition commands. This document records
the intended contract; its last section will record the publication.

## Why a new version

- **Native 0.7.0** ([release-0.7.0.md](release-0.7.0.md)).
  - A capitalized Latin word is also read as the same word in lowercase:
    *Verbum*, *Iniuria*, and INIVRIA had no analysis. `Option.STRICT_CASE`
    still keeps the capitals given.
  - Ordinary Greek forms are no longer given to one dialect (ὁρῶντες was only
    epic), nor marked by the entry read before them (ἄλλα was
    `irregular-form`). A crasis is found in a capitalized word (Κἀγώ).
  - A context opened before a `fork()` gives the same analyses in every
    process. With `multiprocessing` and the `fork` start method, four
    processes got 36 to 74 of 8,000 Latin words wrong, without an error.
  - No word keeps the analyzer busy for hours, and the longest ones no longer
    write past its buffers.
  - `libmorpheus-native` and `libmorpheus-setup` acquire the `v0.7.0`
    archives.
- **`libmorpheus-data --languages`** keeps only the languages named in the
  `full` subset too, as `@libmorpheus/data` 0.3.1 does (#124). It wrote the
  whole dataset, while the receipt named the languages asked for.
- **A download that is not an archive** raises `AcquisitionError`, which the
  commands report in one line, instead of `zlib.error` (#150). The sign-in
  page of a network does this.

The minor version follows the project's rule within 0.x: analysis returns
different records for common words.

## Distribution, behavioral and licensing contracts

Unchanged from [0.4.0](release-python-0.4.0.md), except for the corrections
above. It is qualified on Python 3.11, 3.14 and 3.15. Generation returns the
same records, and `libmorpheus-data --gener-index` verifies the same index,
`8ba328ca…`, which `@libmorpheus/data` 0.3.0 and 0.3.1 both prepare. Data
prepared for 0.4.0 can be kept. The corrected analyses are in the native
runtime, which must be acquired again.

## Qualification and publication

As for 0.4.0:

1. Tagged Linux CI runs on the exact commit, with Python 3.11, 3.14 and
   3.15.
2. `python-release.yml` verifies that `v0.7.0` is published, then publishes
   through PyPI trusted publishing.
3. It creates the `python-v0.5.0` GitHub release from
   `docs/release-notes/python-v0.5.0.md` and the distributions PyPI serves.
4. It triggers the published PyPI smoke test.
