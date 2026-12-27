<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`libmorpheus` 0.10.0 for Python 3.11+ — `ctypes` binding; targets native libmorpheus 0.11.0 (C ABI 2), as 0.9.0, and prepares the data of `@libmorpheus/data` 0.7.0. Qualified on Python 3.11, 3.14 and 3.15. Since 0.9.0, only the data change; from an earlier version, read [the notes of 0.9.0](https://github.com/defense-humanites/libmorpheus/releases/tag/python-v0.9.0) too.

- **Greek**: 57 entries have the flag `apocope`, `dissimilation`, or `unaspirated-preverb`, which only generation gave: κάδ, ἀμβολή, τριχός. No lemma changes. With `AnalysisOption.DIALECT_HOMERIC`, a reading with `apocope` and no other dialect is now `homeric`.
- **Latin**: *comedit* is read under `comedo`, and no longer `con-edo#1`, and generation gives the forms of `comedo`. The *e* of *abiete*, *ariete* and *pariete* is short, and *aries* is masculine.
- **If you store lemma names**, look up `con-edo#1`, `ex-edo#1`, `amb-edo#1` and `inter-fundo#1` again: they are now `comedo`, `exedo`, `ambedo` and `interfundo`. Generation no longer takes `conedo#1`, `exedo#1`, `ambedo#1` or `interfundo#1` either, and `con-edo` alone gives the other verb, `con-edo#2`, which *comedit* also keeps as a second reading.

Install: `pip install libmorpheus==0.10.0`, then `libmorpheus-setup --dataset alpheios`. When you update, acquire the data again, in new directories: `libmorpheus-data --dataset alpheios --output ./greek-data-0.7.0` for Greek, and `libmorpheus-data --dataset perseids --languages lat --output ./latin-data-0.7.0` for Latin. The package opens the former data without a warning, and without these corrections. For Latin generation, take data and index together, with `npx @libmorpheus/data@0.7.0 --dataset perseids --languages lat --with-gener --output ./latin-data-0.7.0`: `--gener-index` refuses the former index. That of Greek is the one of 0.9.0. The native library of 0.9.0 can stay; with an earlier one, the new Greek data give a few words a wrong flag.

Assets: the universal wheel, the source distribution and `SHA256SUMS`.

Release decision: [release-python-0.10.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-python-0.10.0.md)
