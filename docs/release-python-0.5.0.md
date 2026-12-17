<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Python binding 0.5.0 release decision

Version 0.5.0 of the Python binding declares native libmorpheus **0.7.0**
(C ABI 2). It supersedes 0.4.0 for the corrected analyses of that release,
and corrects two defects of the acquisition commands. This document records
the intended contract and, in its last section, the publication.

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

## Publication record

- Tag: `python-v0.5.0`, created by the maintainer on 2026-12-17 on
  `cf6f369ea6d6510a62d34f5475eeee929f0358c4`, the merge of this decision,
  together with `node-v0.5.0`.
- The tag was first pushed on the merge that preceded it, `5944283`, whose
  tree still declares 0.4.0. The
  [publication run](https://github.com/defense-humanites/libmorpheus/actions/runs/50111299034)
  was cancelled before it published.
  Nothing had been published under 0.5.0, in a registry or on GitHub, so the
  maintainer deleted the two tags and created them again, as
  [`releasing.md`](releasing.md) provides.
- Tagged Linux CI: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50115000129),
  with Python 3.11, 3.14 and 3.15.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50115000309).
  `libmorpheus` 0.5.0 is on PyPI.

  | File | SHA-256 |
  | --- | --- |
  | `libmorpheus-0.5.0-py3-none-any.whl` | `1bac597974b13e58c2fdbe91f748024fcf66ac7e29758d6b0d4814443a555559` |
  | `libmorpheus-0.5.0.tar.gz` | `f2dbc660e0aa7ad505cfa8773735e809a60567555ced7d3a77d682ab184c653c` |
- GitHub release: [`python-v0.5.0`](https://github.com/defense-humanites/libmorpheus/releases/tag/python-v0.5.0),
  published at 17:39 UTC with the two distributions PyPI serves and
  `SHA256SUMS`.
- Published PyPI smoke test: [passed](https://github.com/defense-humanites/libmorpheus/actions/runs/50116497903).
- Check from PyPI under CPython 3.13: the wheel installed in an empty
  environment reports binding 0.5.0 and native 0.7.0, and
  `libmorpheus-native` acquires the `v0.7.0` archive. With the index
  `8ba328ca…`:
  - *Verbum* gives *verbum*, VOLVIT *volo* and *volvo*, and IAM *Ia* and
    *jam*; with `Option.STRICT_CASE`, *Verbum* gives nothing;
  - δίδωμι generates 3,317 records with `skipped_records` 1, and καταβάλλω
    5,825, 3,040 with `exclude_preverb_variants`, as native 0.7.0 does;
  - four forked processes that share a context analyze 8,000 Latin words as
    one process does.
