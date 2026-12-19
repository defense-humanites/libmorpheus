<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/wasm` 0.5.0 — compiled from libmorpheus 0.8.0 (C ABI 2) with Emscripten 4.0.15. Contains no linguistic data.

- A word followed by a question mark has its analyses (`nostra?`), and so has a capitalized Greek word after a quotation mark or a bracket.
- Greek: the late and poetic marks are given dialect by dialect (χρυσέῃ is epic, and poetic in Ionic). Latin: inscription capitals such as EVACVATVR are read.
- `quick` leaves out the verbs without augment too: λίθου is only λίθος.
- `generate()` throws when a data file cannot be read, instead of returning a part of the paradigm.
- The functions and the data do not change.

Install: `npm install @libmorpheus/wasm@0.5.0` · `npx jsr add @libmorpheus/wasm@0.5.0`

Assets: `morpheus.mjs`, `morpheus.wasm` and `SHA256SUMS`.

Release decision: [release-wasm-0.5.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-wasm-0.5.0.md)
