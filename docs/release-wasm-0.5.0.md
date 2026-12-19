<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# WebAssembly binding 0.5.0 release decision

Version 0.5.0 of the WebAssembly binding compiles libmorpheus 0.8.0, C ABI 2,
with Emscripten 4.0.15. It supersedes 0.4.0 for the corrected analyses of
0.8.0. This document records the intended contract and, in its last section,
the publication.

## Why a new version

The module shares the runtime of native 0.8.0
([release-0.8.0.md](release-0.8.0.md)), whose corrections reach WebAssembly
users unchanged. Those that matter most here:

- a word followed by a question mark, or a Greek one after a quotation mark
  or a bracket, has its analyses;
- a Greek form has the late and poetic marks of each dialect apart;
- Latin inscription capitals such as EVACVATVR are read;
- `quick` leaves out the verbs without augment too;
- `generate()` throws when a data file cannot be read, instead of returning a
  part of the paradigm.

Two corrections of 0.8.0 change nothing here: the module already read letters
in the same way in every locale, and it has a file system of its own.

The facade does not change. The minor version follows the project's rule
within 0.x: results change for callers that give no option.

## Contracts

Distribution and licensing contracts are unchanged from
[0.4.0](release-wasm-0.4.0.md): one npm and JSR package, the Emscripten
loader and module built in the pinned `emsdk` container and reproduced byte
for byte by the publication workflow, the facade, its types, and no
linguistic data. Generation returns the same records as 0.4.0, over the same
index: the one that `@libmorpheus/data` 0.3.0 and 0.3.1 prepare, or the new
one of 0.4.0.

## Qualification and publication

As for 0.4.0, with these steps:

1. Tagged Linux CI and the WebAssembly qualification pass on the exact commit.
2. The workflow rebuilds the module in the pinned container, and the rebuild
   must reproduce the qualified one.
3. It tests the facade from an `npm pack` tarball.
4. It publishes to npm through OIDC with provenance, and to JSR.
5. It creates a pre-release with `morpheus.mjs`, `morpheus.wasm` and
   `SHA256SUMS`, from `docs/release-notes/wasm-v0.5.0.md`.

The `v0.8.0` tag must exist first, on the same commit or on an ancestor with
an unchanged runtime.

## Publication record

Pending.
