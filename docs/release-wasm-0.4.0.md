<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# WebAssembly binding 0.4.0 release decision

Version 0.4.0 of the WebAssembly binding compiles libmorpheus 0.7.0, C ABI 2,
with Emscripten 4.0.15. It supersedes 0.3.0 for the corrected analyses of
0.7.0, and reads capitalized words in lowercase by default. This document
records the intended contract; its last section will record the publication.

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
an unchanged runtime. After publication, the maintainer exercises the
package from JSR itself and records the result here.
