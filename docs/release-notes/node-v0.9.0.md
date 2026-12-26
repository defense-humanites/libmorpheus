<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/node` 0.9.0 — Node-API binding; acquires native libmorpheus 0.11.0 (C ABI 2) and depends on `@libmorpheus/data` 0.6.0. More words are read, and generated forms are closer to what analysis reads.

- **Greek without accents**: `MorpheusAnalysisOption.IgnoreAccents` also finds words without their breathing: `*aqhnai`, `*ellas`, `en` as ἐν.
- **Latin**: more spellings are read, `ceruical`, `exultate`, `comedit`. `conedit`, in *con-*, is no longer read.
- **Flags**: most Greek readings that change gain a flag, and a few lose a wrong one. In Latin, more compounds have `has-preverb` on none of their generated forms, such as *abbrevio*: do not use it to find the compounds. If you filter by a flag, read [what the flags do not say](https://github.com/defense-humanites/libmorpheus/blob/main/docs/public-api.md#what-the-flags-do-not-say). The geographic region is no longer always empty.
- **Generation** gives ἀμφέβαλε and the other elided forms of ἀμφί, and leaves out forms that analysis does not read, and the nouns and adjectives that were under a verb.
- **The data are corrected**: ἀλάλυγξ, ἀγλαόπαις, *Antagoras* are analyzed for the first time, and Σάτυρος has its singular. If you store lemma names, look them up again: *revertit* is under `reverto`, `iso/domos` is now `i)so/domos`.
- **A stem library of your own** without `stemsrc/vbs.cmp.ml` is refused when it opens. The data that this package acquires have the file.
- **`MorpheusAnalysisOption`** is the new name of `MorpheusOption`, which still works.

Install: `npm install @libmorpheus/node@0.9.0`, then `npx libmorpheus-setup --dataset alpheios --with-gener`. When you update, run this setup again, in an empty directory, since it replaces nothing: the package opens the former library and the former data without a warning, and nothing above but the new name comes with them.

Assets: the four npm tarballs (`@libmorpheus/node` and its three platform addon packages) and `SHA256SUMS`.

Release decision: [release-node-0.9.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-node-0.9.0.md)
