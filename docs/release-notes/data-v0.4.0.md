<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

`@libmorpheus/data` 0.4.0 — downloads and verifies a pinned upstream Morpheus stemlib; contains no linguistic data. Same revisions as 0.3.1, corrected, and a new generation index.

- **The Greek data of Alpheios are corrected** before they are written: Ἀπόλλων, Βαραββᾶς and the other nouns of six undeclared classes have their analyses and their generated forms; compound verbs have their name (ἐξέδειρε is `e)kde/rw`, no longer `e)k-de/rw`); νεῶν is the Attic genitive plural of ναῦς.
- **The Latin data are corrected**: *obses*, *praeses*, *discors*, *concors*, *crater*, *onager*, *paterfamilias*, the forms *itur* and *eatur* of *eo*, and *ens*, *entis* have their analyses.
- Acquire the data again to get the corrections, with `--with-gener` for generation: the index changes too. The data prepared by earlier versions stay valid. If you store lemma names, some compound verbs change theirs.
- `--no-corrections` (`corrections: false`) writes the data as published. The receipt, `MORPHEUS-DATA.json`, names the corrections.

Install: `npx @libmorpheus/data@0.4.0 --help` · `deno add jsr:@libmorpheus/data@0.4.0`

Assets: the npm tarball and `SHA256SUMS`.

Release decision: [release-data-0.4.0.md](https://github.com/defense-humanites/libmorpheus/blob/main/docs/release-data-0.4.0.md)
