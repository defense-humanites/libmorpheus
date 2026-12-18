<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Forms the Latin candidate recognizes beyond the baseline

Every measure of the Latin research so far asked what the candidate loses
against the controlled rebuilt baseline. The three-extension candidate
(`71d680e7…`) also recognizes 21,358 LISTALL forms that the baseline does
not recognize at all
([state after decision 1](latin-open-decisions.md)). This page describes
how those forms are classified, by
`tools/measure-latin-beyond-baseline.py`, and what the classes say. Nothing
is promoted and nothing is admitted.

## The question

A form the candidate adds can be vocabulary of Lewis & Short that the
curated witness lacks, which would be a gain for the analyzer, or an
analysis the historical filters produce wrongly. The classes below tell
the cases apart as far as the stem libraries can, without a corpus.

## The classes

Each form is filed under the first class that fits one of its candidate
readings:

| Class | The candidate reads the form |
| --- | --- |
| `witness_lemma_witness_stem` | under a witness lemma, through a stem its witness block writes: lemma and stem are known, and the witness does not derive this ending, class or part |
| `witness_lemma_new_stem` | under a witness lemma, through a stem its witness block does not write |
| `spelling_of_a_witness_lemma` | under a lemma the witness does not hold, but whose name is a witness lemma once numbering, u and v, or the assimilation of a prefix are set aside |
| `composition` | through a preverb, under a lemma the witness does not hold |
| `lemma_outside_witness` | under a lemma the witness does not hold in any of these ways |

Each class also counts:

- the forms whose candidate readings all come through an enclitic retry;
- whether the article of the lemma writes the form itself, before its first
  sense, in a Latin quotation or elsewhere;
- the readings by part of speech.

`tools/attribute-latin-residual-losses.py --beyond-baseline` adds the
section `beyond_baseline` to the attribution receipt, on the same LISTALL
pass; `latin-residual-loss-attribution.yml` passes it for the extended
candidate. The run refuses a count of forms that differs from the
baseline comparison.

## A private look on the quotations of the dictionary

LISTALL cannot be read locally. As a proxy, the 118,769 distinct words of
the Latin quotations of Lewis & Short were run through the real tool:
271 of them are recognized by the candidate and not by the baseline.

| Class | Forms | Lemmas | Written in a quotation of the lemma's own article |
| --- | ---: | ---: | ---: |
| `witness_lemma_witness_stem` | 46 | 28 | 27 |
| `witness_lemma_new_stem` | 110 | 69 | 58 |
| `spelling_of_a_witness_lemma` | 15 | 11 | 2 |
| `composition` | 31 | 20 | 10 |
| `lemma_outside_witness` | 69 | 33 | 7 |

A private reading of a sample of each class found:

- mostly genuine forms: older spellings the witness does not derive
  (*lacrumo*, *conplexus*, *opsonavit*), parts and endings of known verbs,
  and rare verbs of the source the witness lacks (*satago*, *umecto*,
  *arrigo*);
- a minority of homographs: a noun or adjective form that a rare verb of
  the source also yields (a plural of *Venus* read under *venero*, of
  *holus* under *holero*). The verb reading is morphologically valid; it is
  rarely the right one in context;
- Greek words in Latin dress read as Latin verbs, in a few cases.

The quotations are a small and biased sample: they are what the
dictionary chose to cite. The proportions over LISTALL are what the run
measures.

The measurement on LISTALL is the dispatched run of
`latin-residual-loss-attribution.yml` on this branch; its receipt and
figures are added below once it has run.
