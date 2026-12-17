<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# WebAssembly binding 0.4.0 release decision

Version 0.4.0 of the WebAssembly binding compiles libmorpheus 0.7.0, C ABI 2,
with Emscripten 4.0.15. It supersedes 0.3.0 for the corrected analyses of
0.7.0, and reads capitalized words in lowercase by default. This document
records the intended contract and, in its last section, the publication.

## Why a new version

The module shares the runtime of native 0.7.0
([release-0.7.0.md](release-0.7.0.md)), whose corrections reach WebAssembly
users unchanged. The facade changes too:

- **`strictCase` defaults to `false`** (#126), as in the Python and Node.js
  packages and the C library. `analyze("*lo/gos")` gives `lo/gos`; it gave
  nothing. Pass `{ strictCase: true }` to keep the former results.
  `analyzeCompat()` is unchanged.
- `createMorpheus()` rejects when the module cannot be instantiated; its
  promise stayed pending (#145).
- `writeStemlib()` takes any iterable of entries; it wrote nothing for an
  iterator (#146).
- `mountDirectory()` throws a `MorpheusError` that names the directory and the
  reason; its error had no message (#147).
- `generate()` refuses a filter that is not one of the numeric values; it
  ignored `{ tense: "present" }` (#148).
- `fetchStemlib()` takes an address relative to the page or the worker.
- `@libmorpheus/wasm/module` has types on npm, and the type of a context
  declares its dispose method, for `using` (#152).

The minor version follows the project's rule within 0.x: results change for
callers that give no option.

## Contracts

Distribution and licensing contracts are unchanged from
[0.3.0](release-wasm-0.3.0.md): one npm and JSR package, the Emscripten
loader and module built in the pinned `emsdk` container and reproduced byte
for byte by the publication workflow, the facade, its types, and no
linguistic data. Generation returns the same records as 0.3.0, over the same
index, which `@libmorpheus/data` 0.3.0 and 0.3.1 both prepare.

## Qualification and publication

As for 0.3.0, with these steps:

1. Tagged Linux CI and the WebAssembly qualification pass on the exact commit.
2. The workflow rebuilds the module in the pinned container, and the rebuild
   must reproduce the qualified one.
3. It tests the facade from an `npm pack` tarball.
4. It publishes to npm through OIDC with provenance, and to JSR.
5. It creates a pre-release with `morpheus.mjs`, `morpheus.wasm` and
   `SHA256SUMS`, from `docs/release-notes/wasm-v0.4.0.md`.

The `v0.7.0` tag must exist first, on the same commit or on an ancestor with
an unchanged runtime.

## Publication record

- Tag: `wasm-v0.4.0`, created by the maintainer on 2026-12-17 on
  `9c0ac2e0710a2735267b7e7c8610827de60a4097`, after
  [`v0.7.0`](release-0.7.0.md) was published. That commit descends from the
  one of `v0.7.0`, with an unchanged runtime: it adds the documentation site.
- Tagged qualification: [Linux CI](https://github.com/defense-humanites/libmorpheus/actions/runs/50106516251)
  and [WebAssembly](https://github.com/defense-humanites/libmorpheus/actions/runs/50106516199),
  both passed at their first attempt.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50106516074).
  - The rebuilt module reproduced the qualified artifact byte for byte.
  - npm accepted the version: `latest` is now `0.4.0`, with tarball
    integrity
    `sha512-OEjjL0k6QwRfkrbfYXFGGOMZjr4p3P9U3+IHJs8TL+LRgHU27M9bsnY4xdTFlnXXNnkM+2pvneIiJ2PsKRLPtQ==`.
  - JSR accepted the version.
  - The [`wasm-v0.4.0` pre-release](https://github.com/defense-humanites/libmorpheus/releases/tag/wasm-v0.4.0)
    carries the module files.
- Module digests (`SHA256SUMS`):
  `bb65479194fb70c16d1bec17cc2ceba62e01ebed196e6cf7f5220e63fc232851`
  (`morpheus.mjs`),
  `8cffdc3aa57d60a09d631de3cda530b122ad8d31d444a7e8f57348d4c30e0533`
  (`morpheus.wasm`). The npm package holds the same two files.
- npm check: `@libmorpheus/wasm@0.4.0` installed from npm reports
  WebAssembly 0.4.0 and native 0.7.0. It was run over the two stem libraries
  and the index that `@libmorpheus/data` 0.3.1 prepares (`8ba328ca…`):
  - without options, *Verbum* and VERBVM give *verbum*, and VOLVIT gives
    *volo* and *volvo*; with `strictCase`, *Verbum* gives nothing;
  - δίδωμι generates 3,317 records, with `skippedRecords` 1, and καταβάλλω
    5,825, 3,040 with `excludePreverbVariants`, as native 0.7.0 does.
- JSR end-to-end check: to be done by the maintainer, from
  `@libmorpheus/wasm@0.4.0` as JSR serves it, and recorded here.
