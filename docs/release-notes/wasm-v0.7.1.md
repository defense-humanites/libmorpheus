<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/wasm` 0.7.1 — compiled from libmorpheus 0.10.0 (C ABI 2) with Emscripten 4.0.15. Contains no linguistic data. Corrects 0.7.0 for bundlers.

- **`createMorpheus()` works in the production build of Vite, webpack, and Rollup** with `@web/rollup-plugin-import-meta-assets`. It failed with HTTP 404 on `morpheus.wasm`, which the bundler had renamed. If you copied the module among your static files and gave `moduleUrl` for this reason, you can remove both; they still work.
- `moduleUrl` works with webpack too.
- webpack needs `resolve: { fallback: { module: false } }`, and esbuild `--external:module` with `moduleUrl`.

No analysis, paradigm or scansion changes.

Install: `npm install @libmorpheus/wasm@0.7.1` · `npx jsr add @libmorpheus/wasm@0.7.1`

Assets: `morpheus.mjs`, `morpheus.wasm` and `SHA256SUMS`.

Release decision: [release-wasm-0.7.1.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-wasm-0.7.1.md)
