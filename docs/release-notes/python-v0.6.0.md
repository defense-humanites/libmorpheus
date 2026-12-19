<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`libmorpheus` 0.6.0 for Python 3.11+ — `ctypes` binding; targets native libmorpheus 0.8.0 (C ABI 2). Qualified on Python 3.11, 3.14 and 3.15.

- **More words are found.** A word followed by a question mark had no analysis (`nostra?`, `lo/gos?`), nor had most capitalized Greek words after a quotation mark. Latin inscription capitals such as EVACVATVR are read. If you analyzed texts with these marks left in the words, run the analysis again.
- **The data are corrected when they are acquired**: Ἀπόλλων, *obses*, *itur* and other words had no analysis. `--no-corrections` keeps the data as published.
- The late and poetic marks of a Greek form are given dialect by dialect.
- Fixed, with the native library: under a Turkish locale, most Latin words with a capital I had no analysis.
- Generation raises an error when a data file cannot be read, instead of returning a part of the paradigm. `Option.QUICK` leaves out the verbs without augment too.
- `--gener-index` takes the index that `@libmorpheus/data` 0.4.0 prepares, and refuses the former one.

Install: `pip install libmorpheus==0.6.0`, then `libmorpheus-setup --dataset alpheios`. When you update, acquire the native library and the data again in new directories. Your former data still work, without the corrections. If you store lemma names, some Greek compound verbs change theirs (`e)kde/rw`, no longer `e)k-de/rw`).

Assets: the universal wheel, the source distribution and `SHA256SUMS`.

Release decision: [release-python-0.6.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-python-0.6.0.md)
