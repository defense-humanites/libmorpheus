<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Vowel-initial extension of the Latin candidate

Decision 3 of the [open decisions](latin-open-decisions.md) was taken on
5 December 2026: the candidate may contain blocks the historical filter
never emitted, provided each comes from a header shape named in advance and
from the lexer's own stem derivation. This page describes the recipe that
follows, `tools/extend-latin-vowel-initial-parts.py`, and what is measured.
Nothing is promoted.

## An extension, not a repair

Every recipe of the [combined candidate](latin-combined-candidate.md)
repairs or recovers a block the historical filters produced from the
source. This one creates blocks they never emitted. `is_spectype()` in
`latvb.l` reads a written principal part only when it begins with a
consonant or stands in the lexer's literal table; a header whose grammar
string begins with a vowel yields no block, and the lexer echoes the header
into its output.

The extension is therefore kept out of the combination:

- the eleven stages and their fingerprint `ec3fc3d4…` are unchanged, and
  the combination stays the measure of what the historical importers yield
  from the source;
- `extend()` in `tools/reconstruct-latin-combined-candidate.py` applies the
  extension to the combination's output and yields a second candidate with
  its own fingerprint, `02cbcf07…`;
- the combined qualification measures the second candidate against the
  first in a section of its own, `extension`, and every earlier field of
  its receipt is computed as before.

## The eight named grammar strings

The recipe acts on a header only when it carries exactly one grammar string
and that string is one of these eight. In the pinned TEI, ten headers do.

| Grammar string | Shape | What the recipe does | Headers |
| --- | --- | --- | ---: |
| `i^di, i^tum, 3` | vowel anchor | present from the bare infinitive; perfect and supine anchored on the vowel | 1 |
| `eptus, 3` | vowel anchor | same; supine only | 1 |
| `i_tum, 3` | vowel anchor | same; supine only | 1 |
| `ole_vi, e_tum, 3` | vowel anchor | same | 1 |
| `a^vi, a_tum, 1` | first conjugation | read as `a_vi, a_tum, 1`: the breve is not what `conj1` writes | 2 |
| `a_vi, a_tum, a_re, 1` | first conjugation | read as `a_vi, a_tum, 1`: `conj1` knows the infinitive field and the digit, not both | 2 |
| `e^re, je_ci, jectum, 3` | `-icio` compound | read as `je_ci, jectum, 3`, then the parts of the `-jicio` repair | 1 |
| `i_vi, and ii, i_tum, 4` | `and` alternative | read as `i_vi, or i^i, i_tum, 4`, a string of the lexer's table | 1 |

Eight of the ten headers are the curated lemmas of decision 3. The two
others (one per first-conjugation string) are lemmas the curated witness
does not carry; the recipe is driven by the header shape, not by the
witness, so they receive their block as well.

## Proof of each created block

A block is created only when all of this holds, and every refusal is
counted:

1. the header joins its TEI article, with the join the other recipes use
   (`source_rows()`), and its grammar string is one of the eight;
2. the candidate has no block for the lemma;
3. the unchanged filters (`combitype`, `splitlat`, `conj1`, `latvb`), fed
   the unchanged header, emit no record, and their echo of the header occurs
   exactly once in the candidate;
4. the same filters, fed the same header with its grammar string rewritten
   to the equivalent of the table, emit exactly one block for that lemma.

The block replaces the echoed header where it stands, so the candidate
reads as if the lexer had accepted the header. Four shapes need nothing
more: what the filters emit is the block.

The `-icio` compound receives two further steps, both from the earlier
`-jicio` repair. The lexer attaches `je_c` and `ject` to the whole present
stem; the repair's rule attaches them to the prefix before `-ic-`. And when
the header's only alternate is a prefix spelling that writes the same
prefix with `-jic-`, that spelling is added as an `orth` present. The
`-jicio` repair itself asks for a complete alternate; this header has a
prefix alternate, which is the one difference.

## The vowel anchor

For the four vowel-anchor strings the filters supply the present: the
header is replayed with the bare infinitive `e^re`, which yields the
lemma line and the `conj3` present with the lexer's own lemma stripping.
The perfect and supine suffixes are read as `do_vstems()` reads them (the
final `i` of a perfect and the final `um` or `us` of a supine are dropped).
Each suffix is then attached to the stem at an anchor inside the root, the
part of the stem after its last hyphen:

1. at the last occurrence of the suffix's first vowel in the root;
2. else at the root's first vowel;
3. else at the end of the stem.

The four strings exercise the three cases, and the results are the stems
the grammar of the article describes: the supine of *ascisco* on
`a-sci_t`, the perfect and supine of *exolesco* on `ex-ole_v` and
`ex-o^le_t`, the supine of *adipiscor* on `a^d-ept`, the perfect and supine
of *abdo* on `ab-di^d` and `ab-di^t`, as the lexer writes them for *addo*.

This anchor is the least mechanical part of the recipe. It is written for
four strings, one of which the curated witness itself gets wrong (its block
for *ascisco* carries two defective stems), and it claims nothing about
other vowel-initial grammars: the recipe names its strings and does not
generalize. It should be read as four source-backed corrections, each
visible in the table above, not as a rule of the lexer.

Two limits follow from staying with the lexer's output. A written present
carries no `dep` mark (`doverb()` writes none), so the block of
*adipiscor* is a `conj3` present like the lexer's block for *indipiscor*.
And the alternates of the created blocks are not expanded: one header
names a full alternate and two name prefix alternates that only the
alternate recipes could add.

## What is measured

The combined qualification (`tools/qualify-latin-combined-candidate.py`)
checks, for the extended candidate:

- its fingerprint, pinned in `EXTENSION_SHA`;
- that it removes no record of the combination;
- the family cells of every created record, natively, under its exact
  lemma and class, and that no cell the combination covers is lost;
- over LISTALL: that no form the combination recognizes is lost (the run
  fails otherwise), the readings added and removed, the enclitic
  displacement review of any removed reading, and the comparison with the
  controlled baseline, with the number of completely lost forms no longer
  lost.

Measured on a local replay of the chain from the pinned TEI (flex 2.6.4,
the runtime of `main`), without LISTALL:

| Measure | Result |
| --- | ---: |
| Combination reproduced | `ec3fc3d4…` |
| Headers of the eight named strings | 10 |
| Blocks created / refused | 10 / 0 |
| Records added / removed | 22 / 0 |
| Family cells covered before / after | 12 / 132 of 132 |
| Created records without a covered cell | 0 |

Over 173,048 synthetic forms (keys of the baseline verb index joined to
endings; not LISTALL), the extended candidate loses no form the
combination recognizes, removes no reading, adds 265, and recognizes 27 of
the baseline forms the combination does not. On the forms the baseline
reads under the eight curated lemmas, the extended candidate recognizes
every one except those the baseline reads from the two defective stems of
its *ascisco* block, which no header supports. One contracted perfect
infinitive of *ambio* is recognized under another lemma only: the witness
derives the verb where the header writes its parts.

## Measurement on LISTALL — `b56955d`

The [dispatched run](https://github.com/defense-humanites/libmorpheus/actions/runs/47577979466)
succeeds in 31 minutes, with two LISTALL comparisons more than the run of
the combination alone. Every earlier field of its
[receipt](qualification/latin-combined-candidate-b56955d.json) is identical
to the receipt of the combination on the same runtime,
[`69ba91c`](qualification/latin-combined-candidate-69ba91c.json), except
that the reading count of the original candidate is now a qualified one.
The `extension` section is new.

| Measure | Combination | Extended candidate |
| --- | ---: | ---: |
| Fingerprint | `ec3fc3d4…` | `02cbcf07…` |
| Records | — | +22, none removed |
| Family cells of the created records covered | 12 of 132 | 132 of 132 |
| LISTALL forms recognized | 853,568 | 854,335 |
| Readings | 2,151,190 | 2,154,660 |
| Forms the combination recognizes, no longer recognized | — | 0 |
| Readings added / removed | — | 3,475 / 5 |
| Baseline forms not recognized | 5,413 | **4,821** |
| Lemmas with such forms | 109 | 101 |
| Baseline readings kept | 2,012,151 | 2,014,424 |
| Baseline readings removed | 37,868 | 35,595 |
| Forms recognized beyond the baseline | 20,993 | 21,168 |

592 of the baseline forms the combination does not recognize are
recognized by the extended candidate, under eight lemmas fewer. Decision 3
counted 591 lost forms under seven lemmas with losses: the class is
recovered, with one form more than its count. Which heading that form stood
under is not established; the headings overlap. 767 forms are newly
recognized in all, 175 of them beyond the baseline.

The five removed readings stand on two forms and are all enclitic retries
on `-dum` that a new direct analysis displaces: the engine tries the
enclitic only while no direct analysis exists, and each removed reading is
reproduced on the form stripped of its enclitic. No form the combination
recognizes is lost, which the run would have refused.

A [second extension](latin-residual-grammars-extension.md) now follows this
one, on the output `02cbcf07…` measured here, which it leaves unchanged.

The residual loss attribution has not been run on the extended candidate.
Its headings for the combination stay those of the
[open decisions](latin-open-decisions.md); a table by heading for the
extended candidate needs the attribution to read it, which is left for the
close of the bounded recipes.
