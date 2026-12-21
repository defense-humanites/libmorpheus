// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Antoine Boquet

#ifndef MORPHEUS_VERSE_H
#define MORPHEUS_VERSE_H

#include "meter.h"
#include "prosody.h"

/* No verse of these meters has as many vowels, or words. */
#define VERSE_NUCLEI 64
#define VERSE_WORDS 48
#define VERSE_SCANSIONS 16

typedef struct {
  prosody_variant *variants;     /* at least one */
  size_t count;
} verse_word;

/* What became of a vowel. */
typedef enum {
  VERSE_HEAVY=1,
  VERSE_LIGHT,
  VERSE_DROPPED,                 /* elided, or joined to the next word */
  VERSE_LOST,                    /* the e of Latin est */
  VERSE_MERGED,                  /* in one syllable with the next vowel */
  VERSE_FREE                     /* the last of the verse, of either weight */
} verse_fate;

typedef struct {
  int cost;
  size_t weight_count;
  uint8_t weights[VERSE_NUCLEI]; /* of the syllables that are heard */
  size_t count;                  /* vowels */
  uint8_t fates[VERSE_NUCLEI];
  uint8_t feet[VERSE_NUCLEI];
  uint8_t variants[VERSE_WORDS]; /* the variant of each word */
} verse_scansion;

typedef enum {
  VERSE_OK,
  VERSE_NO_MEMORY
} verse_status;

/*
 * The cheapest scansions of a verse in a meter, the best first. No two have the
 * same weights: of those that do, the cheapest is kept. *found is 0 when the
 * words do not fit for `budget` at most.
 *
 * Every word has a vowel, and its variants all end with the same consonants:
 * what follows depends on them, and the search forgets which variant it read.
 * prosody_syllabify() takes them from the letters, never from the reading. A
 * word that begins as PROSODY_BEFORE_EST has no other vowel, and ends with a
 * consonant that is not m.
 */
verse_status verse_fit(prosody_language language, meter_kind meter,
                       const verse_word *words, size_t word_count, int budget,
                       size_t limit, verse_scansion *scansions, size_t *found);

/* Costs of two vowels of one word that make one syllable. */
prosody_costs verse_merged_costs(prosody_language language,
                                 const prosody_variant *variant, size_t first,
                                 prosody_costs second);

#endif
