<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Data acquisition package 0.3.1 release decision

`@libmorpheus/data` 0.3.1 supersedes 0.3.0 for one correction: `--languages`
applies to the `full` subset too. The package still
contains no linguistic data. This document records the intended contract; its
last section will record the publication.

## Release record

- Package version: **0.3.1**
- Datasets: unchanged from 0.3.0.
  - Alpheios Greek at `4632415fe93c85e9fdca47a0c5a13f31385f0023`.
  - Perseids Greek and Latin at `ab6898ffed335fc6169fa02c9940657a9b5a78e0`.
- Generation index: unchanged,
  `8ba328ca8429c657aeb53a47a92045ac4bd64cdeab726af01e8afbcfd67d8fc2`.

## Why a new version

`--languages lat` wrote the whole dataset, Greek included, unless `--subset
runtime` was given, while the receipt named Latin alone (#124). The `full`
subset now leaves out the directories of the other languages. For Perseids,
Latin alone is 372 files out of 1,083, and Greek alone 711. Without
`--languages`, the files written are those of 0.3.0.

The checked-in preparer module is rebuilt from the tree, whose engine reads
its index files otherwise (#141). Run from this tree on the pinned sources,
it prepares the same index.

The version is a patch one: the option does what its documentation says, and
nothing else changes.

## Compatibility

The receipt keeps its schema. With `--languages` and the `full` subset, its
`subset` section counts and digests fewer files than with 0.3.0.

The Node.js binding pins this package exactly, so it picks the correction up
in its next release (0.5.0). The Python package has its own implementation,
corrected in its next release (0.5.0).

## Qualification and publication

As for 0.3.0, `data-release.yml` does the following:

1. It waits for the tagged Linux CI and repeats the package checks.
2. It acquires a dataset with the command installed from the `npm pack`
   tarball.
3. It publishes to npm through OIDC with provenance, and to JSR.
4. It attaches the tarball and its digest to a pre-release, created from
   `docs/release-notes/data-v0.3.1.md`.

After publication, the maintainer prepares an index from the published
package and records here that its digest is `8ba328ca…`.
