<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# WebAssembly binding 0.6.0 release decision

Version 0.6.0 of the WebAssembly binding compiles libmorpheus 0.9.0, C ABI 2,
with Emscripten 4.0.15. It supersedes 0.5.0 for the scansion and the
generation of 0.9.0. This document records the intended contract and, in its
last section, the publication.

## Why a new version

The module shares the runtime of native 0.9.0
([release-0.9.0.md](release-0.9.0.md)). What it brings here:

- `scan()` on a context (#227), with the options `meter`, `resultLimit` and
  `spellingOnly`. Like the rest of the facade, it gives the numeric codes of
  the C ABI, which `MorpheusMeter`, `MorpheusQuantity`, `MorpheusEvidence`,
  `MorpheusWeight` and `MorpheusSyllableFlag` name. Each scansion has its
  `pattern`, the signs of `scando`. Given an earlier module through
  `moduleUrl`, the facade still opens it, and `scan()` alone throws an invalid
  argument.
- `generate()` on a Latin context, from the index `Latin/gener.index` that
  `@libmorpheus/data` 0.5.0 prepares. It threw an invalid argument.
- Greek generation gives the homographs that the data number, and more of
  the forms that texts have. The option `exhaustive` adds all that analysis
  recognizes, with the flag `mixed-dialects` (bit 84 of `morphFlags`).

Analysis gives the same records as 0.5.0 over the same data.

The minor version follows the project's rule within 0.x: results change for
callers that give no option, here those of a generation by a name without a
number, and the facade gains functions.

## Contracts

Distribution and licensing contracts are unchanged from
[0.4.0](release-wasm-0.4.0.md): one npm and JSR package, the Emscripten
loader and module built in the pinned `emsdk` container and reproduced byte
for byte by the publication workflow, the facade, its types, and no
linguistic data. Greek generation reads the indexes that `@libmorpheus/data`
prepares from 0.3.0, and gives all its forms over the one of 0.5.0
(`b3e0f813…`). Latin generation needs the Latin index of 0.5.0; without it,
`generate()` throws `StemlibError`.

## Qualification and publication

As for 0.5.0, with these steps:

1. Tagged Linux CI and the WebAssembly qualification pass on the exact commit.
2. The workflow rebuilds the module in the pinned container, and the rebuild
   must reproduce the qualified one.
3. It tests the facade from an `npm pack` tarball.
4. It publishes to npm through OIDC with provenance, and to JSR.
5. It creates a pre-release with `morpheus.mjs`, `morpheus.wasm` and
   `SHA256SUMS`, from `docs/release-notes/wasm-v0.6.0.md`.

The `v0.9.0` tag must exist first, on the same commit or on an ancestor with
an unchanged runtime.

## Publication record

- Tag: `wasm-v0.6.0`, created by the maintainer on 2026-12-21 on
  `69658e7beb51e8c2c2683ab17eb51b8dde488604`, the commit of
  [`v0.9.0`](release-0.9.0.md), once it was published.
- Tagged qualification: [Linux CI](https://github.com/defense-humanites/libmorpheus/actions/runs/50885111868)
  and [WebAssembly](https://github.com/defense-humanites/libmorpheus/actions/runs/50885112111),
  both passed at their first attempt.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50885112094).
  - The rebuilt module reproduced the qualified artifact byte for byte.
  - npm accepted the version: `latest` is now `0.6.0`, with tarball
    integrity
    `sha512-hFRr9zhcqEPaFPMOkpLiguQygHb9+buIji3mvZTfdMfrIK+GK52WxY4GFKfyyWvoNxKkRAkh1wvdJtfm2X/utQ==`.
  - JSR accepted the version.
  - The [`wasm-v0.6.0` pre-release](https://github.com/defense-humanites/libmorpheus/releases/tag/wasm-v0.6.0)
    carries the module files.
- Module digests (`SHA256SUMS`):
  `6af6b99b6d0a3fc9d3402700ed12518ae7f400d542da34e385f1ce0e0d8d0a77`
  (`morpheus.mjs`),
  `3671d7466c5c4173fd0d200ef667ec8c42e6d67378d2240af1a1ff9c85cd9d6d`
  (`morpheus.wasm`). The npm package holds the same two files.
- npm check: `@libmorpheus/wasm@0.6.0` installed from npm reports
  WebAssembly 0.6.0 and native 0.9.0. Over the corrected data of both languages,
  it gives the same counts, lemmas and scansions as the native library in
  [release-0.9.0.md](release-0.9.0.md#publication-record).
- JSR end-to-end check: to be done by the maintainer, from
  `@libmorpheus/wasm@0.6.0` as JSR serves it, and recorded here.
