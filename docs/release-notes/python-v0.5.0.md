<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`libmorpheus` 0.5.0 for Python 3.11+ — `ctypes` binding; targets native libmorpheus 0.7.0 (C ABI 2). Qualified on Python 3.11, 3.14 and 3.15.

- **Analysis is corrected for common words.** A capitalized Latin word is also read in lowercase (*Verbum*, INIVRIA), and ordinary Greek forms are no longer given to one dialect (ὁρῶντες, ἡμέραι). See the notes of libmorpheus 0.7.0. Generation is unchanged.
- Fixed, with the native library: after a `fork()`, as with `multiprocessing`, a context opened before silently lost or gained readings. If you analyzed texts this way with an earlier version, run the analysis again.
- `libmorpheus-data --languages` keeps only the languages named, without `--subset runtime` too.
- A download that is not an archive raises `AcquisitionError`.

Install: `pip install libmorpheus==0.5.0`, then `libmorpheus-setup --dataset perseids`. When you update, acquire the native library again in a new directory; your data can be kept.

Assets: the universal wheel, the source distribution and `SHA256SUMS`.

Release decision: [release-python-0.5.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-python-0.5.0.md)
