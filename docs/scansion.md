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

The texts have two roles. The rules and their costs were written while looking at
the *working* texts. The *test* texts were opened once, after the rules were
frozen, and no rule was changed since (revision `91730d7`). Trust the second table.

*Same scansion* is the share of verses where every syllable but the last, which is
free, has the weight that the reference gives. *Spelling alone* is the same, by
the same engine, without the stem library (`MORPHEUS_SCAN_SPELLING_ONLY`).

### Test texts

| Text | Meter | Verses | Same scansion | Spelling alone | Sure | Same, of the sure |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Lycophron | trimeter | 1,474 | 91.5 | 96.1 | 78.9 | 99.5 |
| Nonnus | hexameter | 21,378 | 99.8 | 99.8 | 99.2 | 99.9 |
| Quintus of Smyrna | hexameter | 8,804 | 98.8 | 98.4 | 97.4 | 99.7 |
| Theocritus | hexameter | 2,581 | 94.7 | 94.6 | 96.2 | 95.0 |
| Aratus | hexameter | 1,155 | 99.1 | 99.0 | 99.1 | 99.3 |
| Callimachus | hexameter | 1,149 | 97.7 | 97.9 | 97.7 | 98.1 |
| Callimachus | pentameter | 211 | 97.6 | 98.1 | 97.2 | 98.0 |
| Silius Italicus | hexameter | 12,200 | 99.5 | 93.5 | 95.3 | 99.8 |
| Statius, *Thebaid* | hexameter | 9,746 | 99.0 | 92.7 | 94.9 | 99.7 |
| Juvenal | hexameter | 3,866 | 99.1 | 93.7 | 94.0 | 99.8 |
| Ovid, *Fasti* | hexameter | 2,486 | 99.1 | 92.1 | 95.7 | 99.8 |
| Ovid, *Fasti* | pentameter | 2,486 | 99.5 | 97.4 | 98.1 | 100.0 |
| Virgil, *Georgics* | hexameter | 2,188 | 98.6 | 93.6 | 95.0 | 99.7 |

Over all of them:

| | Announced | Found |
| --- | ---: | ---: |
| Latin hexameters, same scansion | 95 % | 99.2 % |
| Greek hexameters | 98.5 % | 99.1 % |
| Greek trimeters (Lycophron) | 92 % | **91.5 %** |
| Sure verses, same scansion | 99 % | 99.4 to 100 %; **98.2 %** of 218 Greek pentameters |
| Latin words with the right number of syllables | 99 % | 99.7 % |
| Latin syllables judged without a meter | 88 % | 89.5 % |
| of these, right | 98.5 % | **98.4 %** |

Three targets, in bold, are missed. They are left as they came out.

### Who is right when they differ

The references are not faultless. Pedecerto is itself a program. Hypotactic's
digital texts lost the diaeresis of many words, in the *Odyssey* above all, where
601 lines have lost one. So 200 of the 662 verses of the test texts where this
library and the reference differ were drawn, and judged by an independent reader
(a language model, working from memory, without a dictionary) who saw two
unnamed scansions in random order:

| Text | Judged | Library right | Reference right | Both may stand |
| --- | ---: | ---: | ---: | ---: |
| Lycophron | 50 | 40 | 4 | 6 |
| Theocritus, Callimachus | 45 | 42 | 2 | 1 |
| Quintus, Nonnus | 30 | 7 | 11 | 12 |
| Latin texts | 75 | 6 | 64 | 5 |

In one of the Latin verses neither was right; it is counted with the reference. So:

- the figures for Lycophron and Theocritus are those of the reference more than of
  the library. Hypotactic often writes light what the dictionary has long, where
  the meter takes either (ψυχρός, κρατήρ). This is also why the stem library seems
  to do harm in Lycophron: it knows these vowels;
- the figures for Latin are fair: nearly every difference is an error here;
- the eleven verses of Quintus all have Πηλείδης or Πηλείων, where the text has no
  diaeresis and the reference scans one.

### Working texts

| Text | Meter | Verses | Same scansion | Spelling alone | Sure | Same, of the sure |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| *Iliad* | hexameter | 15,691 | 99.6 | 99.6 | 98.1 | 100.0 |
| *Odyssey* | hexameter | 12,110 | 98.4 | 97.2 | 97.6 | 99.4 |
| Hesiod | hexameter | 2,348 | 97.9 | 98.1 | 96.9 | 98.4 |
| Apollonius | hexameter | 5,834 | 99.0 | 99.0 | 98.5 | 99.1 |
| Solon, Theognis, Tyrtaeus | hexameter | 908 | 98.7 | 98.8 | 98.5 | 99.4 |
| Solon, Theognis, Tyrtaeus | pentameter | 903 | 98.7 | 98.8 | 98.9 | 99.1 |
| Aeschylus | trimeter | 4,269 | 94.2 | 89.9 | 78.6 | 98.2 |
| Virgil, *Aeneid* | hexameter | 9,840 | 99.0 | 92.2 | 94.7 | 99.7 |
| Ovid, *Metamorphoses* | hexameter | 12,009 | 99.1 | 91.5 | 95.1 | 99.8 |
| Lucan | hexameter | 8,060 | 99.1 | 93.6 | 95.8 | 99.7 |

### What the stem library brings

In Latin, a great deal: without it, six hexameters in a hundred are lost, and
only 58 % of the syllables can be judged without a meter, against 89 %. In the
Greek trimeter, where the meter leaves places open, 79 % of the verses of
Aeschylus are sure, against 46 %. In the Greek hexameter, next to nothing: the
spelling and the meter are enough.

### Verse that is not verse

The words of each verse were also shuffled, and scanned again. A shuffled verse can
be a verse by chance, so that some acceptance is right. Refused: 88 % of the Greek
hexameters, 81 % of the trimeters, 67 % of the Latin hexameters, 89 to 92 % of the
pentameters. Between 3 % (Greek hexameters) and 8 % (Latin ones) are accepted as
sure. Do not use it to find verse in prose.

### The former `scando`

The first program could only be compared word by word, over a draw of 2,000 verses
of each test text, and leaving out words that the verse shortens. Of the Latin
words, 67 % had the right weights, and 18 % the wrong number of syllables (0.3 %
now). Of the Greek words, 76 % had the right weights.

### Measuring again

```sh
python3 tools/measure-scansion.py --references DIR library \
  --library build/release/libmorpheus.so \
  --greek vendor/alpheios-morpheus/dist/stemlib --latin stemlib --texts iliad
```

The counts are in [`qualification/scansion-test-texts.json`](qualification/scansion-test-texts.json),
[`scansion-working-texts.json`](qualification/scansion-working-texts.json) and
[`scansion-first-scando.json`](qualification/scansion-first-scando.json).

## Limits

- **Meters.** The hexameter, the pentameter and the iambic trimeter. No lyric, no
  trochees or anapaests, no Roman comedy. The trimeter is that of Greek tragedy:
  comedy is freer, and Latin trimeters such as those of Horace are scanned but were
  not measured.
- **Hypermetric verses**, whose last vowel is lost before the next verse (*Aeneid*
  1.332), have a syllable too many and are refused.
- **Sure is not certain.** Two in a hundred of the sure trimeters of Aeschylus are
  scanned otherwise by the reference.
- **The sense is not weighed.** *uoluit* is from *uolo* or *uoluo*, and *aere* is
  bronze or air: the meter chooses, and it can be wrong.
- **Names** are the first cause of error in Latin: *Simoentis*, *Iuleus*, *Tereus*,
  *Tauromenitanus*.
- **The stem library has errors.** It leaves unmarked long vowels such as those of
  *si*, *uocis*, *huc* and *donec*, or κῆρυξ and γίνεται, and marks as long short ones,
  as in *dabat*. `MORPHEUS_EVIDENCE_UNMARKED` is the weakest evidence for that reason.
- **Vowels in closed syllables** are unknown unless the stem library marks them: the
  weight does not depend on them.
- A text in Greek script has to be converted to Beta Code first.
