---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Publish your results"
description: "For a researcher who uses the analyses in a publication: what the figures of the library are worth, how to check a sample, what to write in the method, and how to cite the software and its data."
keywords: "citation, cite, bibliography, BibTeX, reference, DOI, reproducible, reproducibility, methodology, method, evaluation, sample, accuracy, precision, article, paper, thesis"
---

# Publish your results

An analysis is a proposal, and a count made from proposals needs a check. This page says what is known of the library, how to check your own texts, and what to give the reader who would do it again.

## What is known

| Question | Answer | Where |
| --- | --- | --- |
| How many words have no analysis? | 0.5 % in Greek, 1.1 % in Latin, and far more in late texts | [Coverage](/guide/coverage) |
| Is the right lemma among those proposed? | For 97 % of the words in Greek, 94 % in Latin, at least | [Coverage](/guide/coverage#the-right-lemma) |
| Which one is it, when there are several? | The library does not say | [Annotate a text](/guide/recipes/annotate-a-text#choose-a-lemma) |
| Is the right case, tense, or person among them? | Not measured | |

These figures come from well-known texts, in clean editions. **They do not hold for yours**: an inscription, a papyrus, or a text from character recognition has its own.

## Check a sample

1. **Draw the words at random**, over the whole corpus, and not a page of one text: 200 words are enough to see a problem, and 400 to give a figure within 5 points.
2. **Give each word its lemma by hand**, before you look at the table, so as not to follow it.
3. **Compare**, and count three things apart: the word has no analysis; the right lemma is not among those proposed; the right lemma is there, but your rule chose another.
4. **Give the three figures**, with the size of the sample. The first two are those of the library, and the third is that of your rule.

If you use the grammar, do the same for it: a genitive or an aorist that you count is right only if the reading that you kept is.

## Write the method

Give the versions, the data with their revision and their corrections, the options, and what you did with several readings. The receipts beside the library and the data have the first ones:

> The texts were analyzed with libmorpheus 0.11.0 and the Alpheios stem library (revision 4632415, with the corrections of @libmorpheus/data 0.7.0). Greek was converted to Beta Code with greek-conversion 1.0.0. A form without analysis was analyzed again without its accents. Lemmas with a hyphen were left out when a form had others. Of the 48,210 words, 312 had no analysis. When a word had several lemmas, […]. On a sample of 400 words drawn at random, […].

The figures and the sample here are examples: put yours.:in[python]{ The command of the Python package 0.10.0 makes the corrections of `@libmorpheus/data` 0.7.0, and that of 0.9.0 those of 0.6.0: name the version that you used.}:in[node]{ The commands of the Node.js package 0.10.0 make the corrections of `@libmorpheus/data` 0.7.0, and those of 0.9.0 the corrections of 0.6.0: name the version that you used.} If you generated forms, add the digest of the index, which `MORPHEUS-DATA.json` gives, and the filters and options of the request.

## Cite

**The software.** Give the version that you used:

> Boquet, Antoine. *libmorpheus*. Version 0.11.0, 2026. https://github.com/defense-humanites/libmorpheus.

```bibtex
@software{libmorpheus,
  author  = {Boquet, Antoine},
  title   = {libmorpheus},
  version = {0.11.0},
  date    = {2026-12-26},
  url     = {https://github.com/defense-humanites/libmorpheus},
}
```

**Morpheus**, whose engine it is, was written by Gregory Crane, and is described in:

> Crane, Gregory. “Generating and Parsing Classical Greek.” *Literary and Linguistic Computing* 6.4 (1991), pp. 243–245.

```bibtex
@article{crane1991,
  author  = {Crane, Gregory},
  title   = {Generating and Parsing Classical Greek},
  journal = {Literary and Linguistic Computing},
  volume  = {6},
  number  = {4},
  year    = {1991},
  pages   = {243--245},
}
```

**The stem libraries** are the work of others, to whom the analyses owe their vocabulary: name [Alpheios](https://github.com/alpheios-project/morpheus) for Greek, [Perseids](https://github.com/perseids-tools/morpheus) for Latin, with the revision, and the Perseus Project, from which both come.

## Let others do it again

- **Publish** the program, the two receipts, and the list of the words without analysis.
- **Do not publish the stem library** with them: [the rights over it are not settled](/reference/licensing#the-stem-data). The receipt says from where to acquire the same.
- **Your table** holds lemmas and grammar drawn from that data. If you mean to give it a license, or to publish forms generated in bulk, read [Licensing](/reference/licensing#the-stem-data) first.
- **Keep the versions**, since a new one may correct an analysis: [Upgrading](/guide/upgrading) says how to compare the two.
