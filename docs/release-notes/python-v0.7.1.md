<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`libmorpheus` 0.7.1 for Python 3.11+ — `ctypes` binding; targets native libmorpheus 0.9.1 (C ABI 2). Qualified on Python 3.11, 3.14 and 3.15. The analyses of real words and the generated forms are those of 0.7.0.

- **A short made-up Latin word no longer keeps a thread busy for minutes.** Upgrade if you analyze Latin words from anyone, and still limit the length of the texts that you scan.
- **The Linux x86-64 library runs on every x86-64 processor again**, also without AVX2.
- The package carries the SHA-256 of the native archives that it installs, and no longer trusts the checksum published beside them.
- Values that no code can be, such as `tense=2**32`, raise `TypeError` or `ValueError` instead of being ignored. A number given as a string or a float is refused.
- A download that stops halfway raises `AcquisitionError`.

Install: `pip install libmorpheus==0.7.1`, then `libmorpheus-setup --dataset alpheios`. When you update, acquire the native library alone, in a new directory, and load that one: `libmorpheus-native --output morpheus-native-0.9.1`. The package opens the former library without a warning, and its faults stay. Data already prepared for 0.7.0 stay valid.

Assets: the universal wheel, the source distribution and `SHA256SUMS`.

Release decision: [release-python-0.7.1.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-python-0.7.1.md)
