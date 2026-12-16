<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Residual-grammar extension of the Latin candidate

The bounded part of decision 4 of the
[open decisions](latin-open-decisions.md) was taken on 6 December 2026: a
second extension may create the blocks of headers whose grammar the
historical lexer skips, limited to the grammars where the header itself
imposes the conjugation, by a written infinitive or by an ending that
leaves no doubt. This page describes the recipe that follows,
`tools/extend-latin-residual-grammars.py`, what it leaves out, and what is
measured. Nothing is promoted.

## A second extension

The historical filters decide the conjugation of a header from the digit
that ends its grammar string, or from one of a few literal strings of
`conj1.l` and `latvb.l`. A header that writes neither yields no block: the
lexer echoes it and moves on. Like the
[vowel-initial extension](latin-vowel-initial-extension.md), this recipe
creates blocks the filters never emitted, so it is kept out of the
combination and applied after it:

- the eleven stages and their fingerprint `ec3fc3d4…` are unchanged;
- the first extension and its fingerprint `02cbcf07…` are unchanged: its
  tool was generalized to take a table of named grammars and of expected
  records, and its output on the combination is byte-identical;
- `extend()` applies the second extension to the output of the first and
  yields the extended candidate, `bcf4f7f4…`;
- a [third extension](latin-cited-witness-records-extension.md) now
  follows this one, on the output `bcf4f7f4…` measured here, which it leaves
  unchanged;
- the combined qualification pins one fingerprint per extension
  (`EXTENSION_SHA`), measures the extended candidate against the
  combination as before, and measures the last extension alone, against
  the extended candidate qualified before it, in `last_extension`.

## The nine named grammars

The recipe acts on a header only when its grammar fields are exactly one of
the nine entries below, in that order, and its headword has the ending the
entry names. A grammar is a single string or, for two entries, a sequence
of fields. In the pinned TEI, sixteen headers carry one of them.

| Grammar fields | Headword in | Read as | Why the class is not in doubt | Headers |
| --- | --- | --- | --- | ---: |
| `a_ri, a_tus` | `-or` | `a_ri` | the `conj1` literal `a_ri, a_tus, 1` less its digit | 1 |
| `a_tus sum` | `-or` | `a_ri` | the `conj1` literal `a_tus sum, 1` less its digit | 2 |
| `are` | `-o` | `a_re` | the infinitive, written without its macron | 5 |
| `la_bi` | `-la_bor` | `e^re` | the infinitive of a third-conjugation deponent | 1 |
| `se^cu_tus` | `-se^quor` | `cu_tus, 3` | `conj1` itself completes `cu_tus` to `cu_tus, 3` | 1 |
| `e_lo^cu_tus` | `-lo^quor` | `cu_tus, 3` | same | 1 |
| `i^tus` | `-e^or` | `i^tus, 2` | a literal of the lexer's table; the headword ending is the second conjugation's | 3 |
| `a_vi, a_tum` / `ari` / `1` | `-o` | `a_vi, a_tum, 1` | the regular parts and their digit, with an infinitive field between them | 1 |
| `others except Halm` / `spexi, spectum, 3` | `-spi^ci^o` | `spexi, spectum, 3` | the parts and their digit, after an editorial note | 1 |

The filters join consecutive grammar fields, so the two last entries reach
the lexer as one string it does not read (`a_vi, a_tum, ari, 1`). The
rewriting keeps one grammar field, the equivalent, and every other field of
the header in place.

## Proof of each created block

The four conditions of the first extension hold unchanged, and every
refusal is counted:

1. the header joins its TEI article (`source_rows()`), its grammar fields
   are one of the nine entries and its headword has the entry's ending;
2. the candidate has no block for the lemma;
3. the unchanged filters, fed the unchanged header, emit no record, and
   their echo of the header occurs exactly once in the candidate;
4. the same filters, fed the header with its grammar rewritten to the
   equivalent, emit exactly one block for that lemma.

Two conditions are added, because the equivalents here stand further from
what the header writes than a breve or a conjunction:

5. the records of the replayed block are those the entry names, in order:
   one `are_vb` derivative, with or without `dep`; one `conj3` present; a
   `conj3` or `conj2` present and a supine; a `conj3_io` present, a perfect
   and a supine;
6. where the header writes a participle, that participle, less its ending,
   closes the supine stem the filters emit from the point where the present
   stem meets it. A stem that repeats or misplaces the participle is
   refused.

The block replaces the echoed header where it stands. Nothing is computed
by the recipe itself: every record is the filters' output for the
equivalent.

The lexer's limits carry over. A written present has no `dep` mark, so the
deponents of the second and third conjugation receive the `conj2` or
`conj3` present the lexer gives its other deponents. The alternates of the
created blocks are not expanded.

Three created blocks differ from the witness on purpose. The witness gives
*consequor* and *eloquor* a present only; the header writes the participle
and the block carries its supine. The witness writes the present of
*aspicio* as a first conjugation; the header writes `3`, and the block
carries the `conj3_io` present the lexer derives.

## What is left out

By decision, three grammars the open decisions listed stay out:

- `a_vi`, a perfect alone: source and witness disagree on the class of the
  one curated lemma, and nine headers share the string;
- `ecferre`, the bare infinitive of an irregular compound;
- `i^lu^i` then `ultum, 4`, a perfect and a supine split between two
  fields.

Three situations are refused by the proof itself:

- four of the five `are` headers carry no part of speech, so the partition
  files them with the nominal headers, the verbal candidate source does not
  hold them and there is no echo to replace
  (`withheld_header_not_in_candidate`); one of them is a curated lemma.
  Admitting them would change which headers enter the candidate, not how a
  header is read;
- `na_tus, nasci` is not named for the same reason: its header's part of
  speech is a participial adjective, the partition files it with the
  participial headers and the verbal candidate source does not hold it;
- one `i^tus` header belongs to a lemma that already has a block
  (`withheld_candidate_block_exists`).

One header with the fields `or` / `a_vi, a_tum` / `1` and a second spelling
between them is not named either: the lexer reads it and attributes the
block to the second spelling. That is a defect of an emitted block, which a
repair would address, not an extension.

Three of the eleven created blocks belong to lemmas the curated witness
`vbs.latin` does not carry. The recipe is driven by the header, not by the
witness.

## What is measured

The combined qualification (`tools/qualify-latin-combined-candidate.py`)
checks:

- the fingerprint of each extension, in sequence;
- for the extended candidate against the combination, what it checked
  before: no record removed, the family cells of every created record, and
  over LISTALL no form lost, the readings added and removed, the enclitic
  displacement review and the comparison with the controlled baseline;
- for the last extension alone, the same against the extended candidate
  qualified before it, built into a trial of its own: no record removed,
  family cells, and over LISTALL no form lost, the readings added and
  removed, the displacement review, the baseline's lost forms before it and
  the number no longer lost.

Measured on a local replay of the chain from the pinned TEI (flex 2.6.4,
the runtime of `main`), without LISTALL:

| Measure | Result |
| --- | ---: |
| Combination reproduced | `ec3fc3d4…` |
| First extension reproduced | `02cbcf07…` |
| Headers of the nine named grammars | 16 |
| Blocks created | 11 |
| Refused: header not in the candidate / block exists | 4 / 1 |
| Records added / removed by this extension | 17 / 0 |
| Family cells covered before / after | 6 / 102 of 102 |
| Created records without a covered cell | 0 |
| Both extensions: records added, family cells | 39, 234 of 234 |

Over 519,142 synthetic forms (keys of the baseline verb index joined to
endings; not LISTALL), the second extension loses no form the candidate
before it recognizes, removes no reading, adds 983, and recognizes 63 of
the 3,837 baseline forms that candidate does not. On the forms the baseline
reads under the eleven lemmas, the extended candidate recognizes every one,
and reads each under the same lemma except twelve forms of *aspicio* that
carry first-conjugation endings, which come from the witness's present and
which the header does not support.

## Measurement on LISTALL — `83f4364`

The [dispatched run](https://github.com/defense-humanites/libmorpheus/actions/runs/47641013429)
succeeds in 27 minutes. Every field of its
[receipt](qualification/latin-combined-candidate-83f4364.json) outside the
`extension` section is identical to the receipt of the first extension,
[`b56955d`](qualification/latin-combined-candidate-b56955d.json). Inside it,
the first extension's stage is identical too, and the comparison of the
baseline with the candidate before this extension, measured again here,
equals the one that receipt archived (4,821 forms, 35,595 readings).

| Measure | First extension | Extended candidate |
| --- | ---: | ---: |
| Fingerprint | `02cbcf07…` | `bcf4f7f4…` |
| Records | — | +17, none removed |
| Family cells of the created records covered | 6 of 102 | 102 of 102 |
| LISTALL forms recognized | 854,335 | 854,944 |
| Readings | 2,154,660 | 2,158,941 |
| Forms the candidate before recognizes, no longer recognized | — | 0 |
| Readings added / removed | — | 4,284 / 3 |
| Baseline forms not recognized | 4,821 | **4,402** |
| Lemmas with such forms | 101 | 95 |
| Baseline readings kept | 2,014,424 | 2,017,334 |
| Baseline readings removed | 35,595 | 32,685 |
| Forms recognized beyond the baseline | 21,168 | 21,358 |

419 of the baseline forms the candidate before does not recognize are
recognized by the extended candidate, under six lemmas fewer. 609 forms are
newly recognized in all, 190 of them beyond the baseline.

The open decisions counted 417 lost forms under the two headings this
extension draws from, and 29 under the bare infinitives. The extension
reads only part of those lemmas, since three grammars stay out and five
named headers are refused, and it recovers 419 forms. How the 419 distribute over the headings was
not established when this was measured: the headings overlap, and the
residual loss attribution had not read an extended candidate. It has since:
see the headings after the two extensions in the
[measures for the policy decisions](latin-open-decision-measures.md).

The three removed readings stand on one form and are enclitic retries on
`-dum` that a new direct analysis displaces; each is reproduced on the form
stripped of its enclitic. No form the candidate before recognizes is lost,
which the run would have refused.

Against the combination, the two extensions together add 39 records and
remove none, cover 234 of 234 family cells, lose no form, add 7,759
readings and remove 8 (three forms, all `-dum` retries), and recognize
1,011 of the 5,413 baseline forms the combination does not: 5,413 → 4,402,
under 95 lemmas instead of 109.
