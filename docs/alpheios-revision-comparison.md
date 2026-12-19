<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Comparing revisions of the Alpheios stem library

The project pins Alpheios at `4632415` (December 2025). Their `master` has since
moved to `2f1a30d` (August 2026). This document measures what the newer data
would change, and concludes that **the pin should stay** for now: the corrections
that matter can be taken alone, without the regressions that come with them.

`tools/compare-stemlib-revisions.py` makes the comparison, and will serve for the
next revisions. The [report](qualification/stemlib-revisions-2026-12-19.json)
holds the counts.

## Method

The same engine, the native library 0.7.0, analyzes the 1,228,287 Greek words of
[the coverage measure](corpus-coverage.md) with each stem library. Two things are
counted.

- **Changes**: the words that gain or lose an analysis, a lemma, a reading (a
  lemma with its features), or a dialect label.
- **Agreement with the annotators**: how often the analyses hold the lemma, and
  the morphology, that the treebanks give the word. Lemmas are compared by their
  letters, without marks or numbers. The figure is not an accuracy: the
  treebanks do not all name their lemmas as Morpheus does, and the Perseus ones
  were annotated with its help. Only its variation counts here, and even that
  favors the older data a little, since a lemma renamed for the better may no
  longer match.

Four stem libraries are compared: the pin; the state of February 2026
(`d3fe08f`); that of August 2026; and the pin with six inflection classes
declared, explained below. Neither the published 0.7.0 nor `main` can read the
data of August as they are: two lines of `stemtypes.table` are malformed
(`hCs_h 078`, which is not octal, and `pa_patos`, which has no number), and the
engine refuses the table. They were given the free numbers `013` and `057`.

## Results

| | Pin | February | August | Pin, six classes |
| --- | ---: | ---: | ---: | ---: |
| Annotated lemma among the analyses | 97.52 % | 97.51 % | 97.57 % | 97.57 % |
| Annotated morphology too | 97.76 % | 97.74 % | 97.79 % | 97.80 % |
| Annotated lemma, Attic or unlabelled reading | 92.83 % | 92.82 % | 92.84 % | 92.88 % |
| Readings for a word | 1.646 | 1.646 | 1.709 | 1.647 |
| Words that gain the annotated lemma | | 127 | 1,647 | 555 |
| Words that lose it | | 292 | 1,090 | 0 |
| Words that gain a first analysis | | 93 | 1,143 | 348 |
| Words that lose every analysis | | 17 | 59 | 0 |
| Words that gain a lemma | | 3,443 | 35,172 | 242 |
| Words with other dialect labels | | 354 | 13,776 | 39 |

August gains much for Sappho, whose annotated lemmas go from 69 to 88 %, for
Byzantine prose, and for names. It loses a little in classical prose and in epic.

## What August breaks

**Middle verbs get an active.** Of the 1,026 derived verbs in -ομαι that the pin
marks as middle (`mp`), 903 no longer carry the mark on their derivation, and 789
of these carry it nowhere. They are then conjugated in the active, which does not
exist: ἵππους is also read as an imperfect of ἱππόομαι, βροτοῖς as an optative of
βροτόομαι, θεῶν as a participle of θεάομαι. Generation, which starts from the
same records, would give whole paradigms of such forms.

**Common elided words become Aeolic.** πόλλ’, ἔμ’, and τἄμ’, about 200 words, are
no longer read as ordinary Greek. The new Aeolic records πόλλα and ἔμε match the
elided word with its accent as written, and the engine then does not try the
accent that the elision moved.

**Some names are lost.** Αἴας has no plural and no dual (Αἴαντε, Αἴαντες) while
the engine gives only a singular to a `pers_name`. Ἡράκλεις is lost with the key
that accented it.

**Dialect labels are missing.** The keys `boeotian`, `medieval`, `lesbian`, and
others are unknown to the program that compiled the published index, which drops
them. A record that has no other dialect passes for ordinary Greek.

Other changes are sound: ταχέως goes to ταχύς, οἴκοθεν to οἶκος, κεῖνος to ἐκεῖνος,
and the article loses its vocative. But 759 lemma names disappear or change, which
an application that stores them must know. The messages of the commits call parts
of this work unfinished.

## The six classes

`stemsrc/` uses inflection classes whose ending tables exist, but which
`rule_files/stemtypes.table` does not declare at the pinned revision. Their
tables are not compiled, the indexer drops the class, and the records have no
analysis. This is why Ἀπόλλων is missing. August declares them. Declared in the
data of the pin, six of them are enough to match August on the annotated lemmas,
and nothing is lost:

| Class | Number | Records | For example |
| --- | --- | ---: | --- |
| `wn_nos_irr` | `077 noun3` | 1 | Ἀπόλλων |
| `as_a` | `05 noun1` | 67 | Σίττας |
| `aCs_a` | `077 noun1` | 25 | Βαραββᾶς |
| `hs_h` | `076 noun1` | 4 | Βασιλάκης |
| `wCs_w` | `076 noun3` | 3 | Ἀπολλῶς |
| `i_iou` | `06 noun2` | 6 | παλάτιον |

Three records of χείρ, for whole forms, bring the total to 109.

The data were rebuilt with the program and the tools of Alpheios. Unchanged, the
sources of the pin give back its published files byte for byte. With the six
lines, the index of nouns, the index of endings, and six new tables are taken;
two verb tables, `evw_pr` and `perfp_un`, also come out different, for a reason
not established, and cost 35 words (δέοιτο, πλέομεν): they are left as published.
So is `hs_ou`, whose columns alone change.

## Conclusion

- Keep the pin at `4632415`.
- Take the six classes first, in a layer of corrections applied to the analysis
  data at acquisition, as [the generation index](gener-data-patches.md) already
  has one. This is done: [analysis-data-corrections.md](analysis-data-corrections.md).
- Compare again when Alpheios publishes a new state, and adopt it when it no
  longer loses the annotated lemma of common words.

## Run it

```sh
python3 tools/compare-stemlib-revisions.py --corpora corpora \
  --library libmorpheus.so --baseline PIN --candidate 2026-08=CANDIDATE \
  --output report.json --details details.tsv
```

The corpora are those of [the coverage measure](corpus-coverage.md), and each stem
library is a directory that holds `Greek`. `--details` writes the words: keep that
file out of the repository.
