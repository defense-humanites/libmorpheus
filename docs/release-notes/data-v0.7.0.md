<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/data` 0.7.0 — downloads and verifies a pinned upstream Morpheus stemlib; contains no linguistic data. Same revisions as 0.6.0, with a few more corrections.

- **The Greek data of `alpheios` need native libmorpheus 0.11.0, or `@libmorpheus/wasm` 0.8.0** (the Node.js and Python packages, from 0.9.0). An earlier engine gives a few words a flag that belongs to another: τρίχα, "in three", the `dissimilation` of θρίξ. If you keep one, keep data 0.6.0 for Greek. The Latin data also work with native 0.10.0, which does not read *comedit* at all.
- **Greek**: 57 entries have the flag `apocope`, `dissimilation`, or `unaspirated-preverb`, which only generation gave: κάδ, ἀμβολή, τριχός. No lemma changes. If you ask for Homeric forms, a reading with `apocope` and no other dialect is now `homeric`.
- **Latin**: *comedit* is read under `comedo`, and no longer `con-edo#1`, and generation gives the forms of `comedo`. The *e* of *abiete*, *ariete* and *pariete* is short, and *aries* is masculine.
- **If you store lemma names**, look up `con-edo#1`, `ex-edo#1`, `amb-edo#1` and `inter-fundo#1` again: they are now `comedo`, `exedo`, `ambedo` and `interfundo`. Generation no longer takes `exedo#1`, `ambedo#1` or `interfundo#1` either.
- **The Latin generation index changes**, and the Greek one does not. Acquire the data again to get the corrections, with `--with-gener` for generation. For the Python package 0.9.0, prepare the Latin index with `npx @libmorpheus/data@0.6.0`: it refuses the new one.

Install: `npx @libmorpheus/data@0.7.0 --help` · `deno add jsr:@libmorpheus/data@0.7.0`

Assets: the npm tarball and `SHA256SUMS`.

Release decision: [release-data-0.7.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-data-0.7.0.md)
