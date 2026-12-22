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

- Tag: `wasm-v0.7.1`, created by the maintainer on 2026-12-22 on
  `7cdc51533e8d296dd8b48c7cd6e8afec198e4056`, the merge of this decision.
- Tagged qualification: [Linux CI](https://github.com/defense-humanites/libmorpheus/actions/runs/51167059894)
  and [WebAssembly](https://github.com/defense-humanites/libmorpheus/actions/runs/51167059792),
  both passed at their first attempt.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/51167059694).
  - The rebuilt module reproduced the qualified artifact byte for byte.
  - npm accepted the version: `latest` is now `0.7.1`, with tarball
    integrity
    `sha512-5ejA6O6eXRaDhDPDz1xSQBVI8XqX4oQ+c0m8t/2sCG29E0SQ9+CP/pzojyLY5+SIGBJrJeILboVJW2Qk3htyZQ==`.
  - JSR accepted the version.
  - The [`wasm-v0.7.1` pre-release](https://github.com/defense-humanites/libmorpheus/releases/tag/wasm-v0.7.1)
    carries the module files.
- Module digests (`SHA256SUMS`), those of 0.7.0:
  `210d7da2e53ceffadb7d3cfd41d7f094ed0f056813ff1a4a862f54fdfa06dc77`
  (`morpheus.mjs`),
  `0b7edde641193ba095696a270fbb9903cc967063176d52b0d93cef96857122e4`
  (`morpheus.wasm`). The npm package holds the same two files.
- npm check: `@libmorpheus/wasm@0.7.1` installed from npm reports
  WebAssembly 0.7.1 and native 0.10.0, and gives the counts of 0.7.0. The programs
  of the site's page “Browsers”, built with it by Vite 8, webpack 5, Rollup and
  esbuild, analyze *rosarum* in Chrome.
- JSR end-to-end check: to be done by the maintainer, from
  `@libmorpheus/wasm@0.7.1` as JSR serves it, and recorded here.
