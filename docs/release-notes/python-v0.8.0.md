<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`libmorpheus` 0.8.0 for Python 3.11+ — `ctypes` binding; targets native libmorpheus 0.10.0 (C ABI 2). Qualified on Python 3.11, 3.14 and 3.15. Faster, with corrected labels of dialect.

- **Greek is analyzed about three times as fast, and Latin nearly twice.** Generating the paradigms of many Greek lemmas takes a little less than half the time.
- **Generation by dialect no longer misses forms.** In Ionic, there was no unaugmented ἔχον or γράψα. Such a form now comes again, in its other dialects: if you count or list the records of a paradigm, unite those of the same reading.
- **Some Greek analyses change their dialects**, or the flag `unaspirated-preverb`: ἐπανίσταται is no longer called Ionic, and κατελεῖν, under καθαιρέω, is Ionic where it was labelled of all nine dialects. Without an option of dialect, no analysis is added or lost.
- An exhaustive request has every form of the default again. In Latin, leaving out the variants of a preverb no longer changes the flag `no-comparison` of the other forms.

Install: `pip install libmorpheus==0.8.0`, then `libmorpheus-setup --dataset alpheios`. When you update, acquire the native library alone, in a new directory, and load that one: `libmorpheus-native --output morpheus-native-0.10.0`. The package opens the former library without a warning, and nothing above comes with it. Data already prepared for 0.7.1 stay valid.

Assets: the universal wheel, the source distribution and `SHA256SUMS`.

Release decision: [release-python-0.8.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-python-0.8.0.md)
