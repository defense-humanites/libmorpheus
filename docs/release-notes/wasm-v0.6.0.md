<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/wasm` 0.6.0 — compiled from libmorpheus 0.9.0 (C ABI 2) with Emscripten 4.0.15. Contains no linguistic data.

- `scan()` judges the syllables of a Greek or Latin text, and scans a hexameter, a pentameter or an iambic trimeter (`MorpheusMeter`). It is experimental.
- `generate()` works on a Latin context, with the index that `@libmorpheus/data` 0.5.0 prepares.
- Greek: a name without a number gives all its homographs, and the default gives more of the forms that texts have. The option `exhaustive` adds all that analysis recognizes, with the flag `mixed-dialects` (bit 84).
- Analysis gives the same records as 0.5.0.

Install: `npm install @libmorpheus/wasm@0.6.0` · `npx jsr add @libmorpheus/wasm@0.6.0`

Assets: `morpheus.mjs`, `morpheus.wasm` and `SHA256SUMS`.

Release decision: [release-wasm-0.6.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-wasm-0.6.0.md)
