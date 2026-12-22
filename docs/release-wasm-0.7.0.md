<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# WebAssembly binding 0.7.0 release decision

Version 0.7.0 of the WebAssembly binding compiles libmorpheus 0.10.0, C ABI 2,
with Emscripten 4.0.15. It supersedes 0.6.1. This document records the intended
contract and, in its last section, the publication.

## Why a new version

- The module shares the runtime of native 0.10.0
  ([release-0.10.0.md](release-0.10.0.md)): analysis and generation are faster, a
  request for a dialect no longer misses forms, and labels of dialect are
  corrected.
- `@libmorpheus/wasm/names` (#247) is a new entry of the package.
  `nameMorpheusAnalysis()`, `nameMorpheusGeneration()` and
  `nameMorpheusScansion()` give a record the names and the fields of the Node.js
  binding; `hasMorpheusMorphFlag()` tests a flag by name; `MorpheusTense`,
  `MorpheusCase` and the others serve the filters of `generate()`. The file imports
  nothing: a program that keeps the codes does not load it.

The minor version follows the project's rule within 0.x: labels and paradigms
change for callers that give no option, and the package gains an entry. The records
of `analyze()`, `generate()` and `scan()` keep their form.

## Contracts

Distribution and licensing contracts are unchanged from
[0.4.0](release-wasm-0.4.0.md): one npm and JSR package, the Emscripten
loader and module built in the pinned `emsdk` container and reproduced byte
for byte by the publication workflow, the facade, its types, and no
linguistic data. The data and indexes of `@libmorpheus/data` 0.5.0 stay valid.

## Qualification and publication

As for 0.6.1, with these steps:

1. Tagged Linux CI and the WebAssembly qualification pass on the exact commit.
2. The workflow rebuilds the module in the pinned container, and the rebuild
   must reproduce the qualified one.
3. It tests the facade from an `npm pack` tarball.
4. It publishes to npm through OIDC with provenance, and to JSR.
5. It creates a pre-release with `morpheus.mjs`, `morpheus.wasm` and
   `SHA256SUMS`, from `docs/release-notes/wasm-v0.7.0.md`.

The `v0.10.0` tag must exist first, on the same commit or on an ancestor with
an unchanged runtime.

## Publication record

- Tag: `wasm-v0.7.0`, created by the maintainer on 2026-12-22 on
  `1df6b882ed5a62e0f706f18bd08919dd3e394245`, the commit of
  [`v0.10.0`](release-0.10.0.md), once it was published.
- Tagged qualification: [Linux CI](https://github.com/defense-humanites/libmorpheus/actions/runs/51114419463)
  and [WebAssembly](https://github.com/defense-humanites/libmorpheus/actions/runs/51114419499),
  both passed at their first attempt.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51114419434).
  - The rebuilt module reproduced the qualified artifact byte for byte.
  - npm accepted the version: `latest` is now `0.7.0`, with tarball
    integrity
    `sha512-cqKSptpplwZvnAQrKiF9jhpLutXyjh2KQ4j8tNd4SnAy0+1uYPee5To2ya40qsCtB/fUNSlJ30/XKDIK/X1bHQ==`.
    It served the version about a minute and a half after the workflow had ended.
  - JSR accepted the version.
  - The [`wasm-v0.7.0` pre-release](https://github.com/defense-humanites/libmorpheus/releases/tag/wasm-v0.7.0)
    carries the module files.
- Module digests (`SHA256SUMS`):
  `210d7da2e53ceffadb7d3cfd41d7f094ed0f056813ff1a4a862f54fdfa06dc77`
  (`morpheus.mjs`),
  `0b7edde641193ba095696a270fbb9903cc967063176d52b0d93cef96857122e4`
  (`morpheus.wasm`). The npm package holds the same two files.
- npm check: `@libmorpheus/wasm@0.7.0` installed from npm reports
  WebAssembly 0.7.0 and native 0.10.0. It gives the counts of the native library
  in [release-0.10.0.md](release-0.10.0.md#publication-record), and as many analyses
  of 6,350 Greek forms. With `@libmorpheus/wasm/names`, ἔλυσα is an aorist
  indicative, and ἔχω has its Ionic ἔχον without augment.
- JSR end-to-end check: to be done by the maintainer, from
  `@libmorpheus/wasm@0.7.0` as JSR serves it, and recorded here.
