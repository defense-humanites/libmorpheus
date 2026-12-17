<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Node.js binding 0.5.0 release decision

Version 0.5.0 of the Node.js binding declares native libmorpheus **0.7.0**
(C ABI 2) and pins `@libmorpheus/data` **0.3.1**. It supersedes 0.4.0 for
the corrected analyses of 0.7.0, and corrects three defects of the facade.
This document records the intended contract; its last section will record the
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
