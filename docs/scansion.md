<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Scansion

`morpheus_scan()` judges the syllables of a Greek or Latin text, and scans
hexameters, pentameters and iambic trimeters. [The C API](public-api.md#scansion)
describes the calls. This page says what the judgements rest on, where the costs
come from, how good the result is, and what it cannot do.

## What was there before

`src/scan/scando.c` read one word at a time, took the first analysis of the
word, and wrote `-`, `u` or `?` for each syllable. The documentation of Morpheus
calls it an initial experiment. It knew neither verses nor the next word, and:

- counted ζ, and Latin *z*, as one consonant;
- made every syllable before a stop and a liquid heavy (*patris*);
- counted the *u* of *qu* as a vowel, and *ae*, *oe* as two;
- gave a vowel without a mark as certainly short;
- wrote into 30 bytes whatever the number of syllables.

It is replaced, not repaired. The stem library was worth more than the program:
it marks the long vowels of stems and endings.

## How a text is judged

**Words.** Each word is analyzed, and every reading is kept. A reading tells
which vowels are marked long (`_`) and, in Latin, which *u* and *i* are
consonants. Readings that tell the same are one.

**Vowels.** The first of these that applies:

1. a mark in the text, `_` or `^`;
2. the spelling: η, ω, ε, ο, a diphthong, a circumflex, an iota subscript;
3. a mark of the stem library;
4. the Greek accent (Smyth 163-170): the last vowel is short after a circumflex
   on the syllable before it, or an acute two syllables before it; an acute before
   a last short vowel stands on a short one, and after a long vowel with an acute
   the last is long. Words written with an enclitic, οὔτε, ὅστις, τοίνυν, are
   not judged so;
5. the lack of a mark in a word that the stem library has: probably short.

**Syllables.** A syllable is heavy when its vowel is long or when two consonants
follow, over the end of the word too. ζ, ξ, ψ, and Latin *x*, *z* and the *j* of
*maior*, count for two; Latin *h* for none. Before a stop and a liquid or nasal it
may be either. A prefix that keeps its consonant closes it (ἐκ-λείπω, *ab-rumpo*).

**Between words.** Greek writes its elisions. A long final vowel before a vowel
may be shortened. A Latin vowel, or vowel and *m*, is lost before a vowel or *h*;
*est* loses its own.

**Costs.** None of this is certain, so each judgement is a pair of costs, one for
each answer. A cost is the negative logarithm of a probability, in hundredths:
300 for one case in twenty, 5 for what nearly always holds. A meter is a small
automaton with costs of its own: a missing caesura, a spondee in the fifth foot, a
word end at Hermann's bridge (between the two light syllables of a fourth
dactyl), a resolution. The scansions returned are those with the smallest sums.
No two have the same weights: where two readings of a word scan alike, they make
one scansion, and the sense of the verse is never weighed.

The costs are in `src/scan/prosody.c` and `src/scan/meter.c`. They were set by hand
from grammars and from the working texts below, then a few of those for Greek were
adjusted by a search over the same texts. They are round on purpose.

A verse whose best scansion costs more than 1,500 is refused. A scansion is
called *sure* when it costs 900 at most and the next one 300 more at least.

## Quality

`tools/measure-scansion.py` compares the library with verse that others have
scanned. The texts are read from pinned clones and never copied here.

| Reference | Content | Licence |
| --- | --- | --- |
| [Hypotactic](https://hypotactic.com/), by David Chamberlain, as collected in [Urdatorn/hypotactic](https://github.com/Urdatorn/hypotactic) `64a900b` | Greek | CC BY 4.0 |
| [Pedecerto](https://www.pedecerto.eu/), as collected in [bnagy/mqdq-parser](https://github.com/bnagy/mqdq-parser) `84d053b` | Latin | CC BY-NC-ND 4.0 |

RESULTS
