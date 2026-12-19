<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Analysis data corrections

`@libmorpheus/data` and the Python package download the Greek data of Alpheios at
a pinned revision. A few errors in them have a certain correction, which the
packages apply before they write the files. Only such errors belong here: a class
not declared, a misspelled key, a file out of order. New vocabulary does not.

[Generation data patches](gener-data-patches.md) are another list, for the sources
from which the generation index is prepared. These corrections work on the
compiled files that analysis reads, and do not change that index.

## Mechanism

The packages hold rules and digests, and no linguistic data
([redistribution gate](stemlib-redistribution.md)). The rules read the files of the
archive that the command has just downloaded and verified. This archive is the
whole Alpheios repository, so that it also holds sources that `dist/` leaves out.

| | JavaScript | Python |
| --- | --- | --- |
| The rules | `bindings/js/data/internal/analysis-corrections.js` | `bindings/python/src/libmorpheus/_corrections.py` |
| The digests | `corrections`, in `internal/data-manifest.js` | `Corrections`, in `_manifest.py` |

The digests of what the rules read and of what they write are both pinned. If
Alpheios changes a source, or if a rule goes wrong, the acquisition fails and
leaves nothing behind. Both languages are tested against the same digests, and so
write the same bytes; `python_package_metadata` checks that the pins are the same.

The receipt, `MORPHEUS-DATA.json`, records them under `corrections`: their names,
and the number and the digest of the files that they change or add. `files` is
still the tree as published, and `subset` is what was written. With `--manifest`,
`stemlib-manifest.json` names them too. To cite corrected data, give their names
with the revision: "Alpheios, revision `4632415`, with the corrections
`undeclared-classes` of libmorpheus".

The command writes the data as published, and the receipt has `null`, with
`--no-corrections`, in JavaScript `corrections: false`, and in Python
`corrections=False`. The data are also as published where they come from the
submodule: from `tools/prepare-runtime-data.sh`, and in the container image.

## `undeclared-classes`

**The error.** 109 records, of 98 nouns, name an inflection class that
`rule_files/stemtypes.table` does not declare: `as_a`, `aCs_a`, `hs_h`, `i_iou`,
`wCs_w`, or `wn_nos_irr`. The endings of these classes exist in
`endtables/source/`, but no table was compiled from them. The indexer dropped the
class from the records, which have no analysis.

**The correction** declares them, with the numbers that Alpheios gave them in
August 2026, and does what its build would then have done:

| File, under `Greek/` | Change |
| --- | --- |
| `rule_files/stemtypes.table` | six lines, after the first two |
| `endtables/out/` | the six tables, compiled from `endtables/source/` and, for `wn_nos_irr`, `endtables/basics/decl3.end` |
| `endtables/indices/nendind` | the classes, beside each of their endings |
| `steminds/nomind` | the class put back in 110 entries, as `stemsrc/` gives it |
| `steminds/nomind.lindex` | computed again: it holds offsets into `nomind` |

**Evidence.** The files are the same, byte for byte, as those that the program of
Alpheios builds from its own sources once the six lines are added, but for
`nomind.lindex`. That one has the same keys and offsets; the original also keeps a
few leftover bytes after the short keys, where this one has zeros.

That build also gives three other tables back changed: `evw_pr.out` and
`perfp_un.out`, whose accents differ and which would cost 35 words, and
`hs_ou.out`, with the same records in wider columns. They are left as published.

**Status**: confirmed. Alpheios declared the same classes in August 2026, at a
revision that this project does not use
([comparison](alpheios-revision-comparison.md)).

**Effect**, over the 1,228,287 Greek words of the
[coverage corpora](corpus-coverage.md):

- 348 words gain their first analysis, and 555 the lemma that the annotators chose;
- no word loses an analysis, a lemma, or a reading;
- some gain a reading that the sentence does not want. βασιλεύς has a late record
  in `as_a`, which makes βασιλέα a genitive and a vocative too, and βασιλέας a
  nominative singular, all three marked `late`. Of the 304 words that change in the
  two Greek treebanks of Universal Dependencies, 112 are these two, always
  accusative there;
- generation, with its index unchanged, reads 108 of the 109 records, all of which it
  skipped: 70 nouns had no form, Ἀπόλλων among them. Every form that it adds
  analyzes back to its lemma.

**Errors of the source that now show.** The correction gives these records the
endings that Alpheios wrote for their classes. It does not correct those endings,
nor the records:

- `as_a.end` has a short vocative in -α, where these nouns have a long one. The
  accent of 25 vocatives is therefore misplaced: generation gives Σένεκα, and
  Σενέκα is only read as a genitive.
- The stem of Λυσανδρίδας is `*lusandr`. Generation gives it Λυσάνδρας, and
  Λυσάνδρα is also read as a form of it. Λυσανδρίδας itself has no analysis.

`analysis_data_corrections`, in CTest, analyzes and generates a noun of each class
with the corrected data, and checks that the published data do not.

## Adding a correction

1. Establish the error and its correction from the sources themselves, and measure
   the effect with `tools/compare-stemlib-revisions.py`. No word should lose the
   lemma that the annotators chose.
2. Write the rule in both languages. Pin the digests of the sources that it reads
   beside the dataset, and of all the files that the corrections write.
3. Give it a name, which the receipts will carry, and describe it here: the error,
   the correction, the evidence, and the effect.
4. Extend `test/analysis-data-corrections.py` with words that it corrects.
5. Add it to what is to be reported to Alpheios.

When the pin moves, the digests no longer match, and each correction has to be
reviewed. Drop it if Alpheios has made it.
