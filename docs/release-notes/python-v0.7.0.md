<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`libmorpheus` 0.7.0 for Python 3.11+ — `ctypes` binding; targets native libmorpheus 0.9.0 (C ABI 2). Qualified on Python 3.11, 3.14 and 3.15.

- **Scansion** (experimental): `scan()` judges the syllables of a Greek or Latin text, and scans a hexameter, a pentameter or an iambic trimeter (`Meter`, `ScansionOptions`).
- **Latin generation** (experimental): `generate()` works on a Latin context. Prepare its index with `npx @libmorpheus/data --dataset perseids --with-gener`, or install it with `--gener-index`.
- **Greek generation**: a name without a number gives all the homographs that the data number (`le/gw` gave nothing), and the default gives more of the forms that texts have. `GenerationOptions(exhaustive=True)` adds all that analysis recognizes, with the flag `mixed-dialects`.
- **The Latin data are corrected further** when they are acquired: *ferrem* is a subjunctive, and *redeunt* is under `redeo`.
- `--gener-index` takes the indexes that `@libmorpheus/data` 0.5.0 prepares, and refuses the former Greek one.

Install: `pip install libmorpheus==0.7.0`, then `libmorpheus-setup --dataset alpheios`. When you update, acquire the native library and the data again in new directories. Analysis gives the same records over the same data. If you store Latin lemma names, some compounds change theirs.

Assets: the universal wheel, the source distribution and `SHA256SUMS`.

Release decision: [release-python-0.7.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-python-0.7.0.md)
