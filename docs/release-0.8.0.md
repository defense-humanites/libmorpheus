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
- Benchmark evidence: **pending**
- Pre-release platform qualification: pending
- Tagged Linux CI: pending
- Tagged platform run and release publication: pending
