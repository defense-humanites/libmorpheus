<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/wasm` 0.4.0 — compiled from libmorpheus 0.7.0 (C ABI 2) with Emscripten 4.0.15. Contains no linguistic data.

- **Results change without options**: `analyze()` now reads a capitalized word in lowercase too, as the other packages do. Pass `{ strictCase: true }` to keep the former results.
- Analysis is corrected for common Latin and Greek words: see the notes of libmorpheus 0.7.0. Generation is unchanged.
- `createMorpheus()` rejects when the module cannot be instantiated, `writeStemlib()` takes any iterable, `mountDirectory()` explains its failures, and `fetchStemlib()` takes a relative address.
- `generate()` refuses a filter given by name, such as `{ tense: "present" }`, which it used to ignore.

Install: `npm install @libmorpheus/wasm@0.4.0` · `npx jsr add @libmorpheus/wasm@0.4.0`

Assets: `morpheus.mjs`, `morpheus.wasm` and `SHA256SUMS`.

Release decision: [release-wasm-0.4.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-wasm-0.4.0.md)
