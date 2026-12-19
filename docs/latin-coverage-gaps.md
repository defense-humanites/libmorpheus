<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Why some Latin words have no analysis

The [coverage measure](corpus-coverage.md) counts the Latin words of four
treebanks that the analyzer leaves without analysis. This page sorts those
words by cause, with `tools/diagnose-latin-coverage-gaps.py`, so that each
cause can be weighed and corrected on its own. It changes nothing in the
stem library.

## Run it

With the corpora of the coverage measure at its revisions and a native
build of the library, on the Latin stem library that the packages ship (the
compiled snapshot under `stemlib/`):

```sh
python3 tools/diagnose-latin-coverage-gaps.py --corpora CORPORA \
  --library build/libmorpheus.so --stemlib stemlib \
  --source stemlib/Latin > gaps.json
```

`--stemlib` can also name a stem library rebuilt from the sources by the
production graph (`build/stemlib-production/latin`), to compare the two.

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

On the shipped snapshot, as the coverage report reads it:

| Texts | Words | Without analysis | Capitalized | Edition spelling | Class without endings | Article without stem | Form not read | Lemma absent | No lemma |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Classical prose | 116,382 | 619 | 185 | 38 | 26 | 66 | 136 | 166 | 2 |
| Verse | 15,959 | 93 | 36 | 5 | 2 | 13 | 26 | 11 | 0 |
| Vulgate | 110,230 | 1,340 | 577 | 31 | 10 | 147 | 290 | 258 | 27 |
| Late prose | 29,458 | 1,130 | 464 | 35 | 4 | 57 | 391 | 179 | 0 |
| **All** | **272,029** | **3,182** | **1,262** | **109** | **42** | **283** | **843** | **614** | **29** |

The words without analysis are the 3,182 of the report of release 0.7.0.
The stem library that the production graph rebuilds from the sources
leaves 3,170: it reads twelve words the snapshot does not, and none that
the snapshot reads is lost. Most of them belong to lemmas whose records
the [staging corrections](stemlib-production-manifest.md) move to a class
that has endings (*onager*, *crater*, *cauter*, *character*, *stater*); the
others to records those corrections repair otherwise. The snapshot,
compiled in 2018, has none of these corrections.

### What the causes say

**Classes without endings.** Twenty-nine stem classes named in the
nominal source files have no table of endings. Six of them are declared in
`stemtypes.table`, four ordinary ones (`es_idis`, `s_dis_adj`, `as_anis`,
`aLs_aris`) and two irregular ones; the 23 others are declared nowhere.
They hold 157 records of 151 lemmas. A lemma with another record in a class
that has endings is still read (*vulgus*, *rus*, *merces*, *inops*); one
without has no form read at all. In the texts they cost 42 words, 28 of
them in classical texts, most of them forms of *obses* in Caesar. The
staging corrections of the production graph already move 139 of these
records to a class that has endings; the 18 left are those of the four
declared classes, of the two irregular ones, and one malformed record. They
include *obses*, *praeses*, *discors* and *concors*, which neither the
snapshot nor the rebuilt stem library reads.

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
