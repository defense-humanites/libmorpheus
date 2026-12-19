// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Antoine Boquet

#ifndef MORPHEUS_PROSODY_H
#define MORPHEUS_PROSODY_H

#include <stddef.h>
#include <stdint.h>

/*
 * The syllables of a word, the quantity of their vowels, and what the next
 * word does to the last of them.
 *
 * Every judgement is a pair of costs, one for each answer, in hundredths of a
 * natural logarithm: an answer seen once in twenty costs 300, an answer that is
 * nearly always right costs next to nothing. Costs add up along a verse, so
 * that the cheapest scansion is the most likely one, and the difference between
 * two scansions tells by how much.
 */

#define PROSODY_WORD_LETTERS 60
#define PROSODY_READINGS 24
/* A cost that no scansion can pay. */
#define PROSODY_NEVER 100000

typedef enum {
  PROSODY_GREEK,
  PROSODY_LATIN
} prosody_language;

/* Which habits apply: those of epic and elegy, of dialogue, or none known. */
typedef enum {
  PROSODY_PLAIN,
  PROSODY_DACTYLIC,
  PROSODY_IAMBIC,
  PROSODY_STYLE_COUNT
} prosody_style;

/* The signs that the text itself writes on a letter. */
#define PROSODY_ACUTE 0x01u
#define PROSODY_GRAVE 0x02u
#define PROSODY_CIRCUMFLEX 0x04u
#define PROSODY_DIAERESIS 0x08u
#define PROSODY_SUBSCRIPT 0x10u
#define PROSODY_BREATHING 0x20u
#define PROSODY_MACRON 0x40u
#define PROSODY_BREVE 0x80u

/* What a reading of the analyzer says of a letter. */
typedef enum {
  PROSODY_SILENT,       /* nothing: the letter is not in the reading */
  PROSODY_UNMARKED,
  PROSODY_MARKED_LONG,
  PROSODY_MARKED_SHORT,
  PROSODY_CONSONANT,    /* the reading writes j or v */
  PROSODY_CONTRACTED    /* the vowel of a crasis */
} prosody_mark;

typedef struct {
  size_t start;                        /* offset of the first byte in the text */
  size_t end;
  size_t count;                        /* letters */
  char letters[PROSODY_WORD_LETTERS];  /* lowercase */
  uint8_t signs[PROSODY_WORD_LETTERS];
  size_t offsets[PROSODY_WORD_LETTERS];
  size_t ends[PROSODY_WORD_LETTERS];
  int capital;
  int elided;                          /* ends with an apostrophe */
  int aphaeresis;                      /* begins with one */
  char form[PROSODY_WORD_LETTERS];     /* what the analyzer is asked */
} prosody_word;

typedef struct {
  uint8_t marks[PROSODY_WORD_LETTERS]; /* prosody_mark */
  int known;                           /* the analyzer gave this reading */
  int capital;
  size_t closed_prefix;                /* letters of a preverb that keeps its consonant */
  /* Vowels that the reading keeps apart from the one before, as in *)atrei/+dhs,
   * whether the text does or not. */
  uint8_t apart[PROSODY_WORD_LETTERS];
  /* Letters that this reading marks long and another one leaves unmarked. */
  uint8_t disputed[PROSODY_WORD_LETTERS];
  int cost;
} prosody_reading;

/* Why a vowel is held to be long or short. */
typedef enum {
  PROSODY_BY_TEXT,
  PROSODY_BY_SPELLING,
  PROSODY_BY_ACCENT,
  PROSODY_BY_MARK,
  PROSODY_BY_SILENCE,
  PROSODY_BY_NOTHING
} prosody_reason;

/* What stands between the vowel and the next one in the word. */
typedef enum {
  PROSODY_NO_CONSONANT,
  PROSODY_ONE_CONSONANT,
  PROSODY_STOP_AND_LIQUID,       /* may begin the next syllable: pa-tris */
  PROSODY_VOICED_AND_LIQUID,     /* seldom does: bl, gl */
  PROSODY_GLIDE,                 /* the j of major, held for two */
  PROSODY_CLOSED
} prosody_closure;

typedef struct {
  uint8_t first;                 /* letters of the vowel or diphthong */
  uint8_t last;
  uint8_t closure;               /* prosody_closure; unused for the last one */
  uint8_t reason;                /* prosody_reason */
  uint8_t diphthong;
  int long_cost;                 /* that the vowel is long, or short */
  int short_cost;
  int merge_cost;                /* that it makes one syllable with the next */
  int split_cost;                /* that it does not: a possible diphthong */
} prosody_nucleus;

/* What the beginning of a word does to the syllable before it. */
typedef enum {
  PROSODY_BEFORE_NOTHING,        /* the verse ends */
  PROSODY_BEFORE_VOWEL,
  PROSODY_BEFORE_OU,             /* Greek ou or ei, which mh/ and h)\ join */
  PROSODY_BEFORE_CONSONANT,
  PROSODY_BEFORE_RHO,
  PROSODY_BEFORE_SONANT,         /* l m n s, and w */
  PROSODY_BEFORE_STOP_AND_LIQUID,
  PROSODY_BEFORE_VOICED_AND_LIQUID,
  PROSODY_BEFORE_CLUSTER,
  PROSODY_BEFORE_S_CLUSTER,
  PROSODY_BEFORE_EST,            /* Latin est and es, which lose their vowel */
  PROSODY_ONSET_COUNT
} prosody_onset;

typedef struct {
  size_t count;
  prosody_nucleus nuclei[PROSODY_WORD_LETTERS];
  uint8_t onset;                 /* prosody_onset of the word itself */
  uint8_t coda;                  /* consonants after the last vowel, at most 2 */
  uint8_t coda_closure;          /* prosody_closure of them before a vowel */
  uint8_t elided;                /* the text has elided the vowel after them */
  uint8_t final_m;
  uint8_t final_double;          /* hic, hoc: one letter, perhaps two sounds */
  uint8_t joins;                 /* a final vowel that joins the next: mh/ ou) */
  uint8_t interjection;
  int cost;                      /* of reading the letters this way */
} prosody_variant;

/*
 * Read the next word of the text from *position. Returns 1 for a word, 0 at the
 * end, -1 when the text has a byte that cannot be read, -2 when a word is too
 * long.
 */
int prosody_next_word(prosody_language language, const char *text,
                      size_t length, size_t *position, prosody_word *word);

/* Compare a form of the analyzer, with its signs, with the word. Returns 0
 * when it tells nothing of these letters. */
int prosody_align(prosody_language language, const prosody_word *word,
                  const char *workword, const char *lemma,
                  const char *preverb, int crasis, prosody_reading *reading);

/*
 * Compare the readings of one word with each other, and add those that the data
 * imply. `room` is the size of the array; returns the new count.
 */
size_t prosody_compare(prosody_language language, const prosody_word *word,
                       prosody_reading *readings, size_t count, size_t room);

/* The reading of a word that the analyzer does not know. */
void prosody_unknown_reading(const prosody_word *word,
                             prosody_reading *reading);

/*
 * The syllables that one reading gives. `lead` holds the consonants of
 * elided words without a vowel, such as d', that begin this one; `tail` counts
 * those that end it.
 */
void prosody_syllabify(prosody_language language, prosody_style style,
                       const prosody_word *word,
                       const prosody_reading *reading, const char *lead,
                       size_t tail, prosody_variant *variant);

/* Whether the next word begins with a vowel, est apart. */
int prosody_before_vowel(prosody_onset next);

/* What can become of a syllable, and at what cost. */
typedef struct {
  int heavy;
  int light;
  int dropped;                   /* elided, or joined to the next word */
} prosody_costs;

/* Costs of a syllable that is not the last of its word. */
prosody_costs prosody_inner_costs(prosody_language language,
                                  prosody_style style,
                                  const prosody_variant *variant,
                                  size_t index);

/* Costs of the last syllable of a word before a word that begins so. */
prosody_costs prosody_final_costs(prosody_language language,
                                  prosody_style style,
                                  const prosody_variant *variant,
                                  prosody_onset next);

/* Whether the first vowel is lost after a vowel: Latin est. */
int prosody_loses_first(const prosody_variant *variant,
                        const prosody_variant *previous);

#endif
