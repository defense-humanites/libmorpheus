<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/node` 0.8.0 — Node-API binding; acquires native libmorpheus 0.10.0 (C ABI 2) and depends on `@libmorpheus/data` 0.5.0. Faster, with corrected labels of dialect.

- **Greek is analyzed about three times as fast, and Latin nearly twice.** Generating the paradigms of many Greek lemmas takes a little less than half the time.
- **Generation by dialect no longer misses forms.** In Ionic, there was no unaugmented ἔχον or γράψα. Such a form now comes again, in its other dialects: if you count or list the records of a paradigm, unite those of the same reading.
- **Some Greek analyses change their dialects**, or the flag `unaspirated-preverb`: ἐπανίσταται is no longer called Ionic, and κατελεῖν, under καθαιρέω, is Ionic where it was labelled of all nine dialects. Without an option of dialect, no analysis is added or lost.
- An exhaustive request has every form of the default again. In Latin, leaving out the variants of a preverb no longer changes the flag `no-comparison` of the other forms.
- `libmorpheus-setup --dataset perseids --with-gener` prepares the Latin data with the index that generation needs. It refused to.

Install: `npm install @libmorpheus/node@0.8.0`, then `npx libmorpheus-setup --dataset alpheios --with-gener`. When you update, acquire the native library alone, in a new directory, and load that one: `npx libmorpheus-native --output morpheus-native-0.10.0`. The package opens the former library without a warning, and nothing above comes with it. Data already prepared for 0.7.1 stay valid.

Assets: the four npm tarballs (`@libmorpheus/node` and its three platform addon packages) and `SHA256SUMS`.

Release decision: [release-node-0.8.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-node-0.8.0.md)
