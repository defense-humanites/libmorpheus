<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# The Latin candidate on annotated corpora

LISTALL tells what the Latin candidate recognizes among the forms a
dictionary generates ([beyond the baseline](latin-beyond-baseline.md)); it
cannot tell whether that matters in texts, nor whether the lemma is the
right one. This page measures the three-extension candidate (`71d680e7…`)
against the baseline on annotated corpora, whose every word carries the
lemma an annotator gave it in context, with
`tools/measure-latin-annotated-corpora.py`. Nothing is promoted.

## The corpora

| Corpus | Repository, pinned commit | Licence | Texts |
| --- | --- | --- | --- |
| PROIEL Treebank | [syntacticus-treebank-data](https://github.com/syntacticus/syntacticus-treebank-data) `525cee4` | CC BY-NC-SA 4.0 | Caesar, Cicero (letters to Atticus, *De officiis*), Vulgate New Testament, Palladius, *Peregrinatio Aetheriae* |
| Latin Dependency Treebank 2.1 | [treebank_data](https://github.com/PerseusDL/treebank_data) `bf4334f` | CC BY-SA 3.0 US | eleven classical texts and the Vulgate Apocalypse |
| UD Latin-ITTB | [UD_Latin-ITTB](https://github.com/UniversalDependencies/UD_Latin-ITTB) `16cc97f` | CC BY-NC-SA 3.0 | Thomas Aquinas |
| UD Latin-LLCT | [UD_Latin-LLCT](https://github.com/UniversalDependencies/UD_Latin-LLCT) `9c3ae5a` | CC BY-SA 4.0 | charters of Tuscia, 774–897 |
| UD Latin-UDante | [UD_Latin-UDante](https://github.com/UniversalDependencies/UD_Latin-UDante) `7acfe95` | CC BY-NC-SA 3.0 | Dante's Latin works |
| UD Latin-CIRCSE | [UD_Latin-CIRCSE](https://github.com/UniversalDependencies/UD_Latin-CIRCSE) `751d211` | CC BY-SA 4.0 | Seneca's tragedies, Tacitus' *Germania* and other texts |

UD Latin-Perseus and UD Latin-PROIEL are conversions of the first two
corpora and are not measured again. The UD releases are those of
November 2026.

The licences allow this use: a non-commercial measurement that publishes
aggregate counts, with attribution. The maintainer confirmed on 19 December
2026 that libmorpheus and this research are non-commercial. UD
Latin-UDante names two licences, CC BY-NC-SA 3.0 in its README and CC BY-SA
4.0 in its `LICENSE.txt`; the stricter one is retained. None of them allows the corpora to be
copied into this repository under its licence, so the workflow fetches the
pinned files at each run and keeps nothing; the tool refuses a file whose
sha256 differs from its pin. PROIEL: Dag T. T. Haug and Marius L. Jøhndal,
*Creating a Parallel Treebank of the Old Indo-European Bible Translations*
(LaTeCH 2008). Latin Dependency Treebank: David Bamman and Gregory Crane,
*The Ancient Greek and Latin Dependency Treebanks* (2011), with Giuseppe
G. A. Celano and the Perseus Digital Library. The UD treebanks: their
contributors as listed in each repository.

## The measure

A word is an annotated syntactic word (an enclitic split by the annotators
is its own word; punctuation, elliptic insertions and empty tokens are not
words). A word is read when its form is made of ASCII letters; the others
are counted apart. Both analyzers read the form as written, capitals
included, with the same engine. The gold lemma is *found* when one reading
names it once case, numbering, hyphens, u and v, i and j and the
assimilation of a prefix are set aside. Lemmatization conventions differ
between the corpora and Morpheus (participles, adverbs, pronouns), so the
level of a column means little; the difference between the baseline and
the candidate on the same words is the measure.

The Latin Dependency Treebank was annotated with the help of Morpheus (see
[coverage](corpus-coverage.md)): its gold lemmas follow Morpheus wherever
the annotators accepted the analysis it offered. The baseline's level on
LDT is therefore flattered, and a difference between the baseline and the
candidate on it can lean towards the baseline. This page does not
establish how the five other corpora were annotated; on LDT the figures
are read with this precaution.

The *either* column counts
a lemma found by one analyzer or the other: an approximation of a stem
library that would keep the baseline and add the candidate.

## Local measurement on main — runtime `dd27eb97`

Measured on the engine of main after #183, #184 and #186 (its runtime
probe is still that of release 0.7.0), before the dispatched run:

| Corpus | Words | Not recognized by the baseline | Lemma found, baseline | Candidate − baseline | Either − baseline |
| --- | ---: | ---: | ---: | ---: | ---: |
| LDT | 66,042 | 1,436 | 63,422 (96.0 %) | +4 | +30 |
| PROIEL | 223,917 | 4,724 | 210,400 (94.0 %) | +41 | +80 |
| UD ITTB | 385,627 | 10,297 | 354,047 (91.8 %) | +171 | +195 |
| UD LLCT | 206,704 | 32,398 | 162,012 (78.4 %) | +94 | +113 |
| UD UDante | 46,884 | 3,778 | 40,215 (85.8 %) | +52 | +68 |
| UD CIRCSE | 29,055 | 861 | 26,774 (92.1 %) | +20 | +29 |
| **All** | **958,229** | **53,494** | **856,870 (89.4 %)** | **+382** | **+515** |

Over the six corpora the candidate recognizes 466 words the baseline does
not (290 with the gold lemma) and loses 157 that the baseline recognizes
(78 of which the baseline lemmatized right); on words both recognize it
gains the gold lemma on 225 and loses it on 55.

### What this says

The candidate finds more gold lemmas than the baseline in every corpus,
and it recognizes more words than it loses. The gain is four hundredths of a percent of the words: of the 53,494 words
the baseline does not recognize, the candidate recovers 466. The verbs it
adds on LISTALL are rare in texts, and what the baseline misses in texts is
mostly elsewhere. Read with the LISTALL figures, this does not make a case
for replacing the witness by the candidate; a narrower addition of its
records for the lemmas it recognizes beyond the baseline would bring at
most the *either* column.

## Dispatched measurement — `8e7245f`

The [dispatched run](https://github.com/defense-humanites/libmorpheus/actions/runs/50485515778)
of `latin-residual-loss-attribution.yml` fetched the six pinned corpora,
reproduced the pinned LISTALL comparison of the three-extension candidate
(26,475 removed readings, 2,645 lost forms, 21,358 forms beyond the
baseline) on the runtime of release 0.7.0, and measured the corpora in
twelve minutes
([receipt](qualification/latin-residual-loss-attribution-8e7245f.json)).
Every count of every corpus, for all words and for verbs, is the one of
the local measurement above.
