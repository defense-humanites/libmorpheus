<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# libmorpheus 0.9.0

This native release scans Greek and Latin verse, and generates the forms of
Latin lemmas. Greek generation gives the homographs that the data number and
more of the forms that texts have, and an exhaustive request returns all that
analysis recognizes. Analysis gives the same records as 0.8.0 over the same
data. It is the release WebAssembly binding 0.6.0 is compiled from and
declares ([release-wasm-0.6.0.md](release-wasm-0.6.0.md)).

## Why a new version

- **Scansion** (#211, #227). `morpheus_scan()` judges the syllables of a Greek
  or Latin text: the quantity of each vowel and what tells it, the weight of
  each syllable, elisions, synizeses and shortenings. With a meter, it scans a
  hexameter, a pentameter or an iambic trimeter, and ranks the likeliest
  scansions. `scando`, the scansion program of Morpheus, is installed again,
  rewritten on this function. [scansion.md](scansion.md) says how it works and
  how good it is.
- **Latin generation** (#219, #220). A Latin context generates, from an index
  of its own that `@libmorpheus/data` 0.5.0 prepares. The call was an invalid
  argument. [gener-latin.md](gener-latin.md) gives the corpus, the rules and the
  measures.
- **Greek generation** (#221, #224). The default gives the homographs (λέγω is
  `le/gw2` in the data, and `le/gw` gave nothing), every rule of a principal
  part (πράττω beside πράσσω), Attic προὔ-, the apocopes that the table does not
  spell, the variants of compounds of several preverbs, and the irregular forms
  of compounds (ξύνθεσαν). `MORPHEUS_GENERATION_EXHAUSTIVE` adds the forms of
  mixed dialects, flagged `MORPHEUS_MORPH_FLAG_MIXED_DIALECTS`, and the variants
  that analysis reads whatever the verb. The rule is in
  [public-api.md](public-api.md#greek-lemma-generation).

The version is a minor one: generation returns more records, under more
lemmas, for a name without a number, and the API gains functions.

## Results and compatibility

**Analysis.** Over the distinct forms of the Perseus treebank of Greek
(AGDT 2.1) and of five Latin treebanks (the Latin Dependency Treebank, and UD
ITTB, LLCT, UDante and CIRCSE), as they are written there, a `v0.8.0` library
built with the same compiler gives the same records, field for field:

| | Greek | Latin |
| --- | ---: | ---: |
| Distinct forms | 81,096 | 41,524 |
| Forms whose records change | 0 | 0 |

Greek uses the Alpheios stem library, and Latin that of Perseids, both with
the corrections of `@libmorpheus/data` 0.5.0. The new Latin corrections change
analyses, through the data: see
[release-data-0.5.0.md](release-data-0.5.0.md).

**Generation.** Of the 292,711 words of the Greek treebank whose lemma
generation knows, 98.74 % are among the forms of that lemma, against 97.27 %
with 0.8.0, and 98.84 % with an exhaustive request. The forms of 1,500 lemmas
analyze back to their lemma at 99.87 %, against 99.93 %; those of 120 listed
compounds at 97.57 %, against 97.44 %. The measures, their method and what is
still missing are in [public-api.md](public-api.md#measures). In Latin, the
5,412,683 forms of the lexicon analyze back at 99.97 %. The largest Greek result
has 50,003 records, and 61,119 with an exhaustive request: the default limit,
65,536, is unchanged.

**ABI.** The C ABI stays **2** and the SONAME **1**. The header adds
`morpheus_scan()`, `morpheus_scansion_size()` and six functions on the results
of a scansion, their types and constants, `MORPHEUS_GENERATION_EXHAUSTIVE` and
`MORPHEUS_MORPH_FLAG_MIXED_DIALECTS` (84). `MORPHEUS_MORPH_FLAG_COUNT` goes from
84 to 85, within the 11 bytes (88 flags) that the records already give them:
their layout does not change. A release before 0.9.0 refuses the new generation flag
as an invalid argument, and has no scansion.

**Bindings.** The native archives contain no stemlib data. The Node.js and
Python bindings keep declaring native 0.8.0 until their next releases, 0.7.0,
which add `scan()` and `exhaustive`.

## Measured effect

On the 2-vCPU Linux sandbox, with the two versions alternated twice over one
form in four of the Greek treebank and one in two of the Latin ones, an
analysis takes 470 and 473 µs in Greek with 0.9.0, against 396 and 535 with
0.8.0; and 81 and 115 µs in Latin, against 83 and 108. The sandbox varies more
than the versions do. A Greek generation of the default takes about twice as
long as with 0.8.0 for a compound verb (44 ms against 21, on 120 compounds),
because it returns a fifth more forms and reads each rule of a part.

## Known limits

- When two dialects of a Greek form are united in one reading, its stem and
  its other flags depend on the order of the entries (#201). Scansion is not
  affected: it reads the analyzed form, which is the same in both.
- `domains` and `english_form` are always empty. The labels that the Greek
  stem library gives to some stems are lost when the analysis is recorded
  (#218).
- Generation and scansion are experimental. Scansion misses three of its own
  targets, among them the Greek trimeter (91.5 % of the verses of Lycophron
  scanned as the reference does, for a target of 92 %);
  [scansion.md](scansion.md#limits) lists what it cannot do.
- A stem library of which only a part is removed while a context is open is
  not detected: generation may then lack forms.

## Release record

- Project version: **0.9.0**
- C ABI: **2**
- SONAME major: **1**
- Previous release tag: `v0.8.0`
- Benchmark evidence: **accepted**
- Pre-release platform qualification: **passed** on the merge of the
  preparation, `7cdb1692`
  ([run 50863917600](https://github.com/defense-humanites/libmorpheus/actions/runs/50863917600):
  macOS arm64, Linux x86-64 and aarch64, Alpine on both)
- Tagged Linux CI: [passed on `69658e7b`](https://github.com/defense-humanites/libmorpheus/actions/runs/50880289967)
- Tagged platform run and release publication: [passed on `69658e7b`](https://github.com/defense-humanites/libmorpheus/actions/runs/50880289914),
  at the second attempt
- Release: [`v0.9.0`](https://github.com/defense-humanites/libmorpheus/releases/tag/v0.9.0),
  created on 2026-12-21 on `69658e7beb51e8c2c2683ab17eb51b8dde488604`

## Benchmark evidence

The schema 3 report from source revision
`7cdb169211dfab02ac24d4aa5dd1ffb45ddb6c48` (the merge of the release
preparation) uses the pinned Alpheios stemlib revision
`4632415fe93c85e9fdca47a0c5a13f31385f0023` on the controlled Apple Silicon
host, with the tree's Node.js binding, 0.6.0. It is retained as
[`benchmark-0.9.0.json`](../bench/release-evidence/benchmark-0.9.0.json);
its SHA-256 is
`eeddda77e4c3002231fc3b604598d58c2f81dd11e5cdb70c770c5b93db546933`. The
release validator passes with the recorded source revision and compiler, and
the comparison with
[`benchmark-0.8.0.json`](../bench/release-evidence/benchmark-0.8.0.json) has
`complete` scope. The compiler, the system and Node.js (26.15.1) are those of
the baseline.

The thirteen result counts equal the baseline's: 740 analyses, 360, 720, 1,440
and 180 records for `lo/gos`, and 58,980, 117,960, 235,920 and 29,490 for
`i(/hmi`. The benchmark generates from the historical index (`5aa76d8c…`), on
which the changes of 0.9.0 give these two lemmas the same forms: a 0.8.0 and a
0.9.0 library give 18 and 2,949 records there.

| Row | 0.8.0 (µs) | 0.9.0 (µs) | Change |
| --- | --- | --- | --- |
| `node`, 1 context | 220 | 209 | −4.9 % |
| `node`, 2 contexts | 129 | 125 | −3.0 % |
| `node`, 4 contexts | 84 | 82 | −1.6 % |
| `cruncher-persistent` | 196 | 195 | −0.2 % |
| `cruncher-cold` | 2,834 | 2,734 | −3.5 % |
| maximal generation, warm, 1 / 2 / 4 contexts | 6,185 / 3,233 / 1,710 | 6,143 / 3,203 / 1,735 | −0.7 / −0.9 / +1.5 % |
| small generation, warm, 1 / 2 / 4 contexts | 53 / 22 / 14 | 51 / 30 / 13 | −2.9 / +34.4 / −3.9 % |
| maximal / small generation, cold | 27,129 / 19,824 | 26,934 / 19,833 | −0.7 / +0.0 % |

No row shows a material regression. Analysis is as fast as with 0.8.0, which
gives the same records. The one increase is 8 µs, in the small paradigm at two
contexts, a row of 40 operations that lasts 1.2 ms; the same paradigm is faster
at one and four contexts. It has a cause, which costs about as much on every
generation by a name without a number: generation now looks for the numbered
homographs of the name, `lo/gos1` to `lo/gos9`, nine lookups in the index. Over
eight alternated rounds of 4,000 generations on the Linux sandbox, through
Python, `lo/gos` takes 129 µs with 0.9.0 and 120 with 0.8.0. The maximal
paradigm, which takes milliseconds, does not show it.

Peak RSS stays within 1.5 %, but for three generation rows, which take 2.6 to
8.9 % less. The report gives −62 % for the RSS growth of the cold maximal row:
1.1 MB instead of 3.0 MB, in a process of 142 MB.

The words of the benchmark are Greek, and it uses the data as published.

This report replaces `benchmark-0.8.0.json` as the baseline of the next native
release.

## Publication record

The tag was created by the maintainer on 2026-12-21 on `69658e7b`, the merge of
the accepted benchmark evidence. That commit descends from the measured
revision `7cdb1692` and differs from it only by that evidence, its
documentation, and the checks that read it. Linux CI and
[WebAssembly](https://github.com/defense-humanites/libmorpheus/actions/runs/50880290071)
passed at their first attempt. In the first attempt of the platform run, no
hosted runner picked up the macOS arm64 job, which was cancelled before any
step ran, and nothing was published. The maintainer re-ran the failed jobs of
the same run, as [releasing.md](releasing.md) says for this case, without moving
the tag; the second attempt passed and created the release.

The release carries the three native archives and their digests, plus the
accepted benchmark report and its sidecar:

| Asset | SHA-256 |
|---|---|
| `libmorpheus-0.9.0-Linux-x86_64-glibc.tar.gz` | `73a8b700da5e066013d2dec8c5a486f2a3f305219597d1435224c478f4e3b5f8` |
| `libmorpheus-0.9.0-Linux-aarch64-glibc.tar.gz` | `5defce08433f9b787979f54f85943c8984f0dd0f7c6a87b56fcd96131f192af8` |
| `libmorpheus-0.9.0-macOS-arm64.tar.gz` | `ec7965ad1833efc2bbfcbfaa26f301db97cbbdb4dbba416f627d7cb809469bc0` |
| `benchmark-0.9.0.json` | `eeddda77e4c3002231fc3b604598d58c2f81dd11e5cdb70c770c5b93db546933` |

After publication, the four files were downloaded and checked against their
sidecars. The library of the Linux x86-64 archive was exercised through the
Python binding of the tree, over the corrected data and the indexes
`b3e0f813…` and `a90c1f6f…`:

- δίδωμι generates 3,317 records, καταβάλλω 6,605 and λύω 2,233, none of mixed
  dialects; an exhaustive request gives 3,811, 11,655 and 2,305;
- `le/gw` gives the forms of `le/gw2`, and `ce/nos` those of `ce/nos1` and
  `ce/nos2`;
- `dico` generates 992 records, under `dico#1` and `dico#2`;
- *ferrem* is a subjunctive, *redeunt* is under `redeo`, and NOSSETQVE is still
  under *nosco*;
- the likeliest scansions of the first verses of the Iliad and of the Aeneid,
  as hexameters, are the right ones.

The archive's `cruncher` and `scando` run from the directory where it is
unpacked. The aarch64 and macOS archives were inspected, not run.

WebAssembly binding 0.6.0 and data package 0.5.0 were tagged afterwards on the
same commit; see [`release-wasm-0.6.0.md`](release-wasm-0.6.0.md) and
[`release-data-0.5.0.md`](release-data-0.5.0.md).
