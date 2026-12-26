<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/wasm` 0.8.0 — compiled from libmorpheus 0.11.0 (C ABI 2) with Emscripten 4.0.15. Contains no linguistic data. More words are read, and generated forms are closer to what analysis reads.

- `ignoreAccents` also finds Greek words without their breathing: `*aqhnai`, `*ellas`, `en` as ἐν.
- More Latin spellings are read: `ceruical`, `exultate`, `comedit`.
- Flags are more complete, and the geographic region is no longer always empty.
- `generate()` gives ἀμφέβαλε and the other elided forms of ἀμφί, and leaves out forms that `analyze()` does not read.
- **`MorpheusAnalysisOption`** is the new name of `MorpheusOption`, which still works.
- A stem library without `stemsrc/vbs.cmp.ml` is refused when it opens. If you choose the files that you load, take those of `Morpheus.requiredFiles()`, which now lists it.

Install: `npm install @libmorpheus/wasm@0.8.0` · `npx jsr add @libmorpheus/wasm@0.8.0`

Assets: `morpheus.mjs`, `morpheus.wasm` and `SHA256SUMS`.

Release decision: [release-wasm-0.8.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-wasm-0.8.0.md)
