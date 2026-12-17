<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Node.js binding 0.5.0 release decision

Version 0.5.0 of the Node.js binding declares native libmorpheus **0.7.0**
(C ABI 2) and pins `@libmorpheus/data` **0.3.1**. It supersedes 0.4.0 for
the corrected analyses of 0.7.0, and corrects three defects of the facade.
This document records the intended contract and, in its last section, the
publication.

## Why a new version

- **Native 0.7.0** ([release-0.7.0.md](release-0.7.0.md)).
  - A capitalized Latin word is also read as the same word in lowercase:
    *Verbum*, *Iniuria*, and INIVRIA had no analysis. `MorpheusOption.StrictCase`
    still keeps the capitals given.
  - Ordinary Greek forms are no longer given to one dialect (ὁρῶντες was only
    epic), nor marked by the entry read before them (ἄλλα was
    `irregular-form`). A crasis is found in a capitalized word (Κἀγώ).
  - No word keeps a worker thread busy for hours, and the longest ones no
    longer write past the engine's buffers.
  - `libmorpheus-native` and `libmorpheus-setup` acquire the `v0.7.0`
    archives.
- **`generate()` and `generateRaw()` refuse a filter that is not one of the
  numeric values** (#148), with a `TypeError`. The addon took `NaN` for no
  filter, and returned every form.
- **A second `close()` waits like the first** (#149). It returned while the
  queued work was still running.
- **Types** (#152). `MorpheusLibrary` and `MorpheusContext` declare the methods
  that `using` and `await using` need.
- **`@libmorpheus/data` 0.3.1** ([release-data-0.3.1.md](release-data-0.3.1.md)).
  `--languages` keeps only the languages named in the `full` subset too
  (#124).

The minor version follows the project's rule within 0.x: analysis returns
different records for common words.

## Distribution, behavioral and licensing contracts

Unchanged from [0.4.0](release-node-0.4.0.md), except for the corrections
above. Generation returns the same records, over the same index
(`8ba328ca…`): data prepared for 0.4.0 can be kept. The corrected analyses are
in the native runtime, which must be acquired again.

## Qualification and publication

The steps are those of 0.4.0:

1. Tagged Linux CI and platform runs pass on the exact commit.
2. `node-release.yml` verifies that `v0.7.0` is published.
3. It publishes the three platform packages before the facade, through
   npm OIDC with provenance.
4. It creates the `node-v0.5.0` GitHub release from
   `docs/release-notes/node-v0.5.0.md` and the tarballs npm serves.
5. It triggers the published npm smoke test.

`v0.7.0` and `data-v0.3.1` must be published first. Both were on 2026-12-17.

## Publication record

- Tag: `node-v0.5.0`, created by the maintainer on 2026-12-17 on
  `cf6f369ea6d6510a62d34f5475eeee929f0358c4`, the merge of this decision,
  together with `python-v0.5.0`.
- The tag was first pushed on the merge that preceded it, `5944283`, whose
  tree still declares 0.4.0. The
  [publication run](https://github.com/defense-humanites/libmorpheus/actions/runs/50111292824)
  stopped at its version check, and the qualification runs were cancelled.
  Nothing had been published under 0.5.0, in a registry or on GitHub, so the
  maintainer deleted the two tags and created them again, as
  [`releasing.md`](releasing.md) provides.
- Tagged qualification: [Linux CI](https://github.com/defense-humanites/libmorpheus/actions/runs/50114992599)
  and [platform](https://github.com/defense-humanites/libmorpheus/actions/runs/50114992227)
  (Linux x86_64 and aarch64 glibc, macOS arm64, Alpine x86_64 and aarch64),
  both passed at the first attempt.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50114992239).
  npm moved `latest` to 0.5.0 for each of the four packages.
- Tarball integrities on npm:

  | Package | Integrity |
  | --- | --- |
  | `@libmorpheus/node` | `sha512-bOETUByx23/CauVPnij8rErw7oSp7fVTJZtIpY8InTUU7DS072rSDCaMvdehtWoVpZG6bLqiNADgbqVekX7ngA==` |
  | `node-darwin-arm64` | `sha512-cbJZI4Ea0bYFzOQRJHGnRQbKOTuczEdM8OpB3rRpUP0uMoXHrplYymidZC56sM5Sz70BJRG2T1Tdsiu89RbGcg==` |
  | `node-linux-arm64-gnu` | `sha512-yIHBHUw+Z10ZBbbS4XXgEJGFkBPo73tDZZBgtKzMbcsvj2edZWPODTUpaAaBUkjVYgpDnhhtlhth6moTx963ZA==` |
  | `node-linux-x64-gnu` | `sha512-b2zMEXgihoMAbWg5cWeyRfXXZH2jlZJzJMpOcjeIwaKPkNqrrASZ/4bbWmGlo1+YFsrecjeETMSEZZ3pu26jvw==` |
- GitHub release: [`node-v0.5.0`](https://github.com/defense-humanites/libmorpheus/releases/tag/node-v0.5.0),
  published at 17:41 UTC with the four tarballs npm serves and `SHA256SUMS`.
  The repository's latest release stays `v0.7.0`.
- Published npm smoke test: [passed](https://github.com/defense-humanites/libmorpheus/actions/runs/50116827036).
- Check from npm: `@libmorpheus/node@0.5.0` installs `@libmorpheus/data` 0.3.1
  and the Linux x86-64 addon, and `libmorpheus-native` acquires the `v0.7.0`
  archive. With the index `8ba328ca…`:
  - *Verbum* gives *verbum*, VOLVIT *volo* and *volvo*, and IAM *Ia* and
    *jam*; with `MorpheusOption.StrictCase`, *Verbum* gives nothing;
  - δίδωμι generates 3,317 records with `skippedRecords` 1, and καταβάλλω
    5,825, 3,040 with `excludePreverbVariants`, as native 0.7.0 does;
  - `{ tense: NaN }` is refused.
