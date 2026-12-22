<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Node.js binding 0.8.0 release decision

Version 0.8.0 of the Node.js binding declares native libmorpheus **0.10.0**
(C ABI 2) and keeps `@libmorpheus/data` **0.5.0**. It supersedes 0.7.1 for that
native release. This document records the intended contract and, in its last
section, the publication.

## Why a new version

- **Native 0.10.0** ([release-0.10.0.md](release-0.10.0.md)).
  - Greek is analyzed about three times as fast, Latin nearly twice, and
    generating the paradigms of many Greek lemmas takes a little less than half
    the time.
  - A generation request for a dialect no longer misses forms: with `ionic`, there
    was no unaugmented ἔχον. Such a form now comes again, in its other dialects,
    by default too.
  - An exhaustive request has every form of the default again. In Latin, leaving out
    the variants of a preverb no longer changes the flag `no-comparison` of the
    other forms, and 24 compounds change this flag by default.
  - Some Greek analyses change their dialects or the flag `unaspirated-preverb`
    (ἐπανίσταται, κατελεῖν). Without an option of dialect, none is added or lost.
  - `libmorpheus-native` and `libmorpheus-setup` acquire the `v0.10.0` archives.
- **`libmorpheus-setup --dataset perseids --with-gener`** (#240), and
  `setupMorpheus()` with these options, prepare the Latin data with the index that
  generation needs. They refused it.
- **The author of the packages** is named: npm showed none.

The minor version follows the project's rule within 0.x: labels and paradigms change
for callers that give no option. The functions are the same.

## Distribution, behavioral and licensing contracts

Unchanged from [0.7.1](release-node-0.7.1.md), except for the points above.
The data and the indexes prepared for 0.7.1 stay valid. The native library has to be
acquired again, in a new directory: installing the package does not replace it, and
0.8.0 opens native 0.9.1 without a warning, with its speed and its labels.

## Qualification and publication

As for 0.7.1, but for the first step:

1. The platform workflow passes with `package_artifacts` on the merge of this
   decision, before the tag. The run that qualified `v0.10.0` cannot serve, since
   the setup command has changed since.
2. Tagged Linux CI passes on the exact commit.
3. `node-release.yml` verifies that `v0.10.0` is published, and takes the three
   addons of the platform run.
4. It publishes the three platform packages before the facade, through npm OIDC
   with provenance.
5. It creates the `node-v0.8.0` GitHub release from
   `docs/release-notes/node-v0.8.0.md` and the tarballs npm serves.
6. It triggers the published npm smoke test.

`v0.10.0` must be published first, and the digests of its archives written with
`tools/pin-native-archives.py`.

## Publication record

- Platform qualification: [passed on `7df87b22`](https://github.com/defense-humanites/libmorpheus/actions/runs/51119169408)
  before the tag (Linux x86_64 and aarch64 glibc, macOS arm64, Alpine x86_64 and
  aarch64).
- Tag: `node-v0.8.0`, created by the maintainer on 2026-12-22 on
  `7df87b22eb8bd6a877599ffb3fa461b9bd50ee32`, the merge of this decision.
- Tagged Linux CI: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51122129923).
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51122129881),
  with the addons of the platform run above.
- Tarball integrities on npm:

  | Package | Integrity |
  | --- | --- |
  | `@libmorpheus/node` | `sha512-SNk/OTgAes9IUbMEQ6srrIe7rI1uejlGqahQnEMYEUhEexN+Tr7X0Pq22gB/1fSJzYQdJ2Iuoe5VJV1X64gVAg==` |
  | `node-darwin-arm64` | `sha512-biwGArTBZsIcpG9sYShpHkLTDDoknXlAyCXuDjTbghhfQww7LtNX4PwL2ZWrnDanOd7/b2Okc3rEaZ6FyZp8QQ==` |
  | `node-linux-arm64-gnu` | `sha512-HVcBWhRUq9t++ezVMY+XXc1zDceXbQWJuuM7O8Hlkg9E1iW30qQqMWYDKSULTQmhciouSEnOVyi5FIaArPm0gw==` |
  | `node-linux-x64-gnu` | `sha512-sKgIE+oWOwXDDdLA95Z/Px5qYsIWNBCGN/ldaMfSXjZoBdU9KwPUaVGQGxxfPiTdqgevvQM86ePafc/+DoXfzA==` |
- GitHub release: [`node-v0.8.0`](https://github.com/defense-humanites/libmorpheus/releases/tag/node-v0.8.0),
  published at 17:42 UTC with the four tarballs npm serves and `SHA256SUMS`.
  The repository's latest release stays `v0.10.0`.
- Published npm smoke test: [passed](https://github.com/defense-humanites/libmorpheus/actions/runs/51126301852).
- Check from npm, under Node.js 22: `@libmorpheus/node@0.8.0` installs the Linux
  x86-64 addon, which holds no instruction above the x86-64 baseline.
  `libmorpheus-setup` acquires the `v0.10.0` archive, and both datasets with their
  indexes (`b3e0f813…`, `a90c1f6f…`), Perseids with `--with-gener` too. Over them:
  - δίδωμι generates 3,322 records, καταβάλλω 6,673, λύω 2,233 and ἵημι 2,900; an
    exhaustive request gives 3,816, 11,723, 2,305 and 2,941;
  - ἔχω has its Ionic ἔχον without augment;
  - *redeunt* is under `redeo`, and *rosa* has 11 forms.
