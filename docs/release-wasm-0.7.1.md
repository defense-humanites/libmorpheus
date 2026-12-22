<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# WebAssembly binding 0.7.1 release decision

Version 0.7.1 of the WebAssembly binding compiles libmorpheus 0.10.0, C ABI 2,
with Emscripten 4.0.15, as 0.7.0 does. It corrects the facade alone. This document
records the intended contract and, in its last section, the publication.

## Why a new version

- **`createMorpheus()` works in the production build of a bundler** (#270). It
  derived the address of `morpheus.wasm` from that of `morpheus.mjs`; a bundler
  renames both, and the page received HTTP 404. The address is now written in full,
  which Vite, webpack, and Rollup with `import-meta-assets` follow.
- **`moduleUrl` works with webpack**, which took it for a module of the bundle.

The patch version follows the project's rule: no result changes, and no program
that worked has to change. `moduleUrl`, `factory`, `wasmModule` and
`moduleOptions` keep their meaning.

Two bundlers need a setting of their own, since Emscripten's loader imports
`module`, from Node.js: `resolve.fallback: { module: false }` for webpack, and
`--external:module` for esbuild. esbuild does not follow the addresses either, and
still needs `moduleUrl`.

## Contracts

Distribution and licensing contracts are unchanged from
[0.4.0](release-wasm-0.4.0.md): one npm and JSR package, the Emscripten
loader and module built in the pinned `emsdk` container and reproduced byte
for byte by the publication workflow, the facade, its types, and no
linguistic data. The runtime has not changed since `v0.10.0`: the loader and the
module are expected to have the digests of
[0.7.0](release-wasm-0.7.0.md#publication-record). The data and indexes of
`@libmorpheus/data` 0.5.0 stay valid.

## Qualification and publication

As for 0.7.0, with these steps:

1. Tagged Linux CI and the WebAssembly qualification pass on the exact commit.
2. The workflow rebuilds the module in the pinned container, and the rebuild
   must reproduce the qualified one.
3. It tests the facade from an `npm pack` tarball.
4. It publishes to npm through OIDC with provenance, and to JSR.
5. It creates a pre-release with `morpheus.mjs`, `morpheus.wasm` and
   `SHA256SUMS`, from `docs/release-notes/wasm-v0.7.1.md`.

`v0.10.0` is published, on an ancestor with an unchanged runtime.

## Publication record

Pending.
