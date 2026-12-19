---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Coverage"
description: "The share of the words of 1.5 million words of Greek and Latin that the analyzer leaves without analysis, by genre and by work, what these words are, and how the measure was made."
keywords: "recall, unknown words, unrecognized, missing, vocabulary, accuracy, corpus, treebank, proper names"
---

# Coverage

Over 1.2 million words of Greek, from Homer to the fifteenth century, the analyzer leaves six words in a thousand without analysis; over 270,000 words of Latin, twelve. This page gives the figures by genre and by work, and says what the missing words are.

They were measured with the native library 0.7.0, its default options, and the stem libraries that the packages distribute: [Alpheios for Greek, Perseids for Latin](/guide/stem-data).

## By genre

| Greek | Words | Without analysis | Of which capitalized |
| --- | ---: | ---: | ---: |
| Epic | 221,693 | 0.08 % | 73 % |
| Tragedy | 89,748 | 0.22 % | 49 % |
| Comedy | 20,497 | 1.31 % | 12 % |
| Classical prose | 352,661 | 0.13 % | 75 % |
| Hellenistic and imperial prose | 336,047 | 0.41 % | 67 % |
| Greek Bible | 149,156 | 1.22 % | 83 % |
| Late antique and Byzantine prose | 57,046 | 3.85 % | 43 % |
| Lyric, elegy, and bucolic | 3,359 | 16.76 % | 10 % |
| All | 1,230,207 | 0.57 % | 57 % |

| Latin | Words | Without analysis | Of which capitalized |
| --- | ---: | ---: | ---: |
| Classical prose | 116,385 | 0.54 % | 30 % |
| Verse | 15,959 | 0.58 % | 39 % |
| Vulgate | 110,260 | 1.19 % | 44 % |
| Late prose | 29,460 | 3.84 % | 41 % |
| All | 272,064 | 1.16 % | 40 % |

Every occurrence counts: a word without analysis that comes ten times is ten words. The last column gives the share of these words that begin with a capital, most of them names.

## What is missing

**Names, first of all.** They are more than half of the Greek words without analysis. Genesis alone has a thousand of them, Hebrew names that its edition prints without accents, such as Αδαμ. Ἀπόλλων is missing too from the Alpheios stem library: Ἀπόλλωνος has no analysis, and Ἀπόλλων is only read as a form of a verb ἀπολάω.

**Common Latin words.** The vocabulary of Latin is smaller than that of Greek, and lacks words that a reader meets early: *nux*, *sal*, *acetum*, *praeses*, *macer*, *salto*. Palladius, who writes on farming, suffers from it most.

**Greek and Latin that are not those of the dictionaries.** The chronicle of Sphrantzes has the words of the fifteenth century, such as κάστρον and νὰ. Egeria writes *ymni* for *hymni* and *michi* for *mihi*. In the *Thesmophoriazusae*, Aristophanes makes a Scythian speak broken Greek.

**Accents that are not those of Attic.** Sappho's Aeolic draws them back: ἔγω, πόλυ. With [`IGNORE_ACCENTS`](/guide/analysis-options), the words without analysis go from 24 % to 7 % of her text. Over the whole of the Greek, they go from 0.57 % to 0.42 %.

**Misprints**, of the edition or of its digitization. A list of the words without analysis is a good way to find them.

## What the figures do not say

- **A word that has an analysis may not have the right one.** The measure counts the words that the analyzer knows nothing of. It says nothing of those that it reads wrongly, as Ἀπόλλων above, nor of the choice among several readings.
- **These texts are among those that Morpheus knows best.** Its stem libraries were completed on the texts of Perseus, where most of these works are. An author that Perseus does not have may be less well covered.
- **The texts are clean.** Their editors or annotators had already divided the words, and removed the hyphens of the lines. A text that comes from character recognition has more words without analysis.

Measure your own texts in the same way: count the words without analysis, then read the most frequent ones. They will tell you whether you lack names, a spelling, or a vocabulary. To publish your figures, [cite the versions and the data](/reference/versions#cite-and-report).

## By work

The treebanks give some works in part: the number of words shows it. The percentages of the shortest texts rest on very few words, a single one for Mimnermus.

| Greek | Words | Without analysis |
| --- | ---: | ---: |
| Homer, Iliad | 112,619 | 0.05 % |
| Homer, Odyssey | 87,601 | 0.04 % |
| Hesiod, Theogony | 7,043 | 0.58 % |
| Hesiod, Works and Days | 5,886 | 0.08 % |
| Hesiod, Shield | 3,312 | 0.36 % |
| Homeric Hymn to Demeter | 3,347 | 0.51 % |
| Batrachomyomachia | 1,885 | 0.48 % |
| Aeschylus | 39,397 | 0.36 % |
| Sophocles | 40,803 | 0.05 % |
| Euripides, Medea | 7,947 | 0.24 % |
| Ezechiel, Exagoge | 1,601 | 0.69 % |
| Aristophanes, Acharnians | 7,093 | 0.89 % |
| Aristophanes, Thesmophoriazusae | 7,172 | 2.61 % |
| Menander, Dyskolos | 6,232 | 0.30 % |
| Herodotus | 83,770 | 0.20 % |
| Thucydides, 1 and 3 | 28,463 | 0.04 % |
| Antiphon | 14,005 | 0.11 % |
| Lysias | 20,465 | 0.08 % |
| Aeschines, 1 | 13,551 | 0.22 % |
| Demosthenes | 57,026 | 0.15 % |
| Isocrates, To Philip | 420 | 0.00 % |
| Plato | 19,592 | 0.04 % |
| Xenophon | 85,703 | 0.10 % |
| Aristotle, Politics 1-2 | 16,630 | 0.08 % |
| Aeneas Tacticus | 6,392 | 0.14 % |
| Theophrastus, Characters | 6,644 | 0.23 % |
| Epicurus, To Menoeceus | 1,322 | 0.08 % |
| Polybius | 94,525 | 0.25 % |
| Diodorus, 11 | 23,020 | 0.07 % |
| Dionysius of Halicarnassus, 1 | 27,025 | 0.69 % |
| Josephus, Jewish War 1 | 22,360 | 0.31 % |
| Plutarch | 32,340 | 0.31 % |
| Appian, Civil Wars 1 | 22,670 | 0.62 % |
| Epictetus | 6,051 | 0.12 % |
| Phlegon | 4,947 | 1.37 % |
| Heron, Automata | 8,848 | 0.64 % |
| Lucian | 17,433 | 0.28 % |
| Athenaeus, 12-13 | 39,572 | 0.80 % |
| Sextus Empiricus | 13,808 | 0.58 % |
| Chariton | 5,186 | 0.23 % |
| Chion, Letters | 4,764 | 0.10 % |
| Longus | 571 | 0.88 % |
| Aesop | 10,539 | 0.27 % |
| Apollodorus | 1,066 | 0.38 % |
| Septuagint, Genesis | 16,766 | 6.30 % |
| New Testament | 132,390 | 0.58 % |
| Julian | 1,241 | 0.00 % |
| Paeanius | 5,548 | 2.42 % |
| Procopius | 26,235 | 1.20 % |
| Sphrantzes, Chronicle | 24,022 | 7.27 % |
| Sappho | 2,304 | 23.87 % |
| Semonides | 632 | 1.27 % |
| Mimnermus | 176 | 0.57 % |
| Theocritus | 247 | 1.62 % |

| Latin | Words | Without analysis |
| --- | ---: | ---: |
| Caesar, Gallic War | 26,677 | 0.46 % |
| Cicero, Against Catiline | 5,508 | 0.24 % |
| Cicero, On Duties | 10,022 | 0.11 % |
| Cicero, Letters to Atticus | 40,139 | 0.22 % |
| Sallust, Catiline | 10,567 | 0.47 % |
| Augustus, Res gestae | 2,541 | 1.30 % |
| Petronius | 11,121 | 2.25 % |
| Tacitus, Annals | 2,876 | 0.59 % |
| Suetonius, Augustus | 6,934 | 0.58 % |
| Virgil, Aeneid 6 | 2,186 | 0.69 % |
| Propertius, 1 | 4,366 | 0.55 % |
| Ovid, Metamorphoses | 4,062 | 0.74 % |
| Phaedrus | 5,345 | 0.45 % |
| New Testament | 110,260 | 1.19 % |
| Palladius | 11,938 | 2.06 % |
| Egeria | 17,522 | 5.06 % |

## How it was measured

The texts are those of four treebanks, corpora whose words were annotated one by one: the [Ancient Greek and Latin Dependency Treebank](https://github.com/PerseusDL/treebank_data), the [trees of Vanessa Gorman](https://github.com/perseids-publications/gorman-trees), [Pedalion](https://github.com/perseids-publications/pedalion-trees), and the [PROIEL treebank](https://github.com/proiel/proiel-treebank). Only their words were read, not their annotations, and a text that several of them have was read in one.

The words were put back as they are printed, where the annotators had divided them (*virum* and *-que*). Damaged words, numbers, abbreviations, and single letters were left out: 4,389 words in all. Greek was converted to Beta Code with [greek-conversion](/guide/greek-text#convert-a-text).

[Coverage of annotated corpora](https://github.com/defense-humanites/libmorpheus/blob/main/docs/corpus-coverage.md), in the repository, gives the rules, the revisions, and the program, which measures the same texts again with another version.
