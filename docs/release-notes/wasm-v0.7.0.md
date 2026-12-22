<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/wasm` 0.7.0 — compiled from libmorpheus 0.10.0 (C ABI 2) with Emscripten 4.0.15. Contains no linguistic data. Faster, with names for the codes.

- **`@libmorpheus/wasm/names`** gives the names of the Node.js package in place of the codes: `greek.analyze("e)/lusa").map(nameMorpheusAnalysis)`. It has the constants for the filters of `generate()` too, such as `MorpheusTense.Aorist`.
- Analysis and generation are faster, as in native 0.10.0.
- `generate()` with a dialect no longer misses forms: there was no unaugmented ἔχον in Ionic. A form may come again, in its other dialects.
- A few Greek analyses change their dialects (ἐπανίσταται, κατελεῖν). None is added or lost without an option of dialect.

Install: `npm install @libmorpheus/wasm@0.7.0` · `npx jsr add @libmorpheus/wasm@0.7.0`

Assets: `morpheus.mjs`, `morpheus.wasm` and `SHA256SUMS`.

Release decision: [release-wasm-0.7.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-wasm-0.7.0.md)
