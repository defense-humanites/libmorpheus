<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/wasm` 0.6.1 — compiled from libmorpheus 0.9.1 (C ABI 2) with Emscripten 4.0.15. Contains no linguistic data. The analyses of real words and the generated forms are those of 0.6.0.

- A short made-up Latin word no longer keeps the thread busy for minutes. Upgrade if you analyze Latin words from anyone.
- `fetchStemlib()` and `writeStemlib()` refuse a path that leaves the root of the data or the given address.
- `analyze()` and `analyzeCompat()` throw a `RangeError` for flags out of range, and no longer ignore them. With `MorpheusCompatFlag.EndingIndex`, a word without inflection no longer has the features of the word before it.

Install: `npm install @libmorpheus/wasm@0.6.1` · `npx jsr add @libmorpheus/wasm@0.6.1`

Assets: `morpheus.mjs`, `morpheus.wasm` and `SHA256SUMS`.

Release decision: [release-wasm-0.6.1.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-wasm-0.6.1.md)
