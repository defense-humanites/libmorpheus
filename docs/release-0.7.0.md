<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# libmorpheus 0.7.0

This native release corrects the analyses of common words: capitalized Latin
words, ordinary Greek forms given to one dialect, and flags that one reading
left on the next. It also makes a context safe to use after a `fork()`,
bounds the time that one word can take, and gives the longest words the room
they lacked. Generation and the public header are unchanged. It is the
release WebAssembly binding 0.4.0 is compiled from and declares
([release-wasm-0.4.0.md](release-wasm-0.4.0.md)).

## Why a new version

Most of these defects were found by running what the documentation promises,
for the site of #122, then by an audit of `main`. All of them are in 0.6.0.

- **Capitalized Latin words** (#130, #143). They are also read as the same
  word in lowercase. *Verbum*, *Iniuria*, *Conuersio*, VIRTUSQUE, and INIVRIA
  had no analysis, and IUS only gave the proper noun *Ius*, not *jus*. In a
  word all in capitals, V is read both as the consonant and as the vowel:
  VOLVIT is *volvit* and *voluit*.
- **Greek dialects** (#153). A form that is both ordinary and dialectal has
  no dialect. ὁρῶντες was only epic, and ἡμέραι only Ionic.
- **Flags** (#154). An irregular entry no longer marks the readings found
  after it. The regular ἄλλα was `irregular-form`, and τοῦ was `enclitic`
  with the Doric dialect.
- **Greek crasis** (#155). It is found in a capitalized word: Κἀγώ, Τοὔνομα.
- **Fork** (#141). The processes that share a context after a `fork()` shared
  the positions of its files too, and silently lost or gained readings. With
  four processes of Python's `multiprocessing`, 36 to 74 of 8,000 Latin
  words were wrong.
- **Search time** (#142). Thirteen letters *i* in a row took 3.4 seconds, and
  each further one five times longer. The worst word found now takes about
  two seconds.
- **Long words** (#135). Words of 57 to 59 bytes wrote past the buffers of
  the engine, or ended in an internal error. A Greek word that begins with
  an accent also read one byte before a buffer.
- **`cruncher`** (#125). The program finds the library beside it, wherever
  the archive is unpacked.

The version is a minor one: analysis returns different records for common
words.

## Results and compatibility

**Analysis**, over the words of the Universal Dependencies treebanks as they
are written there, against a `v0.6.0` library built with the same compiler:

| | Greek (Perseus, PROIEL) | Latin (Perseus, PROIEL, ITTB, LLCT) |
| --- | ---: | ---: |
| Distinct forms | 63,492 | 54,274 |
| Forms that lose every analysis, or a lemma | 0 | 0 |
| Forms that gain their first analysis | 1 | 58 |
| Forms with more readings or lemmas | 0 | 50 |
| Forms whose dialects or flags alone change | 1,335 | 526 |
| Share of the text that these make | 4.42 % | 3.69 % |

Greek uses the Alpheios stem library, and Latin that of Perseids. No Latin
word in lowercase changes but for its flags. The gains are small here because
these texts capitalize few words. The 42,263 lowercase Latin forms that have
an analysis show them better, once capitalized:

| Forms left without analysis | 0.6.0 | 0.7.0 |
| --- | ---: | ---: |
| First letter (*Verbum*) | 1,692 | 0 |
| All capitals (VERBUM) | 5,631 | 0 |
| All capitals, V for *u* (VERBVM) | 5,811 | 23 |

A few forms still lack a lemma of the lowercase word: 4 with one capital, 8 in
capitals, and 62 in capitals with V for *u*, such as EQVITATV. None is common,
except SIVE, which gives *sive* where the lowercase `siue` only gives *si*.

Calls with `MORPHEUS_OPTION_STRICT_CASE` do not look for the lowercase word,
as before.

**Generation.** The 1,504 lemmas compared give the same 1,840,332 records
with both libraries, in the same order. The index is unchanged
(`8ba328ca…`), and so are the prepared indexes of earlier releases.

**ABI.** The C ABI stays **2** and the SONAME **1**. The public header does
not change. The longest word accepted stays 59 bytes.

**`cruncher`.** Its options do not change. With `-LS`, it counts three lemmas
instead of two for a word such as VOLVIT, because it compares neighbors only.

**Bindings.** The native archives contain no stemlib data. The Node.js and
Python bindings keep declaring native 0.6.0 until their next releases, 0.5.0.

## Measured effect

On the 2-vCPU Linux sandbox, over 20,000 forms of each language, with the two
versions alternated twice, an analysis takes 411 to 413 µs in Greek, against
406 to 419, and 81 µs in Latin, against 78. A capitalized Latin word takes
longer than before, about 150 µs instead of 100, since it is now read in full.

## Known limits

Found by the same audit, and left for later: #156 to #162. Among them:
EVACVATVR and 22 other forms in inscription capitals have no analysis, nor
has a word followed by a question mark; a relative path to the stem library
stops working after a change of directory; and Latin words in I are lost
under a Turkish locale.

## Release record

- Project version: **0.7.0**
- C ABI: **2**
- SONAME major: **1**
- Previous release tag: `v0.6.0`
- Benchmark evidence: **accepted**
- Pre-release platform qualification: [passed on `8938f8b`](https://github.com/defense-humanites/libmorpheus/actions/runs/50090935344)
  (the run of the release preparation's pull request)
- Tagged Linux CI: [passed on `d47d3ab`](https://github.com/defense-humanites/libmorpheus/actions/runs/50099841364)
- Tagged platform run and release publication: [passed on `d47d3ab`](https://github.com/defense-humanites/libmorpheus/actions/runs/50099841051)
  (fourth attempt, see below)
- Release: [`v0.7.0`](https://github.com/defense-humanites/libmorpheus/releases/tag/v0.7.0),
  created on 2026-12-17 on `d47d3abc07fd6aaed536099e1511130a532aff80`

## Benchmark evidence

The schema 3 report from source revision
`dad19fb9ec6575e3cd7ccb93e09c7665fe828784` (the merge of the release
preparation) uses the pinned Alpheios stemlib revision
`4632415fe93c85e9fdca47a0c5a13f31385f0023` on the controlled Apple Silicon
host, with the tree's Node.js binding, 0.4.0. It is retained as
[`benchmark-0.7.0.json`](../bench/release-evidence/benchmark-0.7.0.json);
its SHA-256 is
`ea296b3059ec404abf0749b010c93a72ab26dada89789d5712a08658cb446698`. The
release validator passes with the recorded source revision and compiler,
and the comparison with
[`benchmark-0.6.0.json`](../bench/release-evidence/benchmark-0.6.0.json)
has `complete` scope.

The host was updated since the baseline: Apple Clang 21 build 2100.5.3.3
instead of 2100.4.1.1, Node.js 26.15.0 instead of 26.13.1, and Darwin 27.3.0
instead of 27.2.0. The comparison therefore does not isolate the runtime, and
small differences either way are not attributed to it. The comparison on the
Linux sandbox above uses one compiler for both versions.

The thirteen result counts equal the baseline's, as predicted: 740 analyses,
360, 720, 1,440 and 180 records for `lo/gos`, and 58,980, 117,960, 235,920
and 29,490 for `i(/hmi`.

| Row | 0.6.0 (µs) | 0.7.0 (µs) | Change |
| --- | --- | --- | --- |
| `node`, 1 context | 214 | 218 | +1.7 % |
| `node`, 2 contexts | 132 | 125 | −4.7 % |
| `node`, 4 contexts | 83 | 83 | −0.2 % |
| `cruncher-persistent` | 201 | 191 | −5.3 % |
| `cruncher-cold` | 2,741 | 2,607 | −4.9 % |
| maximal generation, warm, 1 / 2 / 4 contexts | 6,010 / 3,125 / 1,677 | 6,142 / 3,103 / 1,702 | +2.2 / −0.7 / +1.5 % |
| small generation, warm, 1 / 2 / 4 contexts | 42 / 23 / 14 | 44 / 23 / 15 | +6.7 / +0.3 / +7.9 % |
| maximal / small generation, cold | 27,089 / 19,908 | 26,314 / 19,307 | −2.9 / −3.0 % |

No row shows a material regression. The two largest increases are of 1 to 3 µs,
on rows that measure 20 to 80 operations of 14 to 44 µs.

Peak RSS stays within 1.3 % for analysis, and moves by −2.5 to +3.6 % for
generation. The report gives +500 % for the RSS growth of the cold maximal
row: that is 1.2 MB instead of 0.2 MB, in a process of 145 MB.

The words of the benchmark are Greek. It does not measure capitalized Latin
words, which take longer, as said above.

This report replaces `benchmark-0.6.0.json` as the baseline of the next
native release.

## Publication record

The tag was created by the maintainer on 2026-12-17 on `d47d3ab`, the merge
of the accepted benchmark evidence. That commit descends from the measured
revision `dad19fb` and differs from it only by that evidence, its
documentation, and the checks that read it.

No platform run was dispatched by hand on the candidate commit. The run of
the release preparation's pull request qualified the same runtime sources.
The Linux CI of `d47d3ab` on `main` was cancelled by the next merge, and the
tag's own runs replaced it: Linux CI and WebAssembly passed at their first
attempt.

The platform run took four attempts, and the tag never moved:

1. The `apple-silicon` job waited fifteen minutes without a macOS runner and
   was cancelled, as for 0.6.0. The other qualification jobs passed.
2. Apple Silicon passed. GitHub refused the creation of the release (403).
   The documentation site (#122) had been merged after the tagged commit, and
   it changes files of `.github/workflows/`: a workflow token cannot create a
   release on a tag whose workflow files differ from those of `main`.
3. The publication job was run again, with the same refusal.
4. The maintainer created the release from his machine, with the archives of
   the run and the evidence and notes of the tag. The job then found the
   release complete, with its eight files.

`releasing.md` now says to merge no workflow change before the publications
end.

The release carries the three native archives and their digests, plus the
accepted benchmark report and its sidecar:

| Asset | SHA-256 |
|---|---|
| `libmorpheus-0.7.0-Linux-x86_64-glibc.tar.gz` | `75aaa4e699f5db538f6ca4d03a42c32b737ab2936be7fff177ebd7cb858c661b` |
| `libmorpheus-0.7.0-Linux-aarch64-glibc.tar.gz` | `de2518653e0262c05becc678885e6350b0d9671ee38a80d8a80458fe1d8baf80` |
| `libmorpheus-0.7.0-macOS-arm64.tar.gz` | `35d0df9731cff4231d001b158f3e6f9d3bcfd45751346cda911cf8f71f28d225` |
| `benchmark-0.7.0.json` | `ea296b3059ec404abf0749b010c93a72ab26dada89789d5712a08658cb446698` |

After publication, the four files were downloaded and checked against their
sidecars. The library of the Linux x86-64 archive was exercised through the
Python binding of the tree:

- δίδωμι generates 3,317 records, with one record skipped;
- καταβάλλω generates 5,825 records, 3,040 with `exclude_preverb_variants`;
- *Verbum* and VERBVM give *verbum*, VOLVIT gives *volo* and *volvo*, and IAM
  gives *Ia* and *jam*.

The archive's `cruncher` runs from the directory where it is unpacked.

WebAssembly binding 0.4.0 and data package 0.3.1 were tagged afterwards on
`9c0ac2e`, the merge of the site, whose runtime and packages are those of
`d47d3ab`; see [`release-wasm-0.4.0.md`](release-wasm-0.4.0.md) and
[`release-data-0.3.1.md`](release-data-0.3.1.md).
