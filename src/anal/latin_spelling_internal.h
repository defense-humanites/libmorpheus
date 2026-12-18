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

/* Only an interior i followed by a vowel can take this historical retry. */
static inline int
morpheus_latin_can_retry_j(const char *position)
{
  return position && position[0] == 'i' && position[1] != '\0' &&
         position[2] != '\0' && strchr("aeiou",position[1]) != NULL;
}

/* Expand the historical ex[cpt] spelling without reading stale tail bytes. */
static inline int
morpheus_latin_expand_ex(char *word, size_t capacity)
{
  char *end;
  size_t length;

  if (!word || !capacity) return 0;
  end = memchr(word,'\0',capacity);
  if (!end) return 0;
  length = (size_t)(end-word);
  if (length < 3 || length >= capacity-1 ||
      word[0] != 'e' || word[1] != 'x' ||
      (word[2] != 'c' && word[2] != 'p' && word[2] != 't'))
    return 0;

  /* The terminator must move too; one extra byte is needed for the s. */
  memmove(word+3,word+2,length-2+1);
  word[2] = 's';
  return 1;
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

/* The spellings of a capital V, in the order they are tried. */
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
    if (way == MORPHEUS_LATIN_V_VOWEL) {
      if (next) out[i] = 'u';
    } else if (way == MORPHEUS_LATIN_V_SERVUS && next == 'v' &&
               (!out[i+2] || !strchr("aeiou",out[i+2]))) {
      out[++i] = 'u';
    } else if (!next || !strchr("aeiou",next)) {
      out[i] = 'u';
    }
  }
}

#endif
