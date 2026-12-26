<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Node.js binding 0.9.0 release decision

Version 0.9.0 of the Node.js binding declares native libmorpheus **0.11.0**
(C ABI 2) and depends on `@libmorpheus/data` **0.6.0**. It supersedes 0.8.0 for that
native release. This document records the intended contract and, in its last
section, the publication.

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
- **`@libmorpheus/data` 0.6.0** ([release-data-0.6.0.md](release-data-0.6.0.md)).
  - 36 Greek lemmas, 57 Latin names in *-as*, and a few others are analyzed for the first
    time. Σάτυρος, Καῖσαρ and *Cyclops* have their singular.
  - *revertit* is under *reverto*, and 37 Greek names without a right breathing are corrected
    or taken out.
- **The options of `analyze()` are named `MorpheusAnalysisOption`** (#229). `MorpheusOption` is
  deprecated, and stays as another name of the same object until the next major version.

The minor version follows the project's rule within 0.x: labels and paradigms change
for callers that give no option. No function is added, changed or removed.

## Distribution, behavioral and licensing contracts

Unchanged from [0.8.0](release-node-0.8.0.md), except for the points above.
The data prepared for 0.8.0 stay valid, without the corrections above. To have everything, acquire
the native library and the data again, in new directories: installing the package replaces
neither, and 0.9.0 opens native 0.10.0 without a warning, with its readings.

## Qualification and publication

As for 0.8.0, but for the first step:

1. The tag takes the three addons of the
   [platform run of `v0.11.0`](https://github.com/defense-humanites/libmorpheus/actions/runs/51966269817),
   which passed on `b44d0101`. This preparation only changes paths that
   `.github/scripts/qualified-run.cjs` allows. If another one changes before the tag, a new
   platform run is needed.
2. Tagged Linux CI passes on the exact commit.
3. `node-release.yml` verifies that `v0.11.0` is published.
4. It publishes the three platform packages before the facade, through npm OIDC
   with provenance.
5. It creates the `node-v0.9.0` GitHub release from
   `docs/release-notes/node-v0.9.0.md` and the tarballs npm serves.
6. It triggers the published npm smoke test.

`v0.11.0` must be published first, and the digests of its archives written with
`tools/pin-native-archives.py`.

## Publication record

- Tag: `node-v0.9.0`, created by the maintainer on 2026-12-26 on
  `01f6c1abfb47883c149f5ebefbc4c5b8d8786c3d`, the merge of this decision.
- Platform qualification: the [run of 0.11.0](https://github.com/defense-humanites/libmorpheus/actions/runs/51966269817), on
  `b44d0101`. The [run of the tag](https://github.com/defense-humanites/libmorpheus/actions/runs/51972350350) built nothing.
- Tagged Linux CI: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51972350462).
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51972350437).
- Tarball integrities on npm:

  | Package | Integrity |
  | --- | --- |
  | `@libmorpheus/node` | `sha512-4I6Z/adXWCxXXW4nQjxtxFWmoDgovmrROEUcuaks/m4hf+SAzUOA0UztDHS26+HcfT590rYq4+s3OpvsBlAezg==` |
  | `node-darwin-arm64` | `sha512-96/naajllRSwGKd7F0bf5q8Zn27xM4mKS05Cg0qcpo3a3v/5dDNSd9qa9v5Qjv519HvH7TackZYFk5HbDYLm9g==` |
  | `node-linux-arm64-gnu` | `sha512-M75NP93cZ2DZpe2roMHYpj+aRATo4cyiCV/umngWCJCH6fixC70xY7HOm7wfQkfVEl8iecqvffFygRZOeJFO7Q==` |
  | `node-linux-x64-gnu` | `sha512-Ss0eVAVfCP0jvoKXnTRAaFZRSzVOf4ggODE52klotxmYkn15D987xyNEDJ/7Yc4Gfc38RhwPeJWHevFdvTPkMA==` |
- GitHub release: [`node-v0.9.0`](https://github.com/defense-humanites/libmorpheus/releases/tag/node-v0.9.0),
  published at 16:17 UTC with the four tarballs npm serves and `SHA256SUMS`.
  The repository's latest release stays `v0.11.0`.
- Published npm smoke test: [passed](https://github.com/defense-humanites/libmorpheus/actions/runs/51974069185).
- Check from npm, under Node.js 22: `@libmorpheus/node@0.9.0` installs the Linux
  x86-64 addon and `@libmorpheus/data` 0.6.0. `libmorpheus-setup` acquires the `v0.11.0`
  archive, and both datasets with their indexes (`daaeecf5…`, `d3c6a63f…`). Over them,
  δίδωμι, καταβάλλω, λύω, ἵημι and ἀμφιβάλλω generate the counts of
  [release-0.11.0.md](release-0.11.0.md#publication-record), and `*aqhnai`, `ceruical` and
  *revertit* are read as the notes say.
