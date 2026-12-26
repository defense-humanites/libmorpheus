<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Scansion

`morpheus_scan()` judges the syllables of a Greek or Latin text, and scans
hexameters, pentameters and iambic trimeters. [The C
API](https://libmorpheus.humanites.fr/c/api#morpheus_scan) describes the calls. This page says what the judgements rest on, where the costs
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

1. a mark in the text, `_` or `^` (but a diphthong stays long, and a meter may go
   against a mark, at a high cost);
2. the spelling: η, ω, ε, ο, a diphthong, a circumflex, an iota subscript;
3. a mark of the stem library;
4. the Greek accent (Smyth 163-170): the last vowel is short after a circumflex
   on the syllable before it, or an acute two syllables before it; an acute before
   a last short vowel stands on a short one, and after a long vowel with an acute
   the last is long. Words written with an enclitic, οὔτε, ὅστις, τοίνυν, are
   not judged so;
5. the lack of a mark in a word that the stem library has: probably short.

A vowel of an unknown word is judged by what is most frequent for its letter and
place. A few dozen Latin and Greek words that the letters or the stem library
leave in doubt (*mihi*, *illius*, *cui*, *deinde*, *aere*, *Ioue*, *abiete*, ἔα) have
rules of their own in `src/scan/prosody.c`.

**Syllables.** A syllable is heavy when its vowel is long or when two consonants
follow, over the end of the word too. ζ, ξ, ψ, and Latin *x*, *z* and the *j* of
*maior*, count for two; Latin *h* for none. Before a stop and a liquid it may be either,
and in Greek before a voiceless or aspirated stop and a nasal too. Greek βλ and γλ
nearly always close it; γν, γμ, δν, δμ and Latin *gn* always do. A prefix that keeps its consonant closes it (ἐκ-λείπω, *ab-rumpo*).

**Between words.** Greek writes its elisions. A long final vowel before a vowel
may be shortened. A Latin vowel, or vowel and *m*, is lost before a vowel or *h*;
*est* loses its own. Interjections (*o*, *heu*) are kept.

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
scanned. The texts are read from pinned clones and not
copied here, but for 22 Greek verses of Hypotactic in `test/scan-verses.tsv`.

| Reference | Content | Licence |
| --- | --- | --- |
| [Hypotactic](https://hypotactic.com/), by David Chamberlain, as collected in [Urdatorn/hypotactic](https://github.com/Urdatorn/hypotactic) `64a900b` | Greek | CC BY 4.0 |
| [Pedecerto](https://www.pedecerto.eu/), as collected in [bnagy/mqdq-parser](https://github.com/bnagy/mqdq-parser) `84d053b` | Latin | CC BY-NC-ND 4.0 |

The texts have two roles. The rules and their costs were written while looking at
the *working* texts. The *test* texts were opened once, after the rules were
frozen (revision `91730d7`). Later changes concern what is said of a syllable, not
its weight: measured again, the library gives the same counts. Trust the test texts.

*Same scansion* is the share of verses where every syllable but the last, which is
free, has the weight that the reference gives. *Spelling alone* is the same, by
the same engine, without the stem library (`MORPHEUS_SCANSION_SPELLING_ONLY`).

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

Over all of them, with 14 pentameters of Theocritus that the table leaves out:

| | Target | Found |
| --- | ---: | ---: |
| Latin hexameters, same scansion | 95 % | 99.2 % |
| Greek hexameters | 98.5 % | 99.1 % |
| Greek trimeters (Lycophron) | 92 % | **91.5 %** |
| Sure verses, same scansion, by language and meter | 99 % | 99.4 to 100 %; **98.2 %** of 218 Greek pentameters |
| Latin words with the right number of syllables | 99 % | 99.7 % |
| Latin syllables judged without a meter | 88 % | 89.5 % |
| of these, right | 98.5 % | **98.4 %** |

The targets were set before the code was written, in the plan of the work, which is
not in this repository. Three, in bold, are missed, and are left as they came out.
By text, the sure verses are right from 95.0 % (Theocritus) to 100 %.

Some references are not a possible verse of their meter, for want of a syllable, or
for one too many in the hypermetric verses of the *Georgics*: 41 verses of
Theocritus, 11 of Callimachus, 26 of the other texts. They count as
errors above. Without them, Theocritus goes from 94.7 to 96.3 %, the pentameters of
Callimachus from 97.6 to 99.5 %, and all the sure Greek pentameters are right.

### Who is right when they differ

The references are not faultless. Pedecerto is itself a program. Hypotactic's
digital texts lost the diaeresis of many words, in the *Odyssey* above all, where
hundreds of lines have lost one. So 200 verses were drawn from the 662 that the library
scans otherwise than the reference in ten of the eleven test texts (the 10 of
Aratus, and the 29 verses that the library refuses, were not drawn), by lots of a
fixed size for each text. They were judged by an independent reader
(a language model, working from memory, without a dictionary) who saw two
unnamed scansions in random order:

| Text | Judged | Library right | Reference right | Both may stand |
| --- | ---: | ---: | ---: | ---: |
| Lycophron | 50 | 40 | 4 | 6 |
| Theocritus, Callimachus | 45 | 42 | 2 | 1 |
| Quintus, Nonnus | 30 | 7 | 11 | 12 |
| Latin texts | 75 | 6 | 64 | 5 |

The verdicts are in
[`scansion-arbitration.tsv`](qualification/scansion-arbitration.tsv). In one of the
Latin verses neither was right; it is counted with the reference. So:

- the figures for Lycophron and Theocritus are those of the reference more than of
  the library. Hypotactic often writes light what the dictionary has long, where
  the meter takes either (ψυχρός, κρατήρ). This is also why the stem library seems
  to do harm in Lycophron: it knows these vowels;
- the figures for Latin are fair: most differences are errors here;
- the eleven verses of Quintus all have Πηλείδης or Πηλείων, where the text has no
  diaeresis and the reference scans one. The other frequent cause in Quintus and
  Nonnus, forms of δήϊος such as δηΐων, may stand both ways for this reader: with the
  first two vowels joined, as the reference has them, or both short. Another reader
  held the reference to be right.

This is an indication, not a proof: the lots are small, the reader can be wrong, and
verses where the library and the reference agree were not judged, so that an error
they share is not seen.

### A second reference for Greek: SEDES

[SEDES](https://github.com/sasansom/sedes) scans Greek hexameters (revision
`b4de03d`). Most of its verses are scanned by a program, from the spelling and the
meter alone, and from 1 to 6 % of them by hand, mostly where the program does not
decide. The library scanned the text of SEDES, with the same frozen rules. The *Homeric
Hymns* had not been used here before. Eighteen verses, without one scansion in SEDES or
that are no hexameter, are left out.

| Text | Verses | Same as SEDES | Sure | Same, of the sure |
| --- | ---: | ---: | ---: | ---: |
| Nonnus | 21,279 | 99.6 | 99.1 | 99.7 |
| Quintus of Smyrna | 8,794 | 98.7 | 97.4 | 99.1 |
| Theocritus | 2,502 | 98.6 | 96.2 | 99.3 |
| Aratus | 1,155 | 99.8 | 99.0 | 99.9 |
| Callimachus, *Hymns* | 934 | 98.7 | 97.6 | 99.3 |
| *Homeric Hymns* | 2,342 | 98.2 | 97.5 | 99.2 |

Theocritus goes from 94.7 %, as Hypotactic has him (96.3 % without the impossible
verses), to 98.6 %. On the 712 verses scanned by hand, which are the hard ones, the
library agrees in 95.1 %.

The verses that have the same letters in both references were then compared three
ways, the library scanning the text of Hypotactic, whose accents and diaereses may
differ. Verses that SEDES has twice are left out. Where the library and Hypotactic
differ:

| Text | Library and Hypotactic differ | SEDES as the library | SEDES as Hypotactic | SEDES otherwise |
| --- | ---: | ---: | ---: | ---: |
| Nonnus | 35 | 9 | 26 | 0 |
| Quintus of Smyrna | 90 | 83 | 6 | 1 |
| Theocritus | 127 | 120 | 5 | 2 |
| Aratus | 9 | 8 | 1 | 0 |
| Callimachus, *Hymns* | 15 | 13 | 2 | 0 |
| **All** | **276** | **233** | **40** | **3** |

SEDES scans like the library in 233 of these 276 verses. But 173 of the 233 were scanned
by its program, which works much as the library does on such verses, so that both can be
misled alike. By hand, it has 72: 60 as the library, 11 as Hypotactic, one otherwise.

- **Theocritus.** The arbitration above is supported: by hand, 16 as the library, 2 as
  Hypotactic, one otherwise. For Callimachus there are only three verses by hand, all as
  the library.
- **Quintus.** In some 50 verses a name such as Πηλείδης is concerned, scanned by the
  program: a missing diaeresis misleads it as it does the library, and this proves
  nothing. In 30 others, with forms such as δηΐων, the hand scansions have two short
  vowels, as the library does, where Hypotactic joins them in one syllable (38 of 39
  verses, with those of Nonnus). The meter allows both: it is a shared convention, not a
  proof.
- **Nonnus.** SEDES is mostly against the library, for χρύσεος and Αἰγύπτιος above all.

Where the library and Hypotactic agree, SEDES differs in 187 verses of 33,412
(0.6 %). That is about the most that errors of both could hide here, if SEDES does not
share them. SEDES says nothing of trimeters and pentameters, hence nothing of the
targets that are missed.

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
Aeschylus are sure, against 47 %. In the Greek hexameter, next to nothing: the
spelling and the meter are enough.

### Verse that is not verse

The words of each verse were also shuffled, and scanned again. A shuffled verse can
be a verse by chance, so that some acceptance is right. Refused, in the test texts: 88 % of the
Greek hexameters, 81 % of the trimeters, 67 % of the Latin hexameters, 89 to 92 % of
the pentameters (in the working texts, 84 % of the Greek hexameters). Between 3 % (Greek hexameters) and 8 % (Latin ones) are accepted as
sure. Do not use it to find verse in prose.

### The former `scando`

The first program could only be compared word by word, over a draw of 2,000 verses
of each test text, and leaving out words that the verse shortens. Of the Latin
words, 67 % had the right weights, and 18 % the wrong number of syllables. It is
0.3 % now, of all the words, with the monosyllables and shortened words that the
first figure leaves out. Of the Greek words, 76 % had the right weights.

### Another program for Latin

The [Latin Macronizer](https://github.com/Alatius/latin-macronizer) of Johan Winge
(revision `81f95a1`) marks the long vowels of a text, and can scan it to choose between
the readings of a word. Both programs scanned the verses of Pedecerto. Same scansion:

| Text | Meter | Verses | Library | Macronizer | Refused by the Macronizer |
| --- | --- | ---: | ---: | ---: | ---: |
| Silius Italicus | hexameter | 12,200 | 99.5 | 96.5 | 1.8 |
| Statius, *Thebaid* | hexameter | 9,746 | 99.0 | 93.9 | 3.9 |
| Juvenal | hexameter | 3,866 | 99.1 | 91.8 | 5.4 |
| Ovid, *Fasti* | hexameter | 2,486 | 99.1 | 96.3 | 2.5 |
| Ovid, *Fasti* | pentameter | 2,486 | 99.5 | 97.5 | 2.2 |
| Virgil, *Georgics* | hexameter | 2,188 | 98.6 | 95.2 | 3.3 |

Over the 30,486 hexameters, the library has 99.2 % and the Macronizer 94.9 %. The
library alone is right in 1,452, and the Macronizer alone in 158. In 40, both have the
same scansion against Pedecerto. Near a third of the verses that the Macronizer misses
(451 of 1,540) have a word in *-o* whose last vowel is short in verse, as *ergo* or
*nemo*, and that its list gives as long only.

This is no judgement of the Macronizer:

- scansion is not its purpose, but a help to it, and a verse that it does not scan still
  gets its long vowels;
- the rules of the library were written while looking at other texts of Pedecerto;
- it ran without RFTagger, a program that it uses to choose the first reading of a word,
  and that could not be had here. The choice was drawn at random instead, three times:
  for each text the results are within 0.2 % of one another, so that it matters little
  for scansion. The figures are those of the first draw;
- it ran as its own page runs it, with its list of words and without calling Morpheus.
  The texts had no punctuation, but for a full stop after each verse, which helps it,
  and the capital V of Pedecerto (*Vt*) was put back to U, which it needs.

It takes words and quantities from Morpheus too, so that the two can share errors.

### Measuring again

```sh
python3 tools/measure-scansion.py --references DIR library \
  --library build/release/libmorpheus.so \
  --greek vendor/alpheios-morpheus/dist/stemlib --latin stemlib --texts iliad
```

`tools/compare-scansion.py` makes the comparisons with SEDES and the Macronizer, from
clones named `sedes` and `macronizer`. `DIR` holds clones of the two references, named `hypotactic` and `pedecerto`, at
the revisions above. `--texts` names the texts, `--sample` draws some of their
verses, and the test texts need `--open-test-texts`. The counts are in [`qualification/scansion-test-texts.json`](qualification/scansion-test-texts.json),
[`scansion-working-texts.json`](qualification/scansion-working-texts.json),
[`scansion-first-scando.json`](qualification/scansion-first-scando.json),
[`scansion-sedes.json`](qualification/scansion-sedes.json) and
[`scansion-macronizer.json`](qualification/scansion-macronizer.json).

## Limits

- **Meters.** The hexameter, the pentameter and the iambic trimeter. No lyric, no
  trochees or anapaests, no Roman comedy. The trimeter is that of Greek tragedy:
  comedy is freer, and Latin trimeters such as those of Horace are scanned but were
  not measured. Porson's bridge is not looked at.
- **Hypermetric verses**, whose last vowel is lost before the next verse (*Aeneid*
  1.332), have a syllable too many and are refused.
- **Sure is not certain.** Two in a hundred of the sure trimeters of Aeschylus are
  scanned otherwise by the reference.
- **The sense is not weighed.** *uoluit* is from *uolo* or *uoluo*, and *aere* is
  bronze or air: the meter chooses, and it can be wrong.
- **Names** are the first cause of error in Latin: an *I* that is a vowel (*Iasonis*,
  *Iuleus*), *-eia* and *-oia* (*Rhoeteia*), *-eus* (*Nereus*), and *Simoentis*. A
  name without its capital is known less often.
- **Latin hiatus.** A long vowel kept and shortened before the next word (*uale,
  uale, inquit*, *qui amant*) is often scanned wrongly.
- **Trimeters.** The anapaest of a proper name in the second or fourth foot is not
  read, and is scanned wrongly or refused; it is frequent in Euripides. A choliamb
  can be taken for a trimeter, and called sure.
- **The stem library has errors.** It leaves unmarked long vowels such as those of
  *si*, *uocis*, *huc* and *donec*, or κῆρυξ and γίνεται, and marks as long short ones,
  as in *dabat*. *nemo* has no mark at all. `MORPHEUS_EVIDENCE_UNMARKED` is the weakest evidence for that reason.
- **Vowels in closed syllables** are unknown unless the stem library marks them: the
  weight does not depend on them.
- A text in Greek script has to be converted to Beta Code first.
