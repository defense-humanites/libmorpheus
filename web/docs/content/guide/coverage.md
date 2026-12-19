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
| Epic | 220,251 | 0.08 % | 73 % |
| Tragedy | 89,299 | 0.16 % | 66 % |
| Comedy | 20,497 | 1.31 % | 12 % |
| Classical prose | 352,670 | 0.12 % | 78 % |
| Hellenistic and imperial prose | 336,054 | 0.41 % | 67 % |
| Greek Bible | 149,150 | 1.22 % | 83 % |
| Late antique and Byzantine prose | 57,007 | 3.85 % | 43 % |
| Sappho | 2,304 | 23.87 % | 10 % |
| Elegy, iambus, and bucolic | 1,055 | 1.23 % | 8 % |
| All | 1,228,287 | 0.57 % | 58 % |

| Latin | Words | Without analysis | Of which capitalized |
| --- | ---: | ---: | ---: |
| Classical prose | 116,382 | 0.53 % | 30 % |
| Verse | 15,959 | 0.58 % | 39 % |
| Vulgate | 110,230 | 1.22 % | 43 % |
| Late prose | 29,458 | 3.84 % | 41 % |
| All | 272,029 | 1.17 % | 40 % |

Every occurrence counts: a word without analysis that comes ten times is ten words. The last column gives the share of these words that begin with a capital, most of them names. Sappho stands apart, because [her dialect](#what-is-missing) explains her figure; 1,592 other words of her fragments, damaged for the most part, were not counted.

## What is missing

**Names, first of all.** They are half of the Greek words without analysis, Genesis aside. Genesis has a thousand more, mostly Hebrew names that its edition prints without accents or breathings: Αδαμ has no analysis, and Ἀδάμ has one. Ἀπόλλων is missing too: Ἀπόλλωνος has no analysis, and Ἀπόλλων is only read as a form of a verb ἀπολάω. Alpheios has corrected this in August 2026, after the revision that the packages distribute.

**Common Latin words.** The vocabulary of Latin is smaller than that of Greek, and lacks words that a reader meets early: *nux*, *sal*, *acetum*, *praeses*, *macer*, *salto*. Petronius and Palladius, who write about food and farming, show it. The months must have their capital: *Februario* is found, and *februario* is not.

**Greek and Latin that are not those of the dictionaries.** The chronicle of Sphrantzes has the words of the fifteenth century, such as κάστρον and νὰ. Egeria writes *ymni* for *hymni* and *michi* for *mihi*. In the *Thesmophoriazusae*, Aristophanes makes a Scythian speak broken Greek.

**Accents and breathings that are not those of Attic.** Sappho's Aeolic draws the accent back, as in ἔγω and πόλυ, and has no rough breathing: ὔδωρ for ὕδωρ. With [`IGNORE_ACCENTS`](/guide/analysis-options), which also tries the other breathing, the words without analysis go from 24 % to 7 % of her text. Over the whole of the Greek, they go from 0.57 % to 0.41 %.

**Misprints**, of the edition or of its digitization. A list of the words without analysis is a good way to find them.

## What the figures do not say

- **A word that has an analysis may not have the right one.** The measure counts the words that the analyzer knows nothing of. It says nothing of those that it reads wrongly, as Ἀπόλλων above, nor of the choice among several readings.
- **These texts are among those that Morpheus knows best.** Its stem libraries were completed on the texts of Perseus, where most of these works are, and the Perseus treebank was annotated with its help. An author that Perseus does not have may be less well covered.
- **The texts are clean.** Their editors or annotators had already divided the words, and removed the hyphens of the lines. Expect more words without analysis in a text that comes from character recognition.

Measure your own texts in the same way: count the words without analysis, then read the most frequent ones. They will tell you whether you lack names, a spelling, or a vocabulary. To publish your figures, [cite the versions and the data](/reference/versions#cite-and-report).

## By work

The numbers are those of the books or chapters that the treebanks give; some are incomplete, as the number of words shows. The percentages of the shortest texts rest on very few words, a single one for Mimnermus.

| Greek | Words | Without analysis |
| --- | ---: | ---: |
| Homer, Iliad | 111,852 | 0.05 % |
| Homer, Odyssey | 87,013 | 0.04 % |
| Hesiod, Theogony | 7,019 | 0.58 % |
| Hesiod, Works and Days | 5,841 | 0.09 % |
| Hesiod, Shield | 3,295 | 0.36 % |
| Homeric Hymn to Demeter | 3,346 | 0.51 % |
| Batrachomyomachia | 1,885 | 0.48 % |
| Aeschylus | 39,216 | 0.23 % |
| Sophocles | 40,535 | 0.05 % |
| Euripides, Medea | 7,947 | 0.24 % |
| Ezechiel, Exagoge | 1,601 | 0.69 % |
| Aristophanes, Acharnians | 7,093 | 0.89 % |
| Aristophanes, Thesmophoriazusae | 7,172 | 2.61 % |
| Menander, Dyskolos | 6,232 | 0.30 % |
| Herodotus, 1 and 4-8 | 83,770 | 0.20 % |
| Thucydides, 1 and 3.1-40 | 28,462 | 0.04 % |
| Antiphon | 14,006 | 0.10 % |
| Lysias | 20,468 | 0.05 % |
| Aeschines, 1 | 13,552 | 0.21 % |
| Demosthenes | 57,027 | 0.14 % |
| Isocrates, Letter 3 | 420 | 0.00 % |
| Plato, with the Clitophon | 19,593 | 0.03 % |
| Xenophon, with the Constitution of the Athenians | 85,705 | 0.09 % |
| Aristotle, Politics 1-2 | 16,631 | 0.07 % |
| Aeneas Tacticus | 6,392 | 0.14 % |
| Theophrastus, Characters | 6,644 | 0.23 % |
| Epicurus, To Menoeceus | 1,322 | 0.08 % |
| Polybius, 1, 2, 6, 9, 10, and 21 | 94,529 | 0.25 % |
| Diodorus, 11 | 23,020 | 0.07 % |
| Dionysius of Halicarnassus, 1 | 27,025 | 0.69 % |
| Josephus, Jewish War 1 | 22,361 | 0.30 % |
| Plutarch | 32,340 | 0.31 % |
| Appian, Civil Wars 1 | 22,670 | 0.62 % |
| Epictetus | 6,051 | 0.12 % |
| Phlegon | 4,947 | 1.37 % |
| Heron, Automata | 8,848 | 0.64 % |
| Lucian, with the Ass | 17,433 | 0.28 % |
| Athenaeus, 12-13 | 39,574 | 0.79 % |
| Sextus Empiricus, Against the Professors 1 | 13,808 | 0.58 % |
| Chariton, 1 | 5,186 | 0.23 % |
| Chion, Letters | 4,764 | 0.10 % |
| Longus | 571 | 0.88 % |
| Aesop | 10,539 | 0.27 % |
| Apollodorus, 1 | 1,066 | 0.38 % |
| Septuagint, Genesis | 16,766 | 6.30 % |
| New Testament | 132,384 | 0.58 % |
| Julian | 1,241 | 0.00 % |
| Paeanius | 5,548 | 2.42 % |
| Procopius, Wars 1 | 26,235 | 1.20 % |
| Sphrantzes, Chronicle | 23,983 | 7.28 % |
| Sappho, fragments | 2,304 | 23.87 % |
| Semonides | 632 | 1.27 % |
| Mimnermus | 176 | 0.57 % |
| Theocritus | 247 | 1.62 % |

| Latin | Words | Without analysis |
| --- | ---: | ---: |
| Caesar, Gallic War 1-6 | 26,674 | 0.46 % |
| Cicero, Against Catiline 1-2 | 5,509 | 0.13 % |
| Cicero, On Duties 1 | 10,022 | 0.11 % |
| Cicero, Letters to Atticus 1-7 | 40,138 | 0.22 % |
| Sallust, Catiline | 10,567 | 0.47 % |
| Augustus, Res gestae | 2,541 | 1.30 % |
| Petronius, 26-78 | 11,121 | 2.25 % |
| Tacitus, Histories 1 | 2,876 | 0.59 % |
| Suetonius, Augustus | 6,934 | 0.58 % |
| Virgil, Aeneid 6.1-295 | 2,186 | 0.69 % |
| Propertius, 1 | 4,366 | 0.55 % |
| Ovid, Metamorphoses 1 | 4,062 | 0.74 % |
| Phaedrus, 1-3 | 5,345 | 0.45 % |
| New Testament | 110,230 | 1.22 % |
| Palladius, 1-3 | 11,938 | 2.06 % |
| Egeria | 17,520 | 5.05 % |

## How it was measured

The texts are those of four treebanks, corpora whose words were annotated one by one: the [Ancient Greek and Latin Dependency Treebank](https://github.com/PerseusDL/treebank_data), the [trees of Vanessa Gorman](https://github.com/perseids-publications/gorman-trees), [Pedalion](https://github.com/perseids-publications/pedalion-trees), and the [PROIEL treebank](https://github.com/proiel/proiel-treebank). Only their words were read, not their annotations, and a text that several of them have was read in one.

The words were put back as they are printed, where the annotators had divided them (*virum* and *-que*). Damaged words, numbers, abbreviations, single letters, Greek words in Latin texts, and crases that the annotators had undone were left out: 4,420 words in all. Greek was converted to Beta Code with [greek-conversion](/guide/greek-text#convert-a-text).

[Coverage of annotated corpora](https://github.com/defense-humanites/libmorpheus/blob/main/docs/corpus-coverage.md), in the repository, gives the rules, the revisions, and the program, which measures the same texts again with another version.
