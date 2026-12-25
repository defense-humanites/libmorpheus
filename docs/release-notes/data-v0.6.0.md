<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/data` 0.6.0 — downloads and verifies a pinned upstream Morpheus stemlib; contains no linguistic data. Same revisions as 0.5.0, with more corrections, in Greek and in Latin.

- **Greek**: 36 lemmas are analyzed for the first time (ἀλάλυγξ, ἀγλαόπαις), entries have the gender or the dialect that their source gives, λιπεῖν is only a form of λείπω, and ἑστήξουσα is a participle.
- **Latin**: 57 names in *-as* (*Antagoras*), *Adiatorix* and *progener* are analyzed. *revertit* is under *reverto*, and no longer *revorto*: rename it if you store lemma names.
- **Both generation indexes change**: Σάτυρος, Καῖσαρ and *Cyclops* have their singular again.
- **The `runtime` subset is lighter**: 119 KB less to download for Greek, once compressed. If you read `stemsrc/lemlist` yourself, ask for the `full` subset.
- Acquire the data again to get the corrections, with `--with-gener` for generation. They work with native libmorpheus 0.10.0 and `@libmorpheus/wasm` 0.7.1.

Install: `npx @libmorpheus/data@0.6.0 --help` · `deno add jsr:@libmorpheus/data@0.6.0`

Assets: the npm tarball and `SHA256SUMS`.

Release decision: [release-data-0.6.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-data-0.6.0.md)
