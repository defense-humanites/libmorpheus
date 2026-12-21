---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Scansion"
description: "The quantity of each vowel and the weight of each syllable of a Greek or Latin text, and the scansions of a hexameter, a pentameter, or an iambic trimeter. Experimental."
keywords: "scansion, scan, meter, metre, prosody, quantity, long and short syllables, hexameter, pentameter, iambic trimeter, elision"
---

# Scansion

Scansion tells the [weight](/guide/glossary#syllable-weight) of each syllable of a Greek or Latin text, and the [quantity](/guide/glossary#quantity) of its vowels, from their spelling and from the stem library. Given a meter, it also finds how a verse scans. Use it to find the weights of a text, and the quantities it can tell, to scan verse in bulk, or to find the verses that do not scan.

::: warning Experimental
Scansion needs libmorpheus 0.9.0. Its interface is tested, but its judgements may change from one version to the next. [What it cannot do](#what-it-cannot-do) is below.
:::

The text is Beta Code for Greek and ASCII for Latin. Each word is analyzed, but not alone: punctuation ends a word, and a word sees the next one, whose first consonants close its last syllable, or whose first vowel elides its last one. A mark of the text, `_` for a long vowel and `^` for a short one, forces the quantity, though a meter may still go against it.

A text in Greek script is refused, as an invalid argument: [Greek text](/guide/greek-text) converts it to Beta Code. So is an Italian context. A text over 4,096 bytes, or a word of 60 signs or more, fails as too long. A text without a vowel has no scansion.

## Scan a verse

With a meter, the text is one verse: the hexameter, the pentameter, or the iambic trimeter. The result has the scansions that fit, the likeliest first, four at most unless you ask for more, and none when the verse does not fit. Here are the two likeliest of the first verse of the *Aeneid*:

```python
from libmorpheus import Language, Meter, ScansionOptions

latin = library.context("latin-data", Language.LATIN)
verse = "Arma virumque cano, Troiae qui primus ab oris"
options = ScansionOptions(meter=Meter.HEXAMETER, result_limit=2)
for scansion in latin.scan(verse, options):
    print(scansion.pattern, scansion.penalty)
# → -uu-uu-----uu-x 60
# → -uu-uu-uu---uu-x 580
```

```js [node]
import { MorpheusMeter } from "@libmorpheus/node";

const latin = library.createContext("latin-data", MorpheusLanguage.Latin);
const verse = "Arma virumque cano, Troiae qui primus ab oris";
const options = { meter: MorpheusMeter.Hexameter, resultLimit: 2 };
for (const scansion of await latin.scan(verse, options)) {
  console.log(scansion.pattern, scansion.penalty);
}
// → -uu-uu-----uu-x 60
// → -uu-uu-uu---uu-x 580
```

```js [wasm]
import { MorpheusMeter } from "@libmorpheus/wasm";

const latin = morpheus.open({
  stemlib: morpheus.mountDirectory("latin-data", "/latin-data"),
  language: MorpheusLanguage.Latin,
});
const verse = "Arma virumque cano, Troiae qui primus ab oris";
const options = { meter: MorpheusMeter.Hexameter, resultLimit: 2 };
for (const scansion of latin.scan(verse, options)) {
  console.log(scansion.pattern, scansion.penalty);
}
// → -uu-uu-----uu-x 60
// → -uu-uu-uu---uu-x 580
```

```c
const char *path = "latin-data";
morpheus_context *latin = NULL;
const char *verse = "Arma virumque cano, Troiae qui primus ab oris";
morpheus_scansion_options options = {
  .version = MORPHEUS_SCANSION_OPTIONS_VERSION,
  .struct_size = sizeof options,
  .meter = MORPHEUS_METER_HEXAMETER,
  .result_limit = 2,
};
morpheus_scansion_result *result = NULL;
morpheus_scansion scansion;
morpheus_syllable syllable;
if (morpheus_open_path(MORPHEUS_ABI_VERSION, (const uint8_t *)path,
                       strlen(path), MORPHEUS_LANGUAGE_LATIN, &latin)
      == MORPHEUS_OK &&
    morpheus_scan(latin, (const uint8_t *)verse, strlen(verse), &options,
                  &result) == MORPHEUS_OK) {
  for (size_t i = 0; i < morpheus_scansion_result_count(result); i++) {
    morpheus_scansion_result_get(result, i, &scansion);
    for (size_t j = 0; j < scansion.syllable_count; j++) {
      morpheus_scansion_result_syllable(result, i, j, &syllable);
      if (syllable.flags & MORPHEUS_SYLLABLE_VERSE_END) putchar('x');
      else if (syllable.weight != MORPHEUS_WEIGHT_NONE)
        putchar(" u-?"[syllable.weight]);
    }
    printf(" %u\n", scansion.penalty);
  }
}
morpheus_scansion_result_free(result);
// → -uu-uu-----uu-x 60
// → -uu-uu-uu---uu-x 580
```

The examples below go on from this one, with `latin` open. Close it with the others, at the end of the program.

The pattern writes a heavy syllable `-`, a light one `u`, one that may be either `?`, and the last syllable of a verse, whose weight is free, `x`; a syllable that is not heard is left out. :in[python node wasm]{It is a convenience: each syllable is in `syllables`, as below.}:in[c]{The bindings give it as `pattern`; in C, write it from the syllables.}

The **penalty** adds up what is unusual in a scansion, in hundredths of a natural logarithm: something seen once in twenty verses costs about 300. The first scansion above costs little; the second reads *Troiae* in three syllables, its *o* shortened before the *i*, and costs much more. A verse whose best scansion would cost more than 1,500 is refused.

### Sure or not

The first scansion is **sure** when it costs 900 at most, and the next one, if there is one, at least 300 more: with a limit of 1, you cannot tell. The first above is sure. Of the verses that the library calls sure, it scans about 99 in 100 as the published scansions do. Above 900, the verse is irregular, its text is damaged, or it is of another meter. But a line that scans is not always a verse: with its words shuffled, a third of the Latin hexameters still find a scansion, and one in twelve a sure one. Do not look for verse in prose with it.

## Read the syllables

Each syllable gives its place in the text, the quantity of its vowel and what tells it, its weight, its foot, and what happens to it. Here are the syllables of the first two words of the *Iliad*:

```python
from libmorpheus import Meter, ScansionOptions

verse = r"mh=nin a)/eide qea\ *phlhi+a/dew *)axilh=os"
options = ScansionOptions(meter=Meter.HEXAMETER)
best = greek.scan(verse, options)[0]
for syllable in best.syllables:
    if syllable.word < 2:
        print(syllable.text, syllable.quantity, syllable.evidence,
              syllable.weight, syllable.foot)
# → h= long spelling heavy 1
# → i short accent light 1
# → a)/ short unmarked light 1
# → ei long spelling heavy 2
# → e short spelling light 2
```

```js [node] goes-on
const iliad = String.raw`mh=nin a)/eide qea\ *phlhi+a/dew *)axilh=os`;
const [best] = await greek.scan(iliad, {
  meter: MorpheusMeter.Hexameter,
});
for (const syllable of best.syllables) {
  if (syllable.word < 2) {
    console.log(syllable.text, syllable.quantity, syllable.evidence,
      syllable.weight, syllable.foot);
  }
}
// → h= long spelling heavy 1
// → i short accent light 1
// → a)/ short unmarked light 1
// → ei long spelling heavy 2
// → e short spelling light 2
```

```js [wasm] goes-on
const iliad = String.raw`mh=nin a)/eide qea\ *phlhi+a/dew *)axilh=os`;
const [best] = greek.scan(iliad, {
  meter: MorpheusMeter.Hexameter,
});
for (const syllable of best.syllables) {
  if (syllable.word < 2) {
    console.log(syllable.text, syllable.quantity, syllable.evidence,
      syllable.weight, syllable.foot);
  }
}
// → h= 2 2 2 1
// → i 1 3 1 1
// → a)/ 1 5 1 1
// → ei 2 2 2 2
// → e 1 2 1 2
```

```c
const char *verse = "mh=nin a)/eide qea\\ *phlhi+a/dew *)axilh=os";
morpheus_scansion_options options = {
  .version = MORPHEUS_SCANSION_OPTIONS_VERSION,
  .struct_size = sizeof options,
  .meter = MORPHEUS_METER_HEXAMETER,
};
morpheus_scansion_result *result = NULL;
morpheus_scansion best;
morpheus_syllable syllable;
if (morpheus_scan(greek, (const uint8_t *)verse, strlen(verse), &options,
                  &result) == MORPHEUS_OK &&
    morpheus_scansion_result_get(result, 0, &best) == MORPHEUS_OK) {
  for (size_t j = 0; j < best.syllable_count; j++) {
    morpheus_scansion_result_syllable(result, 0, j, &syllable);
    if (syllable.word < 2)
      printf("%.*s %u %u %u %u\n", (int)syllable.length,
             verse + syllable.offset, syllable.quantity,
             syllable.evidence, syllable.weight, syllable.foot);
  }
}
morpheus_scansion_result_free(result);
// → h= 2 2 2 1
// → i 1 3 1 1
// → a)/ 1 5 1 1
// → ei 2 2 2 2
// → e 1 2 1 2
```

The **evidence** says what the quantity rests on:

| Evidence | The quantity rests on |
| --- | --- |
| `text` | A mark of the text itself, `_` or `^`. |
| `spelling` | The letter, a diphthong, a circumflex, an iota subscript. |
| `marked` | A mark of the stem library. |
| `accent` | The place of the Greek accent, where the stem library has no mark. |
| `unmarked` | The lack of a mark in a word that the stem library has: most often a short vowel. |
| `readings` | Nothing: the readings of the word disagree, or the poets do (*mihi*, *illius*). |
| `meter` | The meter alone. |
| `none` | Nothing: the word is unknown. |

A vowel in a closed syllable often has an `unknown` quantity, because the stem library often leaves out the mark there, and the weight of the syllable does not depend on it. The **weight** of a syllable that is not heard is `none`, and its foot 0. In a trimeter the foot is a metron, of two feet; in a pentameter, the third and the sixth are half feet. :in[wasm c]{The codes are in [Values and codes](/reference/values#scansion).}

The **flags** name what happens to a syllable: `elided`, `prodelision` (the *e* of Latin *est* or *es*), `synizesis`, `correption` (a long vowel shortened before a vowel), `hiatus`, `closed` (heavy by position), `stop-and-liquid` (consonants that may close it or not), `lengthened` or `shortened` (for the meter only), and `verse-end`.

## Without a meter

Without a meter, the text may be verse or prose, and the result has one scansion. A syllable whose weight the words leave open is `?`, either: here, the first syllable of *divisa*, long in *divido* but short in *dis-video*, a compound that the engine makes up ([Latin](/guide/latin)), and its last, whose *a* is short in the nominative and long in the ablative. Latin vowels are elided as in verse, and the *e* of *est* is lost:

```python
for syllable in latin.scan("Gallia est omnis divisa")[0].syllables:
    print(syllable.text, syllable.weight, *syllable.flags)
# → a heavy closed
# → i light
# → a heavy closed
# → e none elided prodelision
# → o heavy closed
# → i heavy closed
# → i either
# → i heavy
# → a either
```

```js [node]
const [scansion] = await latin.scan("Gallia est omnis divisa");
for (const syllable of scansion.syllables) {
  console.log(syllable.text, syllable.weight, ...syllable.flags);
}
// → a heavy closed
// → i light
// → a heavy closed
// → e none elided prodelision
// → o heavy closed
// → i heavy closed
// → i either
// → i heavy
// → a either
```

```js [wasm]
const [scansion] = latin.scan("Gallia est omnis divisa");
for (const syllable of scansion.syllables) {
  console.log(syllable.text, syllable.weight, syllable.flags);
}
// → a 2 32
// → i 1 0
// → a 2 32
// → e 0 3
// → o 2 32
// → i 2 32
// → i 3 0
// → i 2 0
// → a 3 0
```

```c
const char *text = "Gallia est omnis divisa";
morpheus_scansion_result *result = NULL;
morpheus_syllable syllable;
if (morpheus_scan(latin, (const uint8_t *)text, strlen(text), NULL,
                  &result) == MORPHEUS_OK) {
  size_t j = 0;
  while (morpheus_scansion_result_syllable(result, 0, j++, &syllable)
         == MORPHEUS_OK)
    printf("%.*s %u %u\n", (int)syllable.length, text + syllable.offset,
           syllable.weight, syllable.flags);
}
morpheus_scansion_result_free(result);
// → a 2 32
// → i 1 0
// → a 2 32
// → e 0 3
// → o 2 32
// → i 2 32
// → i 3 0
// → i 2 0
// → a 3 0
```

The last syllable of a text is judged like the others, since prose has no verse end. The option :n[spelling_only / spellingOnly / spellingOnly / MORPHEUS_SCANSION_SPELLING_ONLY] judges without analyzing the words, from the spelling and the accent alone: it is faster, and in Latin far less often right.

## Prepare the text

Proper names are in the stem library with their capital: *Troia* is known, *troia* is not, and its vowels are then judged by habit, with the evidence `none`. Take the brackets and other signs of an editor out of the text first, for they end a word.

## What it cannot do

- **Meters.** The hexameter, the elegiac pentameter, and the iambic trimeter of Greek tragedy. No lyric meter, no trochees or anapaests, no Roman comedy. Comedy is freer, and Latin trimeters are scanned but were not measured.
- **The sense is not weighed.** *uoluit* is from *uolo* or *uoluo*, and *aere* is bronze or air: the meter chooses, and it can be wrong.
- **Names** are the first cause of error in Latin: an *I* that is a vowel (*Iasonis*), *-eia* (*Rhoeteia*), *-eus* (*Nereus*).
- **The stem library has errors** of quantity: it leaves unmarked the long vowels of *si*, *uocis*, or κήρυκος, and marks as long the short one of *dabat*. The evidence `unmarked` is the weakest for that reason.
- **Hypermetric verses**, whose last vowel is lost before the next verse, have a syllable too many and are refused.

### How good it is

The scansions of the library were compared with published ones, over texts from which its rules were not written: those of [Hypotactic](https://hypotactic.com/), by David Chamberlain, for Greek, and those of [Pedecerto](https://www.pedecerto.eu/), itself a program, for Latin. It scans 99.2 % of the Latin hexameters and 99.1 % of the Greek ones as they do, and 91.5 % of the trimeters of Lycophron.

Where the two differ, the library is not always the one at fault. 200 of these verses were judged one by one, though only by a language model, from memory and without a dictionary: it sided with the library for most of those of Lycophron and Theocritus, and with Pedecerto for most of the Latin ones. [How scansion works and how good it is](https://github.com/defense-humanites/libmorpheus/blob/main/docs/scansion.md) gives the rules, the measures, and the other limits. [SEDES](https://github.com/sasansom/sedes), a second reference for Greek and mostly a program too, agrees with it on 98.2 to 99.8 % of the hexameters of six texts. Johan Winge's Latin Macronizer, which does not aim at scansion, scans 94.9 % of the same Latin hexameters as Pedecerto does; it ran without the tagger with which it chooses between the readings of a word, and would do better with it.

## From the command line

`scando`, beside `cruncher` in the native package, scans one verse on each line of its standard input. The environment variable `MORPHLIB` gives the stem library:

```sh
export MORPHLIB="$PWD/latin-data"
echo 'Arma virumque cano, Troiae qui primus ab oris' |
  morpheus-native/bin/scando -L -m hexameter -n 2
```

| Option | Effect |
| --- | --- |
| `-L` | Latin |
| `-m METER` | `hexameter`, `pentameter`, `elegiac` (the two in turn), or `trimeter`; none by default |
| `-n COUNT` | Up to COUNT scansions of a verse: 1 by default, 16 at most |
| `-s` | Judges without analyzing the words |
| `-v` | Writes each syllable, with its quantity and what tells it |

`scando -h` explains what it prints.
