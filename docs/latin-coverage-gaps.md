<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Why some Latin words have no analysis

The [coverage measure](corpus-coverage.md) counts the Latin words of four
treebanks that the analyzer leaves without analysis. This page sorts those
words by cause, with `tools/diagnose-latin-coverage-gaps.py`, so that each
cause can be weighed and corrected on its own. It changes nothing in the
stem library.

## Run it

With the corpora of the coverage measure at its revisions, and a native
build of the library and of the Latin stem library:

```sh
python3 tools/diagnose-latin-coverage-gaps.py --corpora CORPORA \
  --library build/libmorpheus.so --stemlib build/stemlib-production/latin \
  --source stemlib/Latin > gaps.json
```

The report holds counts only. `--private` writes the words, their lemma and
their cause, for a reading: keep that file out of the repository, since the
licences of the corpora are not its own.

## The causes

The words are those of the coverage measure, put back as the edition prints
them. Each word takes the lemma that the annotators gave the same form in the
same work (the form without its enclitic when it carries one), and is filed
under the first cause that fits:

| Cause | The word |
| --- | --- |
| `capitalized` | begins with a capital: a name, a praenomen, a place |
| `edition_spelling` | is an edition spelling (archaic *u* for *i*, *vo* for *ve*, *quoi* for *cui*, an unassimilated prefix, a single or doubled consonant, *e* for *ae*) whose usual form the analyzer reads under that lemma |
| `class_without_endings` | has a lemma all of whose records name a stem class that has no table of endings, so that none of its forms is read |
| `article_without_stem` | has a lemma that is an article of `ls.nom` which received no stem, and that no other source file holds |
| `form_not_read` | has a lemma that the stem library holds, but not this form |
| `lemma_absent` | has a lemma that no source file holds |
| `no_lemma` | has no lemma in the annotation |

The lemma of the annotators can be wrong or follow another convention, and
the treebanks have their own typing errors: such words fall under
`form_not_read` or `lemma_absent`. The causes are a sorting, not a verdict
on each word.

## Measurement on main — `e4d3cb3`

| Texts | Words | Without analysis | Capitalized | Edition spelling | Class without endings | Article without stem | Form not read | Lemma absent | No lemma |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Classical prose | 116,382 | 614 | 184 | 38 | 24 | 66 | 136 | 164 | 2 |
| Verse | 15,959 | 92 | 36 | 5 | 1 | 13 | 26 | 11 | 0 |
| Vulgate | 110,230 | 1,337 | 575 | 31 | 9 | 147 | 290 | 258 | 27 |
| Late prose | 29,458 | 1,127 | 464 | 35 | 1 | 57 | 391 | 179 | 0 |
| **All** | **272,029** | **3,170** | **1,259** | **109** | **35** | **283** | **843** | **612** | **29** |

The words without analysis are 3,170, where the report of release 0.7.0
gives 3,182. The library of `v0.7.0` built from source finds 3,170 too, so
the twelve words come from the files the report was made with, not from a
change of the engine; they are not examined here.

### What the causes say

**Classes without endings.** Twenty-nine stem classes named in the nominal
source files have no table of endings. Six of them are declared in
`stemtypes.table`, four ordinary ones (`es_idis`, `s_dis_adj`, `as_anis`,
`aLs_aris`) and two irregular ones; the 23 others are declared nowhere.
They hold 157 records of 151 lemmas. A lemma with another record in a class
that has endings is still read (*vulgus*, *rus*, *merces*, *inops*); one
without, such as *obses*, *praeses*, *discors*, *concors* or *caelebs*, has
no form read at all. In the texts they cost 35 words, 25 of them in
classical texts, most of them forms of *obses* in Caesar.

**Articles without stem.** `ls.nom` is the conversion of the Lewis & Short
articles by the historical scanners (`splitlems`, `fixhesc`, `fixgend`,
`latnom` in `src/gkdict`). Of its articles, 4,695 received no stem and
name a lemma that no other source holds. Many of them give the genitive
whole rather than its ending (*nux*, *nucis*), or give no grammatical field.
In the texts they cost 283 words, of common nouns and verbs: *nux*, *faex*,
*glis*, *codex*, *forceps*, *pugil*, *ros*, *ales*, *superstes*, *salto*,
*comedo*, *punio*. Their lemmas are counted in the source files; the
measure says nothing yet of how many the scanners could convert.

**Forms not read.** The lemma is there, the form is not. The classical
texts show several families: genitives plural in *-ium* of nouns whose class
gives *-um* only (*imber*, *falx*), the singular of a noun the stem library
holds as a plural (*fauces*), contracted perfects and future perfects
(*noram*, *laudaro*, *duxti*), the imperative *memento*, superlatives of
*nequam*; and errors of typing or division in the treebanks themselves.

**Lemmas absent.** Most belong to the freedmen's Latin of Petronius;
others are multiplicative numerals in *-iens*, adverbs in *-iter*
(*firmiter*, *largiter*) or written as one word (*tantopere*,
*saepenumero*), and some common verbs (*psallo*, *expuo*, *algeo*,
*turgeo*).

**Edition spellings.** *Oportunus* for *opportunus*, *quoiquam*,
*pulcherruma*, *animadvortebant*, *conplexus*: the analyzer reads the usual
form. A spelling read in another way is a question of options, like the
capitals of release 0.7.0, not of the stem library.

Corrections, one cause at a time, are a decision of the maintainer; none is
made here.
