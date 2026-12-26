<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# WebAssembly binding 0.8.0 release decision

Version 0.8.0 of the WebAssembly binding compiles libmorpheus 0.11.0, C ABI 2,
with Emscripten 4.0.15. It supersedes 0.7.1. This document records the intended
contract and, in its last section, the publication.

## Why a new version

- The module shares the runtime of native 0.11.0
  ([release-0.11.0.md](release-0.11.0.md)): with `ignoreAccents`, Greek words are found
  without their breathing; Latin ones are found with *u* for *v*; flags and regions say more; generation gives
  ἀμφέβαλε, and leaves out forms that analysis does not read.
- `MorpheusAnalysisOption` is the name of the options of `analyze()` (#229), like
  `MorpheusCompatFlag` for those of `analyzeCompat()`. `MorpheusOption` is deprecated, and stays
  as another name of the same object until the next major version.
- `Morpheus.requiredFiles()` lists `stemsrc/vbs.cmp.ml`, without which a stem library is now
  refused when it opens (#290). A program that chooses the files that it loads must have it;
  those that `@libmorpheus/data` writes do.
- `analyzeCompat()` and `MorpheusCompatFlag` are deprecated (#329), without any change.

The minor version follows the project's rule within 0.x: labels and paradigms change for
callers that give no option. The records of `analyze()`, `generate()` and `scan()` keep their
form.

## Contracts

Distribution and licensing contracts are unchanged from
[0.4.0](release-wasm-0.4.0.md): one npm and JSR package, the Emscripten
loader and module built in the pinned `emsdk` container and reproduced byte
for byte by the publication workflow, the facade, its types, and no
linguistic data. The data and indexes of `@libmorpheus/data` 0.6.0 are current, and those
of 0.5.0 stay valid.

## Qualification and publication

As for 0.7.1, with these steps:

1. Tagged Linux CI and the WebAssembly qualification pass on the exact commit.
2. The workflow rebuilds the module in the pinned container, and the rebuild
   must reproduce the qualified one.
3. It tests the facade from an `npm pack` tarball.
4. It publishes to npm through OIDC with provenance, and to JSR.
5. It creates a pre-release with `morpheus.mjs`, `morpheus.wasm` and
   `SHA256SUMS`, from `docs/release-notes/wasm-v0.8.0.md`.

The `v0.11.0` tag must exist first, on the same commit or on an ancestor with
an unchanged runtime.

## Publication record

- Tag: `wasm-v0.8.0`, created by the maintainer on 2026-12-26 on
  `b44d010104ad1375f1a1e6091fcba28107758b7e`, the commit of `v0.11.0`.
- Tagged qualification: [Linux CI](https://github.com/defense-humanites/libmorpheus/actions/runs/51969345993)
  and [WebAssembly](https://github.com/defense-humanites/libmorpheus/actions/runs/51969345996),
  both passed at their first attempt.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51969345989).
  - npm accepted the version, with tarball integrity
    `sha512-QOkDOBTLKka3fmHg6qF2bHsk9Zj46ISkcQFF0/id3rPMzvYfVeDkUHVoPbsU359Em7F0cVnNqBa4HKueONHrPg==`.
  - The [`wasm-v0.8.0` pre-release](https://github.com/defense-humanites/libmorpheus/releases/tag/wasm-v0.8.0)
    carries the module files.
- Module digests (`SHA256SUMS`):
  `9ab218c00ee40f2f08b0356da1bbc3561ed6efada80a9107eb876e43967ab095`
  (`morpheus.mjs`),
  `09d265732e387853631864141762650cafdb735dc33d8a4d12580cd7ce3c4284`
  (`morpheus.wasm`). The npm package holds the same two files.
- npm check, under Node.js 22: `@libmorpheus/wasm@0.8.0` installed from npm reports
  WebAssembly 0.8.0 and native 0.11.0, and gives the counts of
  [release-0.11.0.md](release-0.11.0.md#publication-record).
- JSR end-to-end check: to be done by the maintainer, from
  `@libmorpheus/wasm@0.8.0` as JSR serves it, and recorded here.
