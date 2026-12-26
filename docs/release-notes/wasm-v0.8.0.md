<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/wasm` 0.8.0 — compiled from libmorpheus 0.11.0 (C ABI 2) with Emscripten 4.0.15. Contains no linguistic data. More words are read, and generated forms are closer to what analysis reads.

- `ignoreAccents` also finds Greek words without their breathing: `*aqhnai`, `*ellas`, `en` as ἐν.
- More Latin spellings are read: `ceruical`, `exultate`, `comedit`. `conedit`, in *con-*, is no longer read.
- Most Greek readings that change gain a flag, and a few lose a wrong one. In Latin, more compounds have `has-preverb` on none of their generated forms: do not use it to find the compounds. If you filter by a flag, read [what the flags do not say](https://github.com/defense-humanites/libmorpheus/blob/main/docs/public-api.md#what-the-flags-do-not-say). The geographic region is no longer always empty.
- `generate()` gives ἀμφέβαλε and the other elided forms of ἀμφί, and leaves out forms that `analyze()` does not read.
- **`MorpheusAnalysisOption`** is the new name of `MorpheusOption`, which still works.
- `analyzeCompat()` is deprecated, and unchanged: use `analyze()`.
- Data already prepared stay valid; take those of `@libmorpheus/data` 0.6.0.
- A stem library without `stemsrc/vbs.cmp.ml` is refused when it opens. If you choose the files that you load, add this one to the others: `Morpheus.requiredFiles()` now lists it, but gives only the files that are checked at the opening, and the other files are needed too.

Install: `npm install @libmorpheus/wasm@0.8.0` · `npx jsr add @libmorpheus/wasm@0.8.0`

Assets: `morpheus.mjs`, `morpheus.wasm` and `SHA256SUMS`.

Release decision: [release-wasm-0.8.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-wasm-0.8.0.md)
