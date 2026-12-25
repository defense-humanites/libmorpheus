// SPDX-License-Identifier: AGPL-3.0-or-later
#ifndef MORPHEUS_LATIN_SPELLING_INTERNAL_H
#define MORPHEUS_LATIN_SPELLING_INTERNAL_H

#include <ascii_ctype.h>
#include <stddef.h>
#include <string.h>

/*
 * The most letters i of a word read as j at once. No entry of the stem
 * library has more than two (jejunus).
 */
#define MORPHEUS_LATIN_J_LIMIT 2

/*
 * The most spellings of one word that are tried, each with the search of its
 * enclitics, its preverbs and its j's. Made-up words could have millions. The
 * forms of the treebanks that have an analysis take 96 at most, with an
 * enclitic added (Conuiuendumcumque); those without one, some 300.
 */
#define MORPHEUS_SPELLING_LIMIT 1000

/* Only an interior i followed by a vowel can take this historical retry. */
static inline int
morpheus_latin_can_retry_j(const char *position)
{
  return position && position[0] == 'i' && position[1] != '\0' &&
         position[2] != '\0' && strchr("aeiou",position[1]) != NULL;
}

/*
 * Expand the historical ex[cpt] spelling without reading stale tail bytes:
 * expecto, exspecto. With vowels, exulto and exsulto too: this makes many a
 * wrong word (exit, ex-sit), and is for those that have no reading.
 */
static inline int
morpheus_latin_expand_ex(char *word, size_t capacity, int vowels)
{
  char *end;
  size_t length;

  if (!word || !capacity) return 0;
  end = memchr(word,'\0',capacity);
  if (!end) return 0;
  length = (size_t)(end-word);
  if (length < 3 || length >= capacity-1 ||
      word[0] != 'e' || word[1] != 'x' ||
      !strchr(vowels ? "cptaeiou" : "cpt",word[2]))
    return 0;

  /* The terminator must move too; one extra byte is needed for the s. */
  memmove(word+3,word+2,length-2+1);
  word[2] = 's';
  return 1;
}

/*
 * Spell as v, in place, each u that a vowel follows, but after a q or before
 * another u: ceruical, centumuiros, uua. Returns how many there were.
 */
static inline int
morpheus_latin_inner_u_to_v(char *word)
{
  int changes = 0;
  size_t i;

  if (!word[0]) return 0;
  if ((word[0] == 'u' || word[0] == 'U') && word[1] == 'u' && word[2] &&
      strchr("aeio",word[2])) {
    word[1] = 'v';
    changes++;
  }
  for (i = 1; word[i]; i++)
    if (word[i] == 'u' && word[i-1] != 'q' && word[i-1] != 'Q' &&
        word[i+1] && strchr("aeio",word[i+1])) {
      word[i] = 'v';
      changes++;
    }
  return changes;
}

/* Whether the word has two letters or more, and no small one. */
static inline int
morpheus_latin_all_capitals(const char *word)
{
  size_t letters = 0;

  for (; *word; word++) {
    if (islower((unsigned char)*word)) return 0;
    if (isupper((unsigned char)*word)) letters++;
  }
  return letters > 1;
}

/* Spell every v as u, in place. */
static inline void
morpheus_latin_v_to_u(char *word)
{
  for (; *word; word++)
    if (*word == 'v') *word = 'u';
}

/*
 * The spellings of a capital V, in the order they are tried. After a q it is
 * u in all of them: quamvis.
 */
enum {
  /* v before a vowel, u elsewhere; VV that no vowel follows is vu: servus */
  MORPHEUS_LATIN_V_SERVUS,
  /* the same, but VV that no vowel follows is uu: versuum */
  MORPHEUS_LATIN_V_VERSUUM,
  /* u, as Morpheus always has read it: voluit. At the end v stays as it is */
  MORPHEUS_LATIN_V_VOWEL,
  MORPHEUS_LATIN_V_SPELLINGS
};

/* Lowercase a word, its v spelled as the given way has it. */
static inline void
morpheus_latin_spell_v(char *out, const char *word, size_t capacity, int way)
{
  size_t i;

  for (i = 0; word[i] && i+1 < capacity; i++)
    out[i] = (char)tolower((unsigned char)word[i]);
  out[i] = '\0';

  for (i = 0; out[i]; i++) {
    const char next = out[i+1];

    if (out[i] != 'v') continue;
    if (i && out[i-1] == 'q') {
      out[i] = 'u';
    } else if (way == MORPHEUS_LATIN_V_VOWEL) {
      if (next) out[i] = 'u';
    } else if (way == MORPHEUS_LATIN_V_SERVUS && next == 'v' &&
               (!out[i+2] || !strchr("aeiou",out[i+2]))) {
      out[++i] = 'u';
    } else if (!next || !strchr("aeiou",next)) {
      out[i] = 'u';
    }
  }
}

/*
 * The most v of a word that are each tried as v and as u: no more than 16
 * spellings. The words of the stem library that need it have two or three.
 */
#define MORPHEUS_LATIN_FREE_V_LIMIT 4

/*
 * Lowercase a word, each v that can be a consonant spelled as its bit of
 * vowels has it, u if it is set: suavis and evacuatur have one of each. Such
 * a v comes before a vowel, or before another v that is one, and not after a
 * q. The other ones are u.
 *
 * Returns how many v have a bit. Sets *possible to 0 when the spelling has a
 * consonant v that no vowel follows.
 */
static inline size_t
morpheus_latin_mix_v(char *out, const char *word, size_t capacity,
                     unsigned vowels, int *possible)
{
  size_t i;
  size_t free_v = 0;

  for (i = 0; word[i] && i+1 < capacity; i++)
    out[i] = (char)tolower((unsigned char)word[i]);
  out[i] = '\0';

  for (i = 0; out[i]; i++) {
    if (out[i] != 'v') continue;
    if ((i && out[i-1] == 'q') || !out[i+1] || !strchr("aeiouv",out[i+1])) {
      out[i] = 'u';
    } else {
      if (free_v < MORPHEUS_LATIN_FREE_V_LIMIT && (vowels >> free_v & 1))
        out[i] = 'u';
      free_v++;
    }
  }
  *possible = !strstr(out,"vv");
  return free_v;
}

#endif
