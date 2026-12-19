<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# libmorpheus 0.8.0

This native release finds words that earlier ones missed because of what
surrounds them, such as a question mark or a quotation mark, or of how they
are written, such as inscription capitals. It tells the late and poetic
readings of a Greek form from the ordinary ones, dialect by dialect. And it
no longer returns an incomplete paradigm as if it were complete. It is the
release WebAssembly binding 0.5.0 is compiled from and declares
([release-wasm-0.5.0.md](release-wasm-0.5.0.md)).

## Why a new version

Most of these defects were found by the audit that preceded 0.7.0, and were
listed there as known limits. All of them are in 0.7.0.

- **Punctuation** (#161, #180). A question mark after a word is left out:
  `nostra?` and `lo/gos?` had no analysis, like every word followed by one. A
  quotation mark or a bracket before a Greek word no longer changes its
  analyses: before a capital, most words had none.
- **Late and poetic readings** (#186, #187). A Greek form that is Ionic in
  one entry, and late in another, has a reading for each. χρυσέῃ is epic, and
  poetic in Ionic; it was poetic in both. ἕλκει is no longer late.
- **Latin capitals** (#156, #200). EQVITATV, QVAMDIV, EVACVATVR and INDIVIDVA
  have their analyses, VIDVA is *vidua*, and NOSSETQVE is *nosset* with *-que*.
- **`MORPHEUS_OPTION_QUICK`** (#157). It leaves out the verbs without augment
  too, once the form is found as another word: λίθου is only λίθος.
- **Locale** (#159). The analyses no longer depend on it. Under a Turkish one,
  which Python applies when the user has it, most Latin words with a capital I
  had no analysis.
- **Relative paths** (#160). A context opened on one keeps working when the
  process changes directory. A path that contains a colon works too.
- **Incomplete generation** (#158, #160). When a data file cannot be opened or
  read, or is no longer there, `morpheus_generate()` fails with
  `MORPHEUS_STEMLIB_ERROR`. It could return a part of the paradigm, or
  nothing, with a status of success.
- **Damaged preverb tables** (#162, #181). They no longer make the analysis
  loop forever, nor stop the process. The distributed data are not concerned.
  Some made-up words of 28 to 59 bytes, which wrote past a buffer, are read
  correctly with any data.

The version is a minor one: analysis returns different records, and
generation fails where it returned a partial result.

## Results and compatibility

**Analysis**, over the words of the Universal Dependencies treebanks as they
are written there, against a `v0.7.0` library built with the same compiler:

| | Greek (Perseus, PROIEL) | Latin (Perseus, PROIEL, ITTB, LLCT) |
| --- | ---: | ---: |
| Distinct forms | 63,497 | 54,931 |
| Forms that lose or gain an analysis or a lemma | 0 | 0 |
| Forms with more readings of the same lemmas | 194 | 0 |
| Forms whose dialects or flags alone change | 149 | 0 |
| Share of the text that these make | 0.32 % | 0 % |

Greek uses the Alpheios stem library, and Latin that of Perseids. The
treebanks set punctuation apart and write few words in capitals, so the other
corrections do not show there. They do once the same forms are written
otherwise:

| Forms left without analysis | Forms | 0.7.0 | 0.8.0 |
| --- | ---: | ---: | ---: |
| Greek, with a capital, after a quotation mark or a bracket | 7,050 | 5,533 | 0 |
| Greek, one form in ten, before a question mark | 6,096 | 6,096 | 0 |
| Latin, one form in ten, before a question mark | 4,650 | 4,650 | 0 |
| Latin, lowercase, put in capitals with V for *u* (VERBVM) | 42,263 | 23 | 1 |
| The same with *-que* (VERBVMQVE) | 42,263 | 55 | 1 |

Each line counts the forms that have an analysis when they are written
without the mark or in lowercase. In capitals with V for *u*, 30 others
lack a lemma of the lowercase word, instead of 39, nearly all for a reading
with an enclitic. The form still left is *desu*, which the lowercase reading
takes from *dē-edō*.

**Generation.** The 747 lemmas compared give the same 588,305 records with
both libraries, over the same data. The tools of the source tree prepare a new
index, `25ec6c82…` instead of `8ba328ca…`: five records of Alpheios that analysis
also read wrongly are corrected in it
([gener-data-patches.md](gener-data-patches.md#current-patches)). The indexes
that earlier releases prepared stay valid, without these corrections.

**ABI.** The C ABI stays **2** and the SONAME **1**. Of the public header,
only comments change: they say how a relative path is resolved, and when
analysis and generation fail because files are missing. A program that took
every status but `MORPHEUS_OK` as an error needs no change.

**Bindings.** The native archives contain no stemlib data. The Node.js and
Python bindings keep declaring native 0.7.0 until their next releases, 0.6.0.

## Measured effect

On the 2-vCPU Linux sandbox, with the two versions alternated twice over one
form in four, an analysis takes 513 and 535 µs in Greek, against 477 and 587;
109 and 121 µs in Latin, against 127 and 114; and 185 and 182 µs in Latin
capitals, against 177 and 185. The sandbox varies more than the versions do.

## Known limits

- When two dialects of a Greek form are united in one reading, its stem and
  its other flags depend on the order of the entries (#201).
- A stem library of which only a part is removed while a context is open is
  not detected: generation may then lack forms.

## Release record

- Project version: **0.8.0**
- C ABI: **2**
- SONAME major: **1**
- Previous release tag: `v0.7.0`
- Benchmark evidence: **accepted**
- Pre-release platform qualification: **passed** on the merge of the
  preparation, `41de2586`
  ([run 50531099002](https://github.com/defense-humanites/libmorpheus/actions/runs/50531099002):
  macOS arm64, Linux x86-64 and aarch64, Alpine on both)
- Tagged Linux CI: [passed on `bf76e2fa`](https://github.com/defense-humanites/libmorpheus/actions/runs/50543039618)
- Tagged platform run and release publication: [passed on `bf76e2fa`](https://github.com/defense-humanites/libmorpheus/actions/runs/50543039647)
- Release: [`v0.8.0`](https://github.com/defense-humanites/libmorpheus/releases/tag/v0.8.0),
  created on 2026-12-19 on `bf76e2fa193591975d6e0d9d61b000078168a0e4`

## Benchmark evidence

The schema 3 report from source revision
`41de2586b5871535b48e16ba74d9bc8ee2f6466d` (the merge of the release
preparation) uses the pinned Alpheios stemlib revision
`4632415fe93c85e9fdca47a0c5a13f31385f0023` on the controlled Apple Silicon
host, with the tree's Node.js binding, 0.5.0. It is retained as
[`benchmark-0.8.0.json`](../bench/release-evidence/benchmark-0.8.0.json);
its SHA-256 is
`2ff4b67904bb7ceb50fd7f7379b39b05c0113d4b29505380383a4499956b3e7c`. The
release validator passes with the recorded source revision and compiler, and
the comparison with
[`benchmark-0.7.0.json`](../bench/release-evidence/benchmark-0.7.0.json) has
`complete` scope. The compiler and the system are those of the baseline;
Node.js is 26.15.1 instead of 26.15.0.

The thirteen result counts equal the baseline's, as predicted: 740 analyses,
360, 720, 1,440 and 180 records for `lo/gos`, and 58,980, 117,960, 235,920
and 29,490 for `i(/hmi`.

| Row | 0.7.0 (µs) | 0.8.0 (µs) | Change |
| --- | --- | --- | --- |
| `node`, 1 context | 218 | 220 | +1.1 % |
| `node`, 2 contexts | 125 | 129 | +3.2 % |
| `node`, 4 contexts | 83 | 84 | +1.1 % |
| `cruncher-persistent` | 191 | 196 | +2.7 % |
| `cruncher-cold` | 2,607 | 2,834 | +8.7 % |
| maximal generation, warm, 1 / 2 / 4 contexts | 6,142 / 3,103 / 1,702 | 6,185 / 3,233 / 1,710 | +0.7 / +4.2 / +0.5 % |
| small generation, warm, 1 / 2 / 4 contexts | 44 / 23 / 15 | 53 / 22 / 14 | +18.6 / −6.0 / −6.1 % |
| maximal / small generation, cold | 26,314 / 19,307 | 27,129 / 19,824 | +3.1 / +2.7 % |

No row shows a material regression. The largest increase is of 8 µs, on a row
that measures 20 operations; the same paradigm is faster with two and four
contexts. Over 18,000 operations on the Linux sandbox, it takes 120 µs with
0.8.0 and 121 with 0.7.0. `cruncher-cold` starts a process ten times, and takes
0.2 ms more. The other analysis rows take 1 to 3 % more, which one run does not
tell from noise.

Peak RSS stays within 0.8 %, but for +8.5 and +5.5 % in two generation rows.
The report gives +153 % for the RSS growth of the cold maximal row: that is
3.0 MB instead of 1.2 MB, in a process of 146 MB.

The words of the benchmark are Greek, and it uses the data as published.

This report replaces `benchmark-0.7.0.json` as the baseline of the next native
release.

## Publication record

The tag was created by the maintainer on 2026-12-19 on `bf76e2fa`, the merge of
the accepted benchmark evidence. That commit descends from the measured
revision `41de2586` and differs from it only by that evidence, its
documentation, and the checks that read it. Linux CI,
[WebAssembly](https://github.com/defense-humanites/libmorpheus/actions/runs/50543039711)
and the platform run passed at their first attempt, and the last one created the
release.

The release carries the three native archives and their digests, plus the
accepted benchmark report and its sidecar:

| Asset | SHA-256 |
|---|---|
| `libmorpheus-0.8.0-Linux-x86_64-glibc.tar.gz` | `2ff40340128965c05f8a4f687591f3081f66442161fda8226d4228832b5bc1ef` |
| `libmorpheus-0.8.0-Linux-aarch64-glibc.tar.gz` | `e6726df237dfd5c6a3d88391d45013916cf59dcee14ea2baad2020d5260f4e6d` |
| `libmorpheus-0.8.0-macOS-arm64.tar.gz` | `59ea612c5fd00f2b66c56e961412715527b95d130673dd3549e1132b22833995` |
| `benchmark-0.8.0.json` | `2ff4b67904bb7ceb50fd7f7379b39b05c0113d4b29505380383a4499956b3e7c` |

After publication, the four files were downloaded and checked against their
sidecars. The library of the Linux x86-64 archive was exercised through the
Python binding of the tree:

- `lo/gos?` and `nostra?` have their analyses, and so has `"*)axilleu/s`;
- χρυσέῃ is epic, and poetic in Ionic;
- EVACVATVR gives *evacuo*, NOSSETQVE *nosco*, and TENVISQVE *tenuis*;
- λίθου gives only λίθος with `QUICK`;
- δίδωμι generates 3,317 records, and καταβάλλω 5,825, over the index
  `8ba328ca…`, as with 0.7.0.

The archive's `cruncher` runs from the directory where it is unpacked.

WebAssembly binding 0.5.0 and data package 0.4.0 were tagged afterwards on the
same commit; see [`release-wasm-0.5.0.md`](release-wasm-0.5.0.md) and
[`release-data-0.4.0.md`](release-data-0.4.0.md).
