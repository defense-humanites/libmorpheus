<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/node` 0.7.0 — Node-API binding; acquires native libmorpheus 0.9.0 (C ABI 2) and depends on `@libmorpheus/data` 0.5.0.

- **Scansion** (experimental): `scan()` judges the syllables of a Greek or Latin text, and scans a hexameter, a pentameter or an iambic trimeter (`MorpheusMeter`).
- **Latin generation** (experimental): `generate()` works on a Latin context, with the index that `npx libmorpheus-data --dataset perseids --with-gener` prepares.
- **Greek generation**: a name without a number gives all the homographs that the data number (`le/gw` gave nothing), and the default gives more of the forms that texts have. The option `exhaustive` adds all that analysis recognizes, with the flag `mixed-dialects`.
- **The Latin data are corrected further** when they are acquired: *ferrem* is a subjunctive, and *redeunt* is under `redeo`.

Install: `npm install @libmorpheus/node@0.7.0`, then `npx libmorpheus-setup --dataset alpheios --with-gener`. When you update, acquire the native library and the data again in new directories. Analysis gives the same records over the same data. If you store Latin lemma names, some compounds change theirs.

Assets: the four npm tarballs (`@libmorpheus/node` and its three platform addon packages) and `SHA256SUMS`.

Release decision: [release-node-0.7.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-node-0.7.0.md)
