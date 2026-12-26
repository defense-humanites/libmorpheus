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

Not yet published.
