<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Measures for the policy decisions 1 and 2

Decisions 1 and 2 of the [open decisions](latin-open-decisions.md) are
policies. The [residual loss attribution](latin-residual-loss-attribution.md)
sizes each by the lemma of the lost readings, which says how many forms a
policy touches and not what a choice would have to rest on. This page
describes two measures that add that, and how the attribution now reads the
extended candidate. Nothing is admitted, no candidate changes, nothing is
promoted.

## The attribution reads the extended candidate

`tools/attribute-latin-residual-losses.py` takes two options:

- `--extended` attributes the extended candidate, the combination followed
  by its two extensions (`bcf4f7f4…`), in place of the combination. The tool
  refuses a candidate no receipt qualified: the extended candidate is pinned
  on the current runtime with the 32,685 removed readings and 4,402 lost
  forms of
  [`latin-combined-candidate-83f4364.json`](qualification/latin-combined-candidate-83f4364.json).
  The receipt names the candidate it attributed and both fingerprints.
- `--open-decisions` adds the section `open_decision_measures`, computed by
  `tools/measure-latin-open-decisions.py` on the same LISTALL pass.

`latin-residual-loss-attribution.yml` passes both by default. Its dispatch
input `candidate` can be set to `combination` to reproduce the earlier
receipts.

Both measures read only the forms the candidate no longer recognizes at
all, and take each lost form's baseline readings from the engine: lemma,
preverb and stem. The witness supplies membership and those stems; no
stem, form or lemma is published.

## Decision 1: what the article writes of a dossier's stems

A lost form read under a curated lemma that still has a candidate block was
read through a stem of the witness. The measure first says where that stem
stands:

| Stem state | Meaning |
| --- | --- |
| `witness_stem_absent_from_candidate_block` | the witness writes the stem, the candidate block does not |
| `witness_stem_respells_a_candidate_stem_with_u_or_v` | the candidate block writes the same stem with `v`; the witness writes it a second time with `u` |
| `witness_stem_in_candidate_block` | both write it; the form is lost for a reason this screen does not name (a class, a part) |
| `stem_outside_the_witness_block` | the baseline read the form through a stem the witness block of the lemma does not write |

A derivation (`:de:`) is matched as a beginning, since the engine reports a
derived form under the derivation's stem followed by a suffix.

Then it searches the article the lemma joins for what a per-dossier proof
could quote, and keeps the first tier that answers:

| Evidence | Meaning |
| --- | --- |
| `article_head` | before its first sense, the article writes a whole word that the baseline reads under the lemma through that stem |
| `latin_quotation` | a Latin quotation of the article does |
| `elsewhere_in_article` | the rest of its text does (unmarked for language, so an English word can match by accident) |
| `alternate_spelling_of_the_header` | no word, but the stem begins with a prefix spelling the header writes, or is the root of a whole alternate it writes |
| `nothing_in_article` | none of these |
| `no_article_join` | no header, or several, join the lemma |

References are left out of the search. The engine itself decides whether a
word is a form of the record, so the test is exact for whole words and
silent on everything else.

**This is a screen, not a proof.** Prose can support a record without
writing a whole form (`perf. -ivi`), and a word found is not yet a reading
of its passage. Neither count is a bound: a reading may reject a word the
screen found and accept prose that writes no whole form. The tiers say
where a per-dossier reading would start, and how much of the residue has
nothing in its article to start from.

The measure also counts the dossier lemmas whose witness block derives one
stem, in one class, both without and with the deponent mark, and files the
voice-only readings of the attribution under those lemmas or under the
other dossiers.

## Decision 2: what a lost composition is built on

A lost composition names a preverb and a base lemma: what follows the
preverb in its literal name, or in the single literal name `vbs.cmp.ml`
maps to the reported one. Three questions are asked of it.

- **Which decision governs the base.** The base lemma is classified as the
  attribution classifies any lemma. A composition whose base is a
  changed-definition dossier comes back when the dossier's stem does; one
  whose base has no candidate block belongs with the lemmas without
  definition.
- **Whether the candidate writes the composed stem** in the base's block:
  absent, present, present with `v` for `u`, or no block at all.
- **Whether the compound has an article.** The literal join of preverb and
  base is looked up among the candidate blocks and the projected headers,
  then under its other voice. An assimilated spelling is not searched, so
  `no_article_under_the_compound_name` overstates the compositions without
  any article.

## Local replay

On the local replay of the chain (pinned TEI, flex 2.6.4, runtime of
`main`), the real `prepare()` runs end to end on the extended candidate
over synthetic forms (keys of the baseline verb index joined to endings;
not LISTALL), with only the LISTALL fingerprint and the pinned counts
relaxed. Its receipt passes the publication filter of the workflow and
holds category names and counts only.

The synthetic forms spread every witness stem over a full set of endings,
so their proportions are not those of LISTALL and are not reported here.
Two observations of the replay do carry over as descriptions of what the
categories contain:

- every voice-only reading whose baseline voice is deponent falls under the
  one dossier lemma with a voice doublet, and every one whose candidate
  voice is deponent under the other dossiers;
- the u-for-v state is real: the witness writes some stems twice, with `v`
  and with `u`, the candidate once, and the baseline reads the u-spelled
  forms through the second.

The measurement on LISTALL is the dispatched run of
`latin-residual-loss-attribution.yml` on this branch; its receipt and
figures are added below once it has run.
