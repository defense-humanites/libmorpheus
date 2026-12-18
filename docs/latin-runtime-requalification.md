<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Requalifying the Latin research on the current analysis runtime

The receipts archived by PR #18 were measured on the analysis runtime of
21 October 2026 (base `8085e2d`, before native release 0.4.5). Release 0.4.5
resolved the `pp_su` stem class (issue #37), and Latin analysis has not
returned the same readings since. The research resumes from
[issue #112](https://github.com/defense-humanites/libmorpheus/issues/112);
its first step is to measure the [combined candidate](latin-combined-candidate.md)
again on the runtime of `main`. This page records what moved, what the
qualifiers do about it, and how the measurement is run. Nothing is promoted
and no recipe changes.

## What the runtime changed

Both runtimes were built from the repository (`morpheus`,
`morpheus_stemlib_production_latin`, `cruncher`; GCC 13.3, Linux x86-64) at
`8085e2d` and at `f25fa92`, and compared on the controlled Perseids
baseline.

| Object | `8085e2d` | `f25fa92` |
| --- | --- | --- |
| `steminds/nomind`, `nomind.lindex`, `vbind`, `vbind.lindex` | identical | identical |
| `endtables/out/pp4.out` | `62b662c8…` | `3955d877…` |
| `endtables/indices/nendind` | `60fc1bb1…` | `44b715c5…` |
| `derivs/out/are_vb.out`, `ire_vb.out`, `reg_conj.out` | — | differ |

The stem indexes do not move, so the index fingerprints pinned by the
qualifiers are expected to hold. The ending tables are the ones release
0.4.5 documents: they carry `PP_SU|01` where the historical ones carried the
all-ones value of an unknown class.

Analysis differs in one respect, the one the 0.4.5 changelog states. Probed
with synthetic lemmas through the qualifiers' own trial builder:

| Records of the lemma | Participle (`-atus`) at `8085e2d` | at `f25fa92` |
| --- | --- | --- |
| `:de:` stem `are_vb dep` | passive | **deponent** |
| `:vs:` stem `conj1 dep` and `:vs:` stem `pp4` | passive | passive |
| `:vs:` stem `conj1` and `:vs:` stem `pp4` | passive | passive |

A participle is deponent when its fourth-principal-part key carries `dep`,
which a deponent derivation hands down; the future participle and the
supine of such a derivation follow. A written supine record carries no flag
(`latvb.l` prints `pp4` alone) and stays passive even under a deponent
present. Finite forms are unchanged: the passive endings of a deponent
derivation still report the passive voice.

Reading counts move with the voice: some forms keep their passive
participle reading and gain the deponent one beside it (the 0.4.5 changelog
notes it for *ingressus*). Over 519,142 synthetic forms (the 9,375
alphabetic keys of the baseline `vbind` joined to 56 endings; not LISTALL),
`cruncher` reports 18,170 participle readings under 533 lemmas with another
voice, and 65 forms with 172 more readings. It also prints another
part-of-speech letter before 7,030 supine readings; the API reports those as
verbal on both runtimes, so that difference stops at the display. Through
the API, on every seventh form, the rows go from 86,327 to 86,433.

## What that does to the qualifiers

| Pinned value | Depends on | Under the current runtime |
| --- | --- | --- |
| TEI `56061ca…`, reference filter output `22196e56…`, candidate `6caf089d…`, stage and combined fingerprints (`ec3fc3d4…`), recipe counts | source, lexer, recipes | unchanged |
| LISTALL input `1df0800f…`, 1,033,579 distinct forms | LISTALL | unchanged |
| Index fingerprints of the original candidate | stem indexes | expected unchanged (the baseline indexes are) |
| Family cells of the added records (4,404 of 4,404) | voice of written `pp4` records and of finite forms | expected unchanged |
| **2,100,530 analysis rows of the original candidate** | reading counts | **moves** |
| Every LISTALL reading count of a receipt | reading counts | moves |
| Lemma identity: 24,168 readings matched at ten fields, none at nine | voice | readings of voice variants move from ten fields to nine on participles |
| Baseline comparison the residual loss attribution checks (37,519 removed readings, 5,413 lost forms) | reading counts | the removed readings move |
| Historical complete-loss reproduction of the loss source review (`reproduce-latin-complete-losses.py`: 2,048,328 baseline rows, 6,789 forms, private difference fingerprint) | reading counts and voice | cannot reproduce |

The row count was pinned as a literal in eleven qualifiers, checked after
the LISTALL passes: on the current runtime each of them would have failed at
the end of its run. It is now pinned once, per runtime, in
`tools/qualify-latin-historical-source-candidate.py`:

- `ORIGINAL_ROWS` maps a runtime to the rows qualified for it. A runtime is
  named by the SHA-256 of the fourth-principal-part ending table its
  controlled baseline builds (`Latin/endtables/out/pp4.out`), the table the
  0.4.5 change rewrote. It holds the runtime of the receipts archived by
  PR #18 (`62b662c8…` → 2,100,530) and the current one, measured below
  (`3955d877…` → 2,102,153).
- `original_rows_differ()` replaces the literal in the eleven qualifiers. A
  qualified runtime keeps the exact check. A runtime without a qualified
  count is measured, not refused.
- The combined receipt gains `global_listall.original_candidate_rows`: the
  table fingerprint, the measured rows and the qualified count (`null` on a
  first measurement).

The native supine test, which fourteen of the fifteen `latin-*.yml`
workflows run before their LISTALL passes, now asserts the voice rule of the table above with synthetic
lemmas. A runtime that changes the rule again stops a run in its first
minutes.

A local smoke exercised the global part of the combined qualifier on both
runtimes, with surrogate inputs (two subsets of the baseline verbs as the
two candidates, 57,683 synthetic forms): identical-root control, comparison,
displacement review, baseline comparisons and both lemma-identity reviews
complete on each. On the current runtime the lemma-identity review reports
nine-field matches (16, with voice pairs passive→deponent, active→deponent
and deponent→passive) where the earlier runtime reports none, and ten-field
matches fall from 511 to 495.

## First measurement on the current runtime — `69ba91c`

The [dispatched run](https://github.com/defense-humanites/libmorpheus/actions/runs/44289719751)
succeeds in under 17 minutes, 12 of them in the four LISTALL passes (the
last run on the earlier runtime posted its receipt after 33 minutes). The
[aggregate receipt](qualification/latin-combined-candidate-69ba91c.json)
carries counts, categories and SHA-256 values only. It is compared here
with the receipt of the earlier runtime,
[`8bfd450`](qualification/latin-combined-candidate-8bfd450.json).

Nothing that depends on the source, the lexer or the recipes moves: the
eleven stage fingerprints and their counts, the combined source
`ec3fc3d4…`, the +734 / −140 records, the four index fingerprints of the
original candidate and of the trial, the family cells (4,404 of 4,404
covered after, 132 before), the 823 historical readings restored on family
forms and the enclitic displacement review are identical.

| Measure | Earlier runtime | Current runtime | Change |
| --- | ---: | ---: | ---: |
| Readings of the original candidate | 2,100,530 | 2,102,153 | +1,623 |
| Readings of the combined candidate | 2,149,567 | 2,151,190 | +1,623 |
| Readings of the controlled baseline | 2,048,328 | 2,050,019 | +1,691 |
| Forms recognized by the combined candidate | 853,570 | 853,568 | −2 |
| Forms recognized by the original candidate | 847,750 | 847,748 | −2 |
| Forms recognized by the baseline | 837,990 | 837,988 | −2 |
| Forms the combination gains / loses over the original | 5,895 / 75 | 5,895 / 75 | 0 |
| Baseline forms the combination does not recognize | 5,413 | 5,413 | 0 |
| Readings on those forms | 8,447 | 8,447 | 0 |
| Baseline forms the original does not recognize | 6,789 | 6,789 | 0 |
| Baseline readings kept by the combination | 2,010,809 | 2,012,151 | +1,342 |
| Baseline readings removed by the combination | 37,519 | 37,868 | +349 |
| Readings added by the combination | 138,758 | 139,039 | +281 |
| Historical readings no longer removed | 4,255 | 4,255 | 0 |
| Completely lost forms no longer lost | 1,376 | 1,376 | 0 |

Each of the three sides recognizes two forms fewer, and every comparison
counts the same two more forms as recognized by neither side. The receipt
does not name them. On the synthetic list the one form that lost every
reading was a nominal stem read with a supine ending, a reading only the
all-ones stem type allowed; whether the two LISTALL forms are of that kind
is not established.

Lemma identity among the readings the combination still removes:

| Measure | Earlier runtime | Current runtime |
| --- | ---: | ---: |
| Removed readings | 37,519 | 37,868 |
| Matched at ten fields | 24,168 | 21,441 |
| Matched at nine fields (voice differs) | 0 | 2,727 |
| Matched, total | 24,168 | 24,168 |
| Without lemma match on recognized forms | 4,904 | 5,253 |
| On completely lost forms | 8,447 | 8,447 |
| Active lemma matched by deponent, ten / nine fields | 5,911 / 0 | 3,742 / 1,489 |
| Deponent lemma matched by active, ten / nine fields | 4,132 / 0 | 2,860 / 1,136 |

The matched total is unchanged; 2,727 matches move from ten fields to nine
because a deponent participle no longer shares the voice of its active
doublet. The nine-field voice pairs are passive→deponent 785,
active→deponent 693, deponent→passive 608, deponent→active 561,
none→deponent 45 and deponent→none 35. The voice variants counted under
the two voice relations fall from 10,043 to 9,227: the review looks for a
ten-field match before a nine-field one, and 816 readings that no longer
match their voice doublet at ten fields match a native composition there
instead (+544, +136 and +136 under the three composition relations). The
349 additional removed readings all fall among the
readings without lemma match: the baseline gains 1,691 readings where the
candidates gain 1,623.

The measured rows are pinned in `ORIGINAL_ROWS`. The receipts of the
earlier runtime stay as they are: they are the measurements of their
runtime, and the figures of [latin-combined-candidate.md](latin-combined-candidate.md)
and of the [open decisions](latin-open-decisions.md) remain those. The
sizes of the open decisions do not move with the runtime: the 5,413 lost
forms and their 8,447 readings are the same.

## Running a measurement

1. Dispatch `latin-combined-candidate.yml` on a branch that has an open
   pull request. Both publication steps look for an open pull request on
   the dispatched branch; on `main` the receipt, or the exception lines of
   a failure, stay in the run log.
2. The run takes four full LISTALL passes and needs prior agreement, like
   every LISTALL qualification.
3. On a runtime without a qualified count, add the measured rows to
   `ORIGINAL_ROWS` under the posted table fingerprint and archive the
   receipt under `docs/qualification/`.

## Residual loss attribution on the current runtime — `f9d5d51`

The attribution tool checked, after its LISTALL pass, the baseline
comparison of the qualified combination: 37,519 removed readings and 5,413
lost forms for `ec3fc3d4…`. The combined receipt above gives 37,868 and
5,413 on the current runtime, so the check is pinned per combination and per
runtime as well (`QUALIFIED_BASELINE_COMPARISON` in
`tools/attribute-latin-residual-losses.py`), from the combined receipt of
each runtime. A combination that no receipt qualified on the runtime at hand
is refused before any analysis, since the combination is qualified first.
The receipt of the attribution names its runtime
(`runtime_ending_table_sha256`).

The [dispatched run](https://github.com/defense-humanites/libmorpheus/actions/runs/44299413400)
succeeds in under nine minutes. Its
[receipt](qualification/latin-residual-loss-attribution-f9d5d51.json) is
compared with the one of the earlier runtime,
[`0f0d489`](qualification/latin-residual-loss-attribution-0f0d489.json).

| Measure | Earlier runtime | Current runtime |
| --- | ---: | ---: |
| Completely lost forms | 5,413 | 5,413 |
| Readings on those forms | 8,447 | 8,447 |
| Removed readings matched by lemma identity | 24,168 | 24,168 |
| Unmatched readings on recognized forms | 4,904 | 5,253 |
| of which under changed-definition dossiers (decision 1) | 2,327 | 2,537 |
| of which under mapped compositions (decision 2) | 129 | 268 |
| of which differing from a candidate reading by voice alone | 0 | 349 |

The table of completely lost forms by lemma category is identical, row for
row: the sizes of the [open decisions](latin-open-decisions.md), which are
counted in lost forms, do not move. So are the lemma categories and every
other class of unmatched readings, hyphenated compositions (1,710), curated
lemmas without definition and readings identical at a lower multiplicity
(2,105) included.

The 349 additional unmatched readings are one class: each differs from a
candidate reading of the same form, under the same lemma, by its voice and
by nothing else. 210 fall under the changed-definition dossiers (68 lemmas
instead of 67) and 139 under the mapped compositions.

### Which voice stands on which side — `3f4e8ca`

The attribution receipt now names, for those readings, the voice the
baseline reports and the voice the candidate reports, by lemma category and
by mood and tense. The
[run](https://github.com/defense-humanites/libmorpheus/actions/runs/44365608629)
dispatched on `3f4e8ca` posts a
[receipt](qualification/latin-residual-loss-attribution-3f4e8ca.json)
identical to `f9d5d51` in every earlier field.

| Baseline → candidate | Form | Dossiers (readings / lemmas) | Mapped compositions (readings / lemmas) |
| --- | --- | ---: | ---: |
| passive → deponent | perfect participle | 72 / 2 | 69 / 2 |
| active → deponent | future participle | 66 / 2 | 66 / 1 |
| none → deponent | supine | 4 / 2 | 4 / 1 |
| deponent → passive | perfect participle | 33 / 1 | — |
| deponent → active | future participle | 33 / 1 | — |
| deponent → none | supine | 2 / 1 | — |

In 281 of the 349 readings the candidate is the deponent side, in 68 the
baseline is, and a handful of lemmas carries them all: two and one under
the dossiers, two under the compositions.

The local replay of the chain on the pinned TEI, over synthetic forms,
finds the same two kinds under the dossiers and shows what they are:

- **Candidate deponent, baseline passive.** The article's headword is
  deponent and the lexer marks its derivation `dep`; the curated witness
  writes the same verb without that mark, as an unmarked derivation
  (*dispertior*) or as a conjugation with a written supine (*punior*).
  Since release 0.4.5 the mark decides the voice of the participles.
- **Baseline deponent, candidate passive.** The witness records one lemma
  with both an active and a deponent derivation of the same stem
  (*incarno*); the candidate carries the active one only.

Neither kind is a reading the candidate lacks through a lexer defect, and
neither is the case first supposed here, a written supine under a deponent
present: no rule on written supines follows. The first kind is the
candidate following its source where the witness does not mark the
deponent; the second is one witness doublet, which belongs with the
changed-definition dossiers of decision 1. The receipt gives the counts
over LISTALL; that its lemmas are the ones of the local replay is likely
from the matching lemma counts, not established.

The [measures for the policy decisions](latin-open-decision-measures.md)
have since established the second kind over LISTALL: the 68 readings whose
baseline voice is deponent all fall under the one dossier lemma whose
witness block derives a stem both as an active and as a deponent, and the
142 dossier readings whose candidate voice is deponent all fall under other
dossiers.

## What is not part of the resumption

The witness backlog screen (`latin-witness-backlog.yml`) reads no analysis:
it compares the candidate with the curated witness and does not depend on
the runtime.

The historical complete-loss reproduction of
`tools/reproduce-latin-complete-losses.py`, which only the loss source
review runs (`latin-loss-source-review.yml`), is bound to the earlier
runtime by its row counts (2,048,328 baseline and 2,100,530 candidate rows,
now 2,050,019 and 2,102,153) and by the fingerprint of a private difference
file that carries the voice. It documents the losses as first measured.

## Release 0.7.0: a runtime the ending table does not name

On 18 December 2026 the residual loss attribution of the three-extension
candidate failed on `main`: the baseline comparison no longer matched the
receipt it was pinned with. Release 0.7.0 changed the Latin engine, not its
tables:

- a word in capitals, or with a capital V, is read as its lower-case form
  (`77dc432`, `3e0189f`, `cc3726f`);
- a word the engine spells longer than its input is no longer cut short
  (`f069907`).

The stem libraries and every ending table are byte-identical to those of
release 0.6.0, so the runtime kept its name, the SHA-256 of `pp4.out`, while
its analyses moved. Over the 222,902 distinct words of the pinned TEI the
two engines differ on 926: 922 with a capital letter, of which 745 are now
recognized and were not, and 4 lower-case words with capitals inside them.

A runtime is now named by two digests, joined by `+`:

1. the SHA-256 of the fourth-principal-part ending table the controlled
   baseline builds, as before;
2. the SHA-256 of the engine's status and analysis count, on that
   baseline, for each word of `RUNTIME_PROBE` in
   `tools/qualify-latin-historical-source-candidate.py`: thirty-seven
   words, among them words in capitals and with a capital V where release
   0.7.0 shows.

Built locally at the parent of the 0.4.5 merge and at `b14782a` (16
December), the earlier engines give the same probe digest, `4ad279cd…`,
under their two tables; `main` gives `dd27eb97…`. The pins of the earlier
runtimes are renamed with that probe and keep their values. Every
qualifier passes the library to the runtime name. A runtime not yet
qualified is still reported, not refused, so the combined qualification
can measure the counts to pin for release 0.7.0.

A probe is a sample: an engine change that none of its words shows keeps
the runtime's name. Such a change is still caught, after the LISTALL pass,
by the pinned counts, as this one was.

### Measurement on release 0.7.0 — `8efa08d`

The [combined qualification](https://github.com/defense-humanites/libmorpheus/actions/runs/50370492667)
dispatched on this runtime succeeds in 35 minutes
([receipt](qualification/latin-combined-candidate-8efa08d.json)). Every
source fingerprint and every extension stage is unchanged; only the
LISTALL counts move.

| Measure | Release 0.6.0 | Release 0.7.0 |
| --- | ---: | ---: |
| Original candidate, analysis rows | 2,102,153 | 2,102,630 |
| Baseline forms recognized | 837,988 | 838,047 |
| Baseline readings | 2,050,019 | 2,050,477 |
| Combination: baseline forms not recognized | 5,413 | 5,411 |
| Combination: baseline readings removed | 37,868 | 37,919 |
| Two extensions: forms not recognized / readings removed | 4,402 / 32,685 | 4,400 / 32,736 |
| Three extensions: forms not recognized / readings removed | 2,647 / 26,424 | 2,645 / 26,475 |
| Three extensions: LISTALL forms recognized | 856,699 | 856,760 |
| Forms recognized beyond the baseline | 21,358 | 21,358 |

The baseline recognizes 59 more forms; each candidate recognizes 61 more of
them, so two forms leave the lost under every candidate. The number of
forms recognized beyond the baseline does not change. The counts of the new runtime are
pinned: `ORIGINAL_ROWS` in the candidate qualifier, and the three baseline
comparisons in the residual loss attribution.

## Limits

The local counts of the first section come from synthetic forms on the
controlled baseline, not from LISTALL. The ten separate trial qualifiers
share the per-runtime pin, now qualified for the current runtime, but were
not re-run: their archived receipts remain those of the earlier runtime.
The two forms no longer recognized have not been identified. The voice
pairs of the 349 voice-only readings are read from a receipt; the blocks
behind them were examined on the local replay over synthetic forms, not
over LISTALL.
