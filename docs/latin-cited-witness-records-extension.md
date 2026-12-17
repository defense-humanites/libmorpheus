<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Cited witness records: the third extension of the Latin candidate

Decision 1 of the [open decisions](latin-open-decisions.md) was taken on 10
December 2026: per dossier, a record of the curated witness may enter the
candidate only on a proof drawn from the article of its lemma. The same rule
governs the active forms under a deponent article and the lemmas without
principal parts. This page describes the recipe,
`tools/extend-latin-cited-witness-records.py`, its limits, and what is
measured. Nothing is promoted.

## A third extension, and the first to copy from the witness

The two earlier extensions
([vowel-initial](latin-vowel-initial-extension.md),
[residual grammars](latin-residual-grammars-extension.md)) create blocks
from the source alone; the witness only says which lemmas are curated. This
one copies witness records. The witness supplies the record; the article of
its lemma supplies the proof. It is applied after the two others, on their
output `bcf4f7f4…`, which it leaves unchanged; the extended candidate is
`71d680e7…`.

## The rule

A witness record (`:vs:`, `:de:` or `:vb:`) of lemma L is copied when:

1. exactly one projected header has L as its headword, and the candidate
   holds at most one block for L;
2. the candidate block of L does not write the record's stem (notation
   aside; a derivation is matched as a beginning, as the engine reports a
   derived stem);
3. the article of that header writes a word, **before its first sense or in
   a Latin quotation**, that the baseline reads under L, without preverb,
   through that record: the reading's stem is the record's stem, and its
   tense and mood are ones the record's kind yields;
4. a word from the head of the article is read as a principal part (first
   person present or perfect, present infinitive, supine, perfect participle
   in -us or -um); a whole-word record is attested by its own form;
5. the candidate before this extension reads the word under no reading of
   L, and, when it has no block for L, under no reading at all.

| Record kind | Readings it can prove |
| --- | --- |
| present stem (`conj1`–`conj4`, `conj3_io`) | present system, present participle, gerund and gerundive |
| perfect stem (`perfstem`) | active perfect, pluperfect and future perfect |
| supine stem (`pp4`) | perfect participle, supine, future participle |
| derivation (`:de:`) | any |
| whole word (`:vb:`) | its own form |

Matching the kind to the reading matters where the witness writes one stem
under two kinds: a perfect form does not prove the supine record on the
same stem, nor a present form the perfect record.

What is not taken:

- words elsewhere in the article, which are unmarked for language: an
  English word can be read as a Latin form;
- a lemma whose article belongs to another headword, such as an active
  lemma under a deponent article: it has no article of its own, and no
  lemma-identity rule is added;
- the three lemmas left out of the second extension by decision
  (*translego*, *effero*, *desilio*).

A copied record is inserted after the records of its lemma's block. A
lemma without block gets a new block at the end of the candidate.

The proof reads the engine: the baseline, and a native trial of the
candidate before the extension. Its output therefore depends on the
analysis runtime, which the qualification pins.

## What the rule copies

On the local replay of the chain (pinned TEI, flex 2.6.4, runtime of
`main`):

| Measure | Result |
| --- | ---: |
| Witness records on a stem the candidate lacks | 342 |
| Lemma without an article of its own | 61 |
| Left out by decision | 8 |
| No proving word | 234 |
| **Records copied** | **39** (11 by the head, 28 by a quotation) |
| Lemmas | 32, of which 4 receive a new block |
| Records removed | 0 |

The copied records are mostly prefix spellings without assimilation that
Latin quotations attest (*adfectabat*, *adscenduntur*, *optruncavit*),
principal parts the candidate lacked (*avulsus*, *partum*, *pluvi*), and
archaic whole forms (*faximus*, *prohibessit*). The four new blocks belong
to lemmas whose own article writes the present: two lemmas without
principal parts, a deponent, and the curated lemma the second extension had
to refuse because the partition files its header with the nominal ones.

The proof is mechanical, and a private reading of the 39 passages found
two whose proving word supports the stem only indirectly: an adverb formed
on the participle, and a participial adjective quoted under the verb. A
third record is proved first by a word the baseline misreads, but a second
word of the same article proves it properly.

## What is measured

The combined qualification pins the three fingerprints in sequence and
measures the last extension alone, against the candidate before it, as it
did for the second.

Locally, without LISTALL:

| Measure | Result |
| --- | ---: |
| Records added / removed | 39 / 0 |
| Family cells covered before / after | 0 / 210 of 228 |
| Copied records without a covered cell | 3 |

The three records without a covered cell, and the one the family check
does not support, are whole-word records: a family is built by joining
endings to a stem, which a whole word does not have. Each of the four forms
is read under its lemma by the extended candidate and by none before it.

Over 519,142 synthetic forms (keys of the baseline verb index joined to
endings; not LISTALL), this extension loses no form the candidate before it
recognizes, removes no reading, adds 2,025, and recognizes 385 of the
3,774 baseline forms that candidate does not.

## Measurement on LISTALL — `24b4d8b`

The [dispatched run](https://github.com/defense-humanites/libmorpheus/actions/runs/49771562313)
succeeds in 27 minutes. Every field of its
[receipt](qualification/latin-combined-candidate-24b4d8b.json) outside the
`extension` section is identical to the receipt of the second extension,
[`83f4364`](qualification/latin-combined-candidate-83f4364.json). Inside it,
the first two stages are identical, and the baseline comparison of the
candidate before this extension, measured again, equals the one that
receipt archived.

| Measure | Two extensions | Three extensions |
| --- | ---: | ---: |
| Fingerprint | `bcf4f7f4…` | `71d680e7…` |
| Records | — | +39, none removed |
| LISTALL forms recognized | 854,944 | 856,699 |
| Forms the candidate before recognizes, no longer recognized | — | 0 |
| Readings added / removed | — | 6,261 / 9 |
| Baseline forms not recognized | 4,402 | **2,647** |
| Lemmas with such forms | 95 | 63 |
| Baseline readings kept | 2,017,334 | 2,023,595 |
| Baseline readings removed | 32,685 | 26,424 |
| Forms recognized beyond the baseline | 21,358 | 21,358 |

**1,755 baseline forms recovered**, under 32 lemmas fewer. All 1,755 newly
recognized forms are baseline forms: the extension recognizes nothing the
baseline does not.

The nine removed readings stand on three forms and are enclitic retries on
`-dum` that a new direct analysis displaces; each is reproduced on the form
stripped of its enclitic.

Against the combination, the three extensions together add 78 records and
remove none, lose no form, add 14,020 readings and remove 17, and recognize
2,766 of the 5,413 baseline forms the combination does not: 5,413 → 2,647.
98.71 % of the baseline readings are kept.

How the 1,755 forms distribute over the headings of the open decisions is
read by the residual loss attribution, which can now attribute this
candidate: its pinned comparison is 26,424 removed readings and 2,647 lost
forms.
