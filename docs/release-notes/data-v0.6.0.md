<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/data` 0.6.0 — downloads and verifies a pinned upstream Morpheus stemlib; contains no linguistic data. Same revisions as 0.5.0, with more corrections, in Greek and in Latin.

- **Greek**: 36 lemmas are analyzed for the first time (ἀλάλυγξ, ἀγλαόπαις), entries have the gender or the dialect that their source gives, λιπεῖν is only a form of λείπω, and ἑστήξουσα is a participle.
- **Latin**: 57 names in *-as* (*Antagoras*), *Adiatorix* and *progener* are analyzed. *revertit* is under *reverto*, and no longer *revorto*.
- **If you store lemma names**, look them up again: beside *revorto*, 47 Greek names without a right breathing are corrected or taken out. `iso/domos` is now `i)so/domos`, and `*euripi/dhs` gives way to `*eu)ripi/dhs`.
- **Both generation indexes change**: Σάτυρος, Καῖσαρ and *Cyclops* now have their singular.
- **The `runtime` subset is lighter**: about 120 KB less to download for Greek, once compressed. If you read `stemsrc/lemlist` yourself, ask for the `full` subset.
- Acquire the data again to get the corrections, with `--with-gener` for generation. They work with native libmorpheus 0.10.0 and `@libmorpheus/wasm` 0.7.1.

Install: `npx @libmorpheus/data@0.6.0 --help` · `deno add jsr:@libmorpheus/data@0.6.0`

Assets: the npm tarball and `SHA256SUMS`.

Release decision: [release-data-0.6.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-data-0.6.0.md)
