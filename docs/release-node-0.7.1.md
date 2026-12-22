<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Node.js binding 0.7.1 release decision

Version 0.7.1 of the Node.js binding declares native libmorpheus **0.9.1**
(C ABI 2) and keeps `@libmorpheus/data` **0.5.0**. It supersedes 0.7.0 for the
corrections of that native release. This document records the intended contract
and, in its last section, the publication.

## Why a new version

- **Native 0.9.1** ([release-0.9.1.md](release-0.9.1.md)). A short made-up Latin
  word can no longer keep a thread of the pool busy for minutes, and the Linux
  x86-64 library runs on processors without AVX2. `libmorpheus-native` and
  `libmorpheus-setup` acquire the `v0.9.1` archives.
- **The addon for Linux x86-64** runs on every x86-64 processor too.
- **The package carries the SHA-256 of the three native archives.** The commands
  compared an archive with the checksum published beside it, so that whoever could
  replace one in the GitHub release could replace both. The `.sha256` file is no
  longer downloaded, and only the owner of an installed file may write to it.
- **Types.** A filter that is a mask takes several values, as the library always
  did: `MorpheusGender.Masculine | MorpheusGender.Neuter` was a TypeScript error.
  The fields are `dialect`, `geographicRegion`, `gender`, `grammaticalCase` and
  `voice`.
- `createContext()` throws a `TypeError` for a language that no code can be: `NaN`
  was read as Greek.

The version is a patch: the analyses of real words and the generated forms are
those of 0.7.0, and the functions are the same.

## Distribution, behavioral and licensing contracts

Unchanged from [0.7.0](release-node-0.7.0.md), except for the points above. The
data and the indexes prepared for 0.7.0 stay valid. The native library has to be
acquired again, in a new directory: installing the package does not replace it,
and 0.7.1 opens native 0.9.0 without a warning, faults included.

## Qualification and publication

As for 0.7.0:

1. Tagged Linux CI and platform runs pass on the exact commit.
2. `node-release.yml` verifies that `v0.9.1` is published.
3. It publishes the three platform packages before the facade, through npm OIDC
   with provenance.
4. It creates the `node-v0.7.1` GitHub release from
   `docs/release-notes/node-v0.7.1.md` and the tarballs npm serves.
5. It triggers the published npm smoke test.

`v0.9.1` must be published first, and the digests of its archives written with
`tools/pin-native-archives.py`.

## Publication record

- Tag: `node-v0.7.1`, created by the maintainer on 2026-12-22 on
  `96181d00d6fcef7ce18ddaf055b16cf9f4f1841f`, the merge of this decision,
  together with `python-v0.7.1`.
- Tagged qualification: [Linux CI](https://github.com/defense-humanites/libmorpheus/actions/runs/51040002702)
  passed at the first attempt, and [platform](https://github.com/defense-humanites/libmorpheus/actions/runs/51040002803)
  (Linux x86_64 and aarch64 glibc, macOS arm64, Alpine x86_64 and aarch64) at the
  fourth. In the first three, no hosted runner picked up the macOS arm64 job, which
  was cancelled after 15 minutes before any step ran. The maintainer re-ran it,
  without moving the tag.
- Publication workflow: [passed at the second attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51040002796).
  The first stopped when the platform run was cancelled, before it published
  anything.
- Tarball integrities on npm:

  | Package | Integrity |
  | --- | --- |
  | `@libmorpheus/node` | `sha512-vxwvV8+vtx6cKPsTsofLwQa5Vx/1MpdoH0i5kkQoxrfsQPIQ6gTXOq+kH+ps0Ep87by7/ApOp9/0ievEA2be2w==` |
  | `node-darwin-arm64` | `sha512-qOxF6+95A9Gfsxnn6BwCKSSiOBE736rcoA567m0ksSNJJ9njUKIUWcbbu5Pf7x/D4d0XK+KGcU1Cf9pKl42i7Q==` |
  | `node-linux-arm64-gnu` | `sha512-6Zrxoj+eOnDkBbJW6oy6WiEEHNgGKtSV/zF/YKIiYZ/GeWQkq6uxRiVsJGwurZ6vQNf2iTZAhGhL2HJD11SY1A==` |
  | `node-linux-x64-gnu` | `sha512-5aAeTYULHs+nFCSfEHDKUFuQY8RCq9J1XmpYm0PcGcTibaKwHy7C/+CQgXwXt+RUZBOaEIISCDijPxGD22zAZg==` |
- GitHub release: [`node-v0.7.1`](https://github.com/defense-humanites/libmorpheus/releases/tag/node-v0.7.1),
  published at 12:37 UTC with the four tarballs npm serves and `SHA256SUMS`.
  The repository's latest release stays `v0.9.1`.
- Published npm smoke test: [passed](https://github.com/defense-humanites/libmorpheus/actions/runs/51059377977).
- Check from npm, under Node.js 22: `@libmorpheus/node@0.7.1` installs
  `@libmorpheus/data` 0.5.0 and the Linux x86-64 addon, which holds no instruction
  above the x86-64 baseline, and `libmorpheus-native` acquires the `v0.9.1`
  archive. Over the corrected data, with both indexes:
  - δίδωμι generates 3,317 records, καταβάλλω 6,605 and λύω 2,233; an exhaustive
    request gives 3,811, 11,655 and 2,305;
  - `le/gw` gives the forms of `le/gw2`, and `dico` those of `dico#1` and `dico#2`;
  - *ferrem* is under `fero`, and *redeunt* under `redeo`;
  - the first verses of the Iliad and of the Aeneid are scanned rightly;
  - a made-up Latin word of 28 bytes takes 0.02 s;
  - `createContext()` refuses the language `NaN`.
