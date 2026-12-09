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
The replay showed what two categories contain before the run measured them:

- every voice-only reading whose baseline voice is deponent falls under the
  one dossier lemma with a voice doublet, and every one whose candidate
  voice is deponent under the other dossiers. LISTALL confirms it;
- the witness writes some stems twice, with `v` and with `u`, the candidate
  once, and the baseline reads the u-spelled forms through the second. On
  LISTALL this concerns two lost forms.

## Measurement on LISTALL — `d807584`

The [dispatched run](https://github.com/defense-humanites/libmorpheus/actions/runs/47784941977)
succeeds in nine minutes on the extended candidate `bcf4f7f4…` and
reproduces the comparison its fingerprint is pinned with: 32,685 removed
readings, 4,402 completely lost forms. The
[receipt](qualification/latin-residual-loss-attribution-d807584.json) holds
counts, categories and SHA-256 values only.

### The headings after the two extensions

The attribution of the combination on the same runtime is
[`3f4e8ca`](qualification/latin-residual-loss-attribution-3f4e8ca.json). A
form is counted under each category it has, so the headings overlap.

| Heading (completely lost forms, lemmas) | Combination | Extended candidate |
| --- | ---: | ---: |
| Changed-definition dossiers | 2,249, 39 | 2,249, 39 |
| Native compositions, hyphenated | 1,137, 33 | 1,107, 31 |
| Native compositions, mapped | 416, 7 | 416, 7 |
| Vowel-initial principal parts | 591, 7 | 0 |
| Other grammar string | 247, 3 | 0 |
| Several inflection fields | 170, 2 | 27, 1 |
| No inflection field | 288, 4 | 288, 4 |
| Bare infinitive | 29, 2 | 29, 2 |
| Deponent article for an active lemma | 403, 9 | 312, 8 |
| No projected header | 31, 3 | 31, 3 |
| **Distinct forms** | **5,413** | **4,402** |

The headings drop by 1,102 in all for the 1,011 forms the two extensions
recover. Besides the three headings they were written for, the extensions
recover 91 forms under a deponent article for an active lemma and 30 under
hyphenated compositions. The dossiers and the mapped compositions do not
move.

On recognized forms, 4,920 removed readings agree with no candidate reading
(5,253 for the combination), 2,762 of them under dossiers (2,537): a lemma
that gains a block through an extension becomes a dossier for the witness
readings the block does not reproduce. 1,938 of the 4,920 are exact copies
kept at a lower multiplicity.

### Decision 1: 2,249 forms, 39 lemmas, 58 witness stems

| What the article writes of the stem | Stems | Lost forms |
| --- | ---: | ---: |
| A whole word in its head | 9 | 374 |
| A whole word in a Latin quotation | 12 | 601 |
| A whole word elsewhere in its text | 4 | 303 |
| An alternate spelling of the header only | 9 | 462 |
| Nothing | 22 | 379 |
| No single header joins the lemma | 2 | 130 |

A form is filed under the best evidence of the stems it was read through.

- **1,278 forms (57 %) rest on 25 stems of which the article writes a whole
  form**, and 462 (21 %) on nine stems that an alternate spelling of the
  header announces. 379 forms (17 %) rest on 22 stems the article writes
  nothing of, and 130 on a lemma no single header joins.
- By lemma: for 22 of the 39 every stem has a word or a spelling, for two
  some have, for 14 none has, and one lemma is not joined.
- 2,113 forms were read through 52 witness stems absent from the candidate
  block. 146 were read through four stems the candidate block writes too;
  133 of those have a word in the head of the article. Two forms rest on a
  u-for-v respelling and one on a stem outside the witness block.
- 50 of the lost forms are themselves written in their article.
- The 68 voice-only readings whose baseline voice is deponent all fall
  under the one dossier lemma whose witness block derives a stem both as an
  active and as a deponent; the 142 whose candidate voice is deponent all
  fall under other dossiers. That lemma has no lost form.

### Decision 2: 1,523 forms, 38 names

| Base lemma of the composition | Lost forms |
| --- | ---: |
| A changed-definition dossier | 938 |
| — whose candidate block lacks the composed stem | 731 |
| — whose candidate block writes the composed stem | 216 |
| A curated lemma without candidate block | 384 |
| — bare infinitive | 128 |
| — deponent article for an active lemma | 256 |
| Not identified (four mapped names) | 201 |

| Article under the literal compound name | Lost forms |
| --- | ---: |
| A candidate block | 287 |
| A projected header without block | 69 |
| An article under the other voice | 224 |
| None found | 742 |
| Base not identified | 201 |

- **1,115 of the 1,523 forms are lost with a stem of their base**: 731 on a
  dossier stem the candidate block lacks, 384 on a base that has no
  candidate block. They belong to the decision that governs the base, not
  to a policy of their own. On the local replay, restoring the witness-only
  records of two dossier bases brought back every lost form of their
  compositions, under the composed name, while an untouched composition
  stayed lost. The 384 forms on a base without block were not replayed.
- 216 forms are lost although the candidate block of the base writes the
  composed stem. This screen does not say why. Nine of them also carry a
  reading on a stem the block lacks, so 408 forms stand outside the 1,115:
  these 207 and the 201 below.
- 201 forms belong to four mapped names for which `vbs.cmp.ml` gives no
  single literal composition with the reported preverb.
- 580 forms have an article of their own under the compound name or its
  other voice (287, 69 and 224); 742 have none under the literal name.

A reading here is a distinct lemma, preverb and stem of a form, so the
receipt counts 1,546 of them where the attribution counts 2,240 readings
with their multiplicities.
