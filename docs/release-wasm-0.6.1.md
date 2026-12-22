<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# WebAssembly binding 0.6.1 release decision

Version 0.6.1 of the WebAssembly binding compiles libmorpheus 0.9.1, C ABI 2,
with Emscripten 4.0.15. It supersedes 0.6.0. This document records the intended
contract and, in its last section, the publication.

## Why a new version

- The module shares the runtime of native 0.9.1
  ([release-0.9.1.md](release-0.9.1.md)): a short Latin word can no longer keep
  the thread busy for minutes, which in a browser froze the page.
- `fetchStemlib()` and `writeStemlib()` refuse a path that leaves the root of the
  data, and `fetchStemlib()` one that leaves the given address. A query in that
  address is left out.
- `analyze()` and `analyzeCompat()` throw a `RangeError` for flags out of range,
  such as `1n << 64n`, and no longer take them for none.
- With `MorpheusCompatFlag.EndingIndex`, `analyzeCompat()` gives a word without
  inflection no longer the features of the word before it.

The version is a patch: the analyses of real words and the generated forms are
those of 0.6.0, and the facade has the same functions. A program that passed such
a path or such flags now gets an error.

## Contracts

Distribution and licensing contracts are unchanged from
[0.4.0](release-wasm-0.4.0.md): one npm and JSR package, the Emscripten
loader and module built in the pinned `emsdk` container and reproduced byte
for byte by the publication workflow, the facade, its types, and no
linguistic data. The data and indexes of `@libmorpheus/data` 0.5.0 stay valid.

## Qualification and publication

As for 0.6.0, with these steps:

1. Tagged Linux CI and the WebAssembly qualification pass on the exact commit.
2. The workflow rebuilds the module in the pinned container, and the rebuild
   must reproduce the qualified one.
3. It tests the facade from an `npm pack` tarball.
4. It publishes to npm through OIDC with provenance, and to JSR.
5. It creates a pre-release with `morpheus.mjs`, `morpheus.wasm` and
   `SHA256SUMS`, from `docs/release-notes/wasm-v0.6.1.md`.

The `v0.9.1` tag must exist first, on the same commit or on an ancestor with
an unchanged runtime.

## Publication record

Pending.
