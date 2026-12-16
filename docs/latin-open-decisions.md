<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Open decisions on the Latin verbal candidate

This page was written when PR #18 was merged and is kept as it was put.
The state reached since, after two extensions and the measures of the two
policy decisions, is the section
[State at the close of the bounded recipes](#state-at-the-close-of-the-bounded-recipes--9-december-2026)
below: 4,402 forms. The decisions it left open were taken on 10 December
2026 and are recorded at its end.

After the [eleven-stage combination](latin-combined-candidate.md) the
controlled rebuilt baseline still recognizes **5,413 LISTALL forms** that
the candidate does not, and the
[residual loss attribution](latin-residual-loss-attribution.md) sizes each
of the open questions. None of them is a recipe in the sense used so far: a
rule proven from the source header and the historical lexer, applied to
blocks whose records are the lexer's own output. Each needs a choice about
what the candidate is allowed to contain. This page states the choices,
what each would cost or recover, and what a bounded tool could still do
within each once the choice is made. Lemma names, and individual stems or
written parts quoted to show a defect or a repair, appear only as examples;
every example is derivable from the public source header and the public
lexer. The candidate files, the per-lemma dossiers and any list of forms or
stems stay private, in the sessions that produced them. Each decision below
names the receipt that measures it; the receipts carry counts, categories
and fingerprints only. A form carrying readings of two categories is
counted under both, so the forms of the four headings below sum to 5,561
for 5,413 distinct forms. The repository maintainer decides, in
[issue #112](https://github.com/defense-humanites/libmorpheus/issues/112);
until then the default holds: nothing is admitted beyond the bounded
recipes and nothing is promoted. PR #18 was merged as a frozen research
archive with these decisions open.

The figures below are those of the analysis runtime of 21 October 2026. On
the runtime of release 0.4.5 and later the lost forms and their readings
are the same, heading for heading; 349 more removed readings stay
unmatched, each differing from a candidate reading of the same form and
lemma by its voice alone, 210 under the dossiers of decision 1 and 139
under the mapped compositions of decision 2 (see the
[runtime requalification](latin-runtime-requalification.md)).

## State at the close of the bounded recipes — 9 December 2026

The research resumed on 18 November 2026 with one aim: a clean close, made
of bounded recipes and measures, a documented residue, then a stop. It
stops here. Since the statement above was written:

- the candidate and its receipts were requalified on the analysis runtime
  of release 0.4.5 and later
  ([runtime requalification](latin-runtime-requalification.md));
- decision 3 was taken, and the
  [vowel-initial extension](latin-vowel-initial-extension.md) recovers 592
  forms;
- the bounded part of decision 4 was taken, and the
  [residual-grammar extension](latin-residual-grammars-extension.md)
  recovers 419 more;
- decisions 1 and 2 were measured
  ([measures for the policy decisions](latin-open-decision-measures.md));
  they were open at the close and were decided the next day, below;
- the question the requalification had raised about voice fell: no written
  supine stands under a deponent present.

Nothing was promoted. The production stem libraries are what they were; the
candidate files stay private; the repository holds the recipes, their
tests, and receipts of counts, categories and fingerprints.

### Where the candidate stands

Over the 1,033,579 forms of LISTALL, on the current runtime, against the
controlled rebuilt baseline, which recognizes 837,988 forms with 2,050,019
readings:

| Measure | Combination | Extended candidate |
| --- | ---: | ---: |
| Fingerprint | `ec3fc3d4…` | `bcf4f7f4…` |
| LISTALL forms recognized | 853,568 | 854,944 |
| Baseline forms recognized | 832,575 | 833,586 |
| Baseline forms not recognized | 5,413 | **4,402** (0.53 %) |
| Forms recognized beyond the baseline | 20,993 | 21,358 |
| Baseline readings kept | 2,012,151 | 2,017,334 (98.41 %) |
| Baseline readings removed | 37,868 | 32,685 |
| — matched by a candidate reading under another lemma | 24,168 | 21,003 |
| — on forms no longer recognized | 8,447 | 6,762 |
| — unmatched, on forms still recognized | 5,253 | 4,920 |

Receipts: `qualification/latin-combined-candidate-83f4364.json` and
`qualification/latin-residual-loss-attribution-d807584.json` for the
extended candidate, `qualification/latin-residual-loss-attribution-3f4e8ca.json`
for the combination.

### What the 4,402 forms are

A form is counted under each heading it has, so the headings sum to 4,459.

| Heading | Lost forms | Lemmas | State |
| --- | ---: | ---: | --- |
| Changed-definition dossiers (decision 1) | 2,249 | 39 | decided on 10 December: per dossier, on a proof from the article |
| Native preverb compositions (decision 2) | 1,523 | 38 | decided on 10 December: no policy of its own; 1,115 forms follow their base lemma |
| Deponent article for an active lemma (decision 4) | 312 | 8 | decided on 10 December: the rule of decision 1, no lemma-identity rule |
| No inflection field (decision 4) | 288 | 4 | decided on 10 December: the rule of decision 1 |
| No projected header (decision 4) | 31 | 3 | decided on 10 December: nothing admitted |
| Bare infinitive (decision 4) | 29 | 2 | left out: an irregular compound by decision, a header the verbal source does not hold |
| Several inflection fields (decision 4) | 27 | 1 | left out: parts split between two fields, by decision |
| Vowel-initial principal parts (decision 3) | 0 | — | recovered by the first extension |
| Other grammar string (decision 4) | 0 | — | recovered by the second extension |

### What each open decision now rests on

- **Decision 1.** The 2,249 forms were read through 58 witness stems. A
  per-dossier reading has a whole form written in the article to start
  from for 25 of them (1,278 forms) and an alternate spelling of the header
  for nine (462 forms). For 22 stems (379 forms) the article writes no form,
  and one lemma (130 forms) joins no single header. Reading the passages is
  the work that remains; the screen does not do it.
- **Decision 2.** 1,115 of the 1,523 forms need no policy of their own: 731
  come back with the dossier stem their base lacks, and 384 stand on a base
  without candidate block, which the rest of decision 4 governs. The
  question a policy on composition would still have to answer concerns the
  other 408 forms: 207 lost only through a stem the block of the base
  writes, and 201 whose base the screen does not identify.
- **Decision 4, what is left.** Three policies, unchanged: whether the
  active forms of a deponent article deserve a lemma of their own (312
  forms), and whether lemmas with no principal parts (288) or no article
  (31) are admitted on the witness alone. The 312 forms are not recognized
  at all by the candidate. The statement of decision 4 below says every
  such form is recognized under the deponent article; that holds for the
  forms the two voices share, not for these. On the local replay they are
  forms the deponent article does not yield, active endings for the most
  part.
- **Decision 5** was not touched: the nominal side, `vtags`, the irregular
  paradigms and the Hopper oracles have not been started.

### Seen and left

These were met while writing the two extensions and the measures. None was
examined further; each is stated as far as it was observed.

- The partition files four `are` headers without a part of speech with the
  nominal headers, and the header of *nascor* with the participial ones, so
  the verbal candidate source does not hold them. One of the four is a
  curated lemma with lost forms.
- The lexer reads one header of fields `or` / `a_vi, a_tum` / `1` with a
  second spelling between them, and attributes the block to the second
  spelling.
- The candidate block of *sequor*, whose header writes `se^cu_tus` and `3`
  in two fields, carries the supine stem `se^se^cu_t`.
- On the current runtime two LISTALL forms are recognized by neither side;
  they have not been identified.

### What would restart the work

A decision recorded in
[issue #112](https://github.com/defense-humanites/libmorpheus/issues/112).
The table at the end of this page says what each would start. Until then
the default holds: nothing is admitted beyond the bounded recipes and the
two extensions, and nothing is promoted.

### Decisions of 10 December 2026

The maintainer decided the four questions the close had left.

- **Decision 1: per dossier.** A witness record may enter the candidate
  only on a proof drawn from the article of its lemma. Admitting every
  witness record and admitting none are both set aside. The proof, the
  recipe and its measure are the work this decision starts; until they are
  qualified the 2,249 forms stay lost.
- **Decision 2: no policy of its own.** A composition follows its base
  lemma: it comes back when the stem of the base does. No header is
  invented for a composition, and a form recognized only through a
  composition on a stem a repair withdrew as wrong is not counted as a loss.
  The 408 forms the screen does not explain stay documented as they are.
- **Decision 4, what was left.** Lemmas without article (31 forms): nothing
  is admitted. Active forms under a deponent article (312) and lemmas
  without principal parts (288): the rule of decision 1 applies, a form
  enters only if the article writes it; no lemma-identity rule is added to
  `vbs.cmp.ml`. The three lemmas left out of the second extension stay out.
- **Decision 5: not opened.** The nominal side, `vtags`, the irregular
  paradigms and the Hopper oracles are outside this research.

Nothing is promoted by these decisions.

### After decision 1 — 16 December 2026

Decision 1 led to a third extension,
[cited witness records](latin-cited-witness-records-extension.md): a
witness record enters the candidate when the article of its lemma attests
it. It copies 39 records and removes none. Over LISTALL, against the same
controlled baseline (receipt `qualification/latin-combined-candidate-24b4d8b.json`):

| Measure | Two extensions | Three extensions |
| --- | ---: | ---: |
| Fingerprint | `bcf4f7f4…` | `71d680e7…` |
| LISTALL forms recognized | 854,944 | 856,699 |
| Baseline forms recognized | 833,586 | 835,341 |
| Baseline forms not recognized | 4,402 (0.53 %) | **2,647** (0.32 %) |
| Lemmas with such forms | 95 | 63 |
| Forms recognized beyond the baseline | 21,358 | 21,358 |
| Baseline readings kept | 2,017,334 (98.41 %) | 2,023,595 (98.71 %) |
| Baseline readings removed | 32,685 | 26,424 |

The [residual loss attribution](latin-residual-loss-attribution.md) of the
three-extension candidate (receipt
`qualification/latin-residual-loss-attribution-8ecda11.json`) distributes
the 2,647 forms as follows. A form is counted under each heading it has, so
the headings sum to 2,704.

| Heading | Two extensions | Three extensions |
| --- | ---: | ---: |
| Changed-definition dossiers (decision 1) | 2,249 forms, 39 lemmas | **1,130**, 24 |
| Native compositions, hyphenated (decision 2) | 1,107, 31 | 798, 19 |
| Native compositions, mapped (decision 2) | 416, 7 | 352, 6 |
| Deponent article for an active lemma (decision 4) | 312, 8 | 312, 8 |
| No inflection field (decision 4) | 288, 4 | 53, 1 |
| No projected header (decision 4) | 31, 3 | 31, 3 |
| Bare infinitive (decision 4) | 29, 2 | 1, 1 |
| Several inflection fields (decision 4) | 27, 1 | 27, 1 |

- **Decision 1.** The 1,130 dossier forms that remain were read through 35
  witness stems. The article writes nothing of 20 of them (353 forms), only
  an alternate spelling of the header for six (306), and a word elsewhere
  in its text for three (186). Three stems have a word in the head and one
  in a Latin quotation (155 forms); four stems, carrying 155 forms, are
  written by the candidate block already, so their forms are lost for
  another reason the rule does not reach. One lemma joins no single header
  (130 forms).
- **Decision 2.** 1,150 composition forms remain under 25 names. 806 still
  follow their base: 550 on a dossier stem the candidate block lacks, 256
  on a base without candidate block. 207 are lost although the block of
  the base writes the stem, and 137 have a base the screen does not
  identify.
- **Decision 4.** The active forms under a deponent article (312) do not
  move: their lemmas have no article of their own, and no lemma-identity
  rule was added. The lemmas without principal parts fall from 288 forms
  to 53.
- On recognized forms, 4,269 removed readings agree with no candidate
  reading (4,920 before), 2,511 of them under dossiers.

This is where the research stands. What remains rests on stems the
articles do not attest, on lemmas with no article of their own, and on
the losses this screen does not explain.

## 1. Changed-definition dossiers — 2,249 lost forms, 39 lemmas

**Decided on 10 December 2026: per dossier.** A witness record enters only
on a proof drawn from the article of its lemma; see the decisions of 10
December above. Measured on 7 December 2026, on the extended candidate: the
2,249 forms were read through 58 witness stems. The article writes a whole
form of 25 of them (1,278 forms), an alternate spelling for nine more (462
forms), and nothing of 22 (379 forms); one lemma is not joined to a single
header (130 forms). This is a screen of where a per-dossier reading would
start, not a proof. See the
[measures for the policy decisions](latin-open-decision-measures.md). The
statement of the decision is kept as it was put.

These are the 59 lemmas whose candidate block differs from the witness
block and whose source header the
[source review](latin-loss-source-review.md) read without finding a
recipe; the attachment repairs recovered 318 of their lost forms between the
six-stage and the eleven-stage combinations, and 2,327 of their removed
readings on recognized forms stay unmatched (1,396 duplicates). What
remains is the set of records the witness carries and the source does not
support as written: hand-corrected principal parts, alternates the article
mentions in prose, compounds the lexer cannot derive.

The choice: admit the witness records of a dossier when the article's prose
supports them (a per-dossier reading, 39 lemmas), admit none (the current
state), or admit all (the witness wins). A bounded tool can carry the first
option only lemma by lemma, with the quoted article passage as the proof,
along the lines of the quotation proof of the
[backlinked presents](latin-backlinked-present-classes.md).

Costs: the current state leaves the 2,249 forms lost; admitting all witness
records recovers them but reintroduces 2,327 readings no source header
supports as written and gives up the source-backed discipline of the
chain; the per-dossier option costs one proof per lemma and recovers only
what the article quotes. Evidence:
`qualification/latin-residual-loss-attribution-0f0d489.json`
(`completely_lost_forms_by_lemma_category` and
`unmatched_readings_by_lemma_category`, class
`curated_lemma_with_candidate_definition`) and
`qualification/latin-loss-source-review-8462af2.json` for the source
reading of each dossier; the dossiers themselves are private.

## 2. Native preverb compositions — 1,553 lost forms, 40 lemmas

**Decided on 10 December 2026: no policy of its own.** A composition
follows its base lemma, no header is invented, and a composition on a
withdrawn wrong stem is not a loss. Measured on 7 December 2026, on the
extended candidate: 1,523 forms remain under 38 names. 1,115 of them are lost with a stem of
their base lemma: 731 on a stem a changed-definition dossier lacks, which
decision 1 governs, and 384 on a base without candidate block, which the
rest of decision 4 governs. 216 are lost although the base's block writes
the stem, and 201 have a base the screen does not identify. See the
[measures for the policy decisions](latin-open-decision-measures.md). The
statement of the decision is kept as it was put.

The engine composes any preverb of its table with any indexed stem and
reports the lemma as `preverb-lemma`; `vbs.cmp.ml` maps some of those
names to articles. The baseline recognized 1,137 forms through compositions
(33 lemma names) and 416 through mapped compositions (7 names) that the
candidate's stems no longer support — including compositions on stems the
repairs withdrew because they were wrong (the 14 forms lost between nine
and eleven stages, *coetus* read as a supine of `co-` with a defective stem
of *expleo*). The readings are compositions, not articles: no source header
describes them.

The choice is a policy on composition, not a lexical one: whether the
candidate should carry explicit blocks for compositions the witness
recognized (which would mean inventing headers), whether `vbs.cmp.ml`
should keep mapping names whose base article the candidate lacks, and
whether a form recognized only through a composition on a withdrawn stem
counts as a loss at all. The attribution tool already separates the three
cases by count: `native_preverb_identifier:hyphenated` (1,137 forms, 33
names) and `native_preverb_identifier:mapped_composition` (416 forms, 7
names) in `qualification/latin-residual-loss-attribution-0f0d489.json`,
and `lost_forms_recognized_only_by_defective_readings.readings_by_origin`
(`native_preverb_composition`: 29 readings) in
`qualification/latin-combined-candidate-da8cd34.json` for the compositions
on withdrawn stems. Costs: inventing headers for compositions would add
records with no article behind them; keeping `vbs.cmp.ml` mappings whose
base article the candidate lacks keeps 416 forms recognized under names the
candidate cannot explain; counting withdrawn-stem compositions as losses
would make every repair of a wrong stem look like a regression.

## 3. Vowel-initial principal parts — 591 lost forms, 8 lemmas (7 with losses)

**Decided on 5 December 2026: yes, as an extension kept apart from the
combination.** The eleven-stage candidate stays the measure of what the
historical importers yield; the blocks below are created in a second
candidate with its own fingerprint and its own section of the combined
receipt. See the [vowel-initial extension](latin-vowel-initial-extension.md).
Measured over LISTALL, the extended candidate recognizes 592 of the 5,413
forms the combination loses, leaving 4,821 under 101 lemmas, and loses no
form the combination recognizes. The statement of the decision is kept as
it was put.

`is_spectype()` refuses any written part that begins with a vowel, so the
lexer emits no block at all for these headers; the witness wrote the blocks
by hand. The eight headers have four shapes:

| Shape | Lemmas | What the witness did | A bounded rule? |
| --- | ---: | --- | --- |
| Vowel-initial perfect or supine on a consonant root (`i^di, i^tum, 3` for *abdo*; `eptus, 3` for *adipiscor*; `i_tum, 3` for *ascisco*; `ole_vi, e_tum, 3` for *exolesco*) | 4 | appended the part to the stem (*abdo*), or replaced the root from its vowel (*adept*); one block is itself defective (`a-scisps`, `a-scispt`) | yes: the historical anchor rule applied to the vowel inside the root (last occurrence of the part's vowel in the root, else the root's first vowel, else the whole stem) reproduces the three correct witness blocks and the fourth block's intent; the present stem follows the lemma stripping the lexer already applies |
| Regular first conjugation with a spelling or an extra infinitive field (`a^vi, a_tum, 1`; `a_vi, a_tum, a_re, 1`) | 2 | `are_vb` | yes: the `conj1` filter's own regular shape, with the breve or the infinitive field disregarded |
| `-icio` compound written with an infinitive field first (`e^re, je_ci, jectum, 3`) | 1 | `abje_c`, `abject` | yes, with the `-jicio` rule already used for duplicate components |
| Alternative perfects joined by `and` (`i_vi, and ii, i_tum, 4`) | 1 | `ire_vb` derivative | the `or` alternative the lexer reads, with `and` accepted as its synonym |

A recipe here creates whole blocks from headers the lexer refused rather
than repairing blocks it produced. That is the decision: whether the
candidate may contain blocks the historical filter never emitted, provided
each comes from a header shape named in advance and from the lexer's own
stem derivation. If yes, one tool covers the four shapes (eight lemmas).
Evidence: class
`curated_lemma_without_definition:joined:vowel_initial_digit_grammar` in
`qualification/latin-residual-loss-attribution-0f0d489.json` (591 forms,
7 lemmas with losses; 413 unmatched readings) and the header shapes in
`qualification/latin-witness-backlog-screen-545281b.json`.

## 4. Curated lemmas without definition — 1,168 lost forms, 23 lemmas

**Decided on 6 December 2026 for the bounded part: yes, as a second
extension, limited to the grammars where the header itself imposes the
class.** Nine named grammars are read, by a written infinitive or an ending
that leaves no doubt; a perfect alone (`a_vi`), the irregular bare
infinitive (`ecferre`) and the parts split between two fields (`i^lu^i`
then `ultum, 4`) stay out, and the headers the verbal candidate source does
not hold are refused. See the
[residual-grammar extension](latin-residual-grammars-extension.md).
Measured over LISTALL, the extended candidate recognizes 419 of the 4,821
forms the first extension leaves, leaving 4,402 under 95 lemmas, and loses
no form the candidate before it recognizes. The lemma-identity and
admission policies of the three other categories were decided on 10
December 2026: nothing is admitted for the lemmas without article, and the
rule of decision 1 applies to the active forms under a deponent article and
to the lemmas without principal parts. The statement of the decision is
kept as it was put.

| Category | Lost forms | Lemmas | Source situation | Choice |
| --- | ---: | ---: | --- | --- |
| Deponent article for an active lemma | 403 | 9 | the article is deponent (*hortor*), the witness also lists the active lemma (*horto*) | lemma identity: whether active forms of a deponent article deserve a lemma of their own; every form is recognized under the deponent article, with a passive voice |
| No inflection field | 288 | 4 of 7 | the article gives no principal parts | admission without source support, or an infinitive/part the sense text quotes (a quotation proof) |
| Other grammar string | 247 | 3 of 8 | digit-less strings the lexer skips (`se^cu_tus`, `na_tus, nasci`, `a_tus sum`, `a_ri, a_tus`, `la_bi`) | a bounded rule is possible: the class from the headword ending and the infinitive or supine written, as the lexer does for `a_re`/`a_ri`; it needs the decision of question 3 |
| Several inflection fields, not consecutive | 170 | 2 of 4 | editorial notes between fields (`others except Halm`), split parts (`i^lu^i` then `ultum, 4`) | per-header reading; two lemmas |
| No projected header | 31 | 3 of 15 | the witness lemma has no article at all (variant spellings, late forms) | admission without source support |
| Bare infinitive | 29 | 2 | `ecferre`, `are` | the second is the regular `are` derivative; the first an irregular compound |

Three of these categories (voice variants, lemmas without article, lemmas
without parts) are the lemma-identity and admission policies the
[witness backlog screen](latin-witness-backlog-screen.md) isolated; the
other three can be reached by bounded rules once the policy of question 3
is settled. The alternate spellings and homograph numberings of the same
screen cost no form. Evidence: the
`curated_lemma_without_definition:*` classes of
`qualification/latin-residual-loss-attribution-0f0d489.json` and the
screen's receipt `qualification/latin-witness-backlog-screen-545281b.json`.

## 5. Beyond the verbal candidate

**Decided on 10 December 2026: not opened.**

The remaining 73 unmatched readings on recognized forms are non-verbal
(participles and nouns of verbal blocks, 68) or belong to lemmas none of the
four verbal inputs nor `vbs.cmp.ml` carries (5). The nominal side of the
reconstruction, `vtags`, the irregular paradigms (*subsum* without a
subjunctive) and the Hopper oracles have not been started, and no
production promotion is proposed until the questions above are settled.

The options are: leave these outside the PR (the current state), open a
separate research branch for the nominal reconstruction and `vtags`, or
fold the 68 non-verbal readings of verbal blocks into decision 1, since
they belong to the same dossiers. Evidence: class
`lemma_outside_curated_witness_and_candidate` and the
`readings_by_part_of_speech` breakdown in
`qualification/latin-residual-loss-attribution-0f0d489.json`.

## What a decision would start

| Decision | Tool to write | Expected effect | State on 10 December 2026 |
| --- | --- | --- | --- |
| 3 (blocks from refused headers), yes | one recipe for the four vowel-initial shapes | up to 591 forms, 8 lemmas, one LISTALL run | done: 592 forms |
| 4, digit-less grammars and split fields, yes | one recipe for the eight digit-less strings and the two split headers | up to 417 forms, 5 lemmas, one run | done for nine named grammars: 419 forms; three grammars left out by decision |
| 1, per-dossier quotation proofs | a quotation-proof tool over the 39 dossiers | per lemma, measured on each | decided: per dossier; the proof and its recipe are to be written (34 of 58 stems have a word or a spelling in the article) |
| 4, voice variants | a policy in `vbs.cmp.ml` or a lemma-identity rule | 403 forms become recognized under their own lemma, or stay under the article | decided: no rule of its own, the rule of decision 1 applies; 312 forms after the extensions |
| 2, compositions | a policy on `vbs.cmp.ml` and on losses through withdrawn stems | redefines what the 1,553 forms count as | decided: no policy; 1,115 of 1,523 forms follow their base lemma, 408 stay documented |
