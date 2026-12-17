<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/node` 0.5.0 — Node-API binding; acquires native libmorpheus 0.7.0 (C ABI 2) and depends on `@libmorpheus/data` 0.3.1.

- **Analysis is corrected for common words.** A capitalized Latin word is also read in lowercase (*Verbum*, INIVRIA), and ordinary Greek forms are no longer given to one dialect (ὁρῶντες, ἡμέραι). See the notes of libmorpheus 0.7.0. Generation is unchanged.
- `generate()` refuses a filter that is not one of the numeric values: `NaN` gave every form.
- A second `close()` waits for the queued work like the first, and the types allow `using` and `await using`.
- `libmorpheus-data --languages` keeps only the languages named, without `--subset runtime` too.

Install: `npm install @libmorpheus/node@0.5.0`, then `npx libmorpheus-setup --dataset perseids`. When you update, acquire the native library again in a new directory; your data can be kept.

Assets: the four npm tarballs (`@libmorpheus/node` and its three platform addon packages) and `SHA256SUMS`.

Release decision: [release-node-0.5.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-node-0.5.0.md)
