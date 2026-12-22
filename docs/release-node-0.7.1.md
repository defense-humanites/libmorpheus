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

Pending.
