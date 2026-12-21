<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/data` 0.5.0 — downloads and verifies a pinned upstream Morpheus stemlib; contains no linguistic data. Same revisions as 0.4.0, with the Latin generation index and more corrections.

- **Latin generation index**: `--dataset perseids --with-gener` prepares `Latin/gener.index`, which native libmorpheus 0.9.0 reads.
- **The Latin data are corrected further**: the imperatives *amator* and *amantor*, *ferrem* as a subjunctive, *natus* under *nascor*; compounds have their name (*redeunt* is `redeo`, no longer `re-eo#1`), and *divisa* is no longer a form of *divisor*.
- **The Greek generation index changes**: the compounds of ἵημι gain their forms. With native 0.8.0, keep the index of 0.4.0, which it reads as intended.
- Acquire the data again to get the corrections, with `--with-gener` for generation. If you store Latin lemma names, some compounds change theirs.

Install: `npx @libmorpheus/data@0.5.0 --help` · `deno add jsr:@libmorpheus/data@0.5.0`

Assets: the npm tarball and `SHA256SUMS`.

Release decision: [release-data-0.5.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-data-0.5.0.md)
