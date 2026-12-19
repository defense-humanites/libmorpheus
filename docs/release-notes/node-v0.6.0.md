<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/node` 0.6.0 — Node-API binding; acquires native libmorpheus 0.8.0 (C ABI 2) and depends on `@libmorpheus/data` 0.4.0.

- **More words are found.** A word followed by a question mark had no analysis (`nostra?`, `lo/gos?`), nor had most capitalized Greek words after a quotation mark. Latin inscription capitals such as EVACVATVR are read. If you analyzed texts with these marks left in the words, run the analysis again.
- **The data are corrected when they are acquired**: Ἀπόλλων, *obses*, *itur* and other words had no analysis. `--no-corrections` keeps the data as published.
- The late and poetic marks of a Greek form are given dialect by dialect.
- `generate()` fails when a data file cannot be read, instead of returning a part of the paradigm. `MorpheusOption.Quick` leaves out the verbs without augment too.

Install: `npm install @libmorpheus/node@0.6.0`, then `npx libmorpheus-setup --dataset alpheios --with-gener`. When you update, acquire the native library and the data again in new directories. Your former data still work, without the corrections. If you store lemma names, some Greek compound verbs change theirs (`e)kde/rw`, no longer `e)k-de/rw`).

Assets: the four npm tarballs (`@libmorpheus/node` and its three platform addon packages) and `SHA256SUMS`.

Release decision: [release-node-0.6.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-node-0.6.0.md)
