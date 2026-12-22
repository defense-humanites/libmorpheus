// SPDX-License-Identifier: AGPL-3.0-or-later

/*
 * A context remembers the stems, preverbs and keys that it looked for last.
 * What it finds in a word must not depend on the words before it, nor on the
 * options that they were read with.
 */

#include <assert.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include <morpheus/morpheus.h>

#if !defined(MORPHEUS_TEST_STEMLIB) || !defined(MORPHEUS_TEST_GREEK_STEMLIB)
#error MORPHEUS_TEST_STEMLIB and MORPHEUS_TEST_GREEK_STEMLIB are required
#endif

#define ROUNDS 4

typedef struct {
  const char *word;
  morpheus_options options;
} request;

static const request greek[] = {
  { "e)/luse", 0 }, { "e)/luse", MORPHEUS_OPTION_VERBS_ONLY },
  { "e)/luse", MORPHEUS_OPTION_DIALECT_DORIC }, { "luse", 0 },
  { "luse", MORPHEUS_OPTION_IGNORE_ACCENTS }, { "a)pi/keto", 0 },
  { "a)fi/keto", 0 }, { "e)pani/statai", 0 }, { "katelei=n", 0 },
  { "sune/balon", 0 }, { "cune/balon", 0 }, { "ka/bbale", 0 },
  { "kate/bale", 0 }, { "kate/bale", MORPHEUS_OPTION_QUICK },
  { "xw/ran", 0 }, { "xw/rhn", 0 }, { "xw/rhs", 0 }, { "timh/sw", 0 },
  { "tima/sw", 0 }, { "*)axilleu/s", 0 }, { "*lu=se", 0 },
  { "*lu=se", MORPHEUS_OPTION_STRICT_CASE }, { "ka)gw/", 0 },
  { "ka)gw/", MORPHEUS_OPTION_NO_CRASIS }, { "h)gage", 0 },
  { "h)/gage", 0 }, { "a)gagw/n", 0 }, { "proe/ballon", 0 },
  { "prou)/ballon", 0 }, { "e)pepoi/hto", 0 }, { "poiei=", 0 },
  { "poi/ei", 0 }, { "xyz", 0 }, { "lo/gos", 0 }, { "lo/goio", 0 },
  { "ei)=mi", 0 }, { "ei)mi/", 0 }, { "a)podw/sein", 0 },
  { "a)pe/dwke", 0 }, { "a)pe/dwke", MORPHEUS_OPTION_DIALECT_ATTIC }
};
static const request latin[] = {
  { "amavit", 0 }, { "amavit", MORPHEUS_OPTION_VERBS_ONLY },
  { "adfert", 0 }, { "affert", 0 }, { "redit", 0 }, { "reddit", 0 },
  { "Iniuria", 0 }, { "VIRTVSQVE", 0 }, { "uirtusque", 0 },
  { "coniecit", 0 }, { "conjecit", 0 }, { "exspectat", 0 },
  { "expectat", 0 }, { "conuiuendum", 0 }, { "xyz", 0 },
  { "abstulit", 0 }, { "sustulit", 0 }, { "tulit", 0 }
};

static morpheus_context *
open_context(const char *root, morpheus_language language)
{
  morpheus_config config = {
    MORPHEUS_ABI_VERSION, sizeof config, root, language
  };
  morpheus_context *context = NULL;

  assert(morpheus_open(&config,&context) == MORPHEUS_OK);
  return context;
}

static morpheus_result *
analyze(morpheus_context *context, const request *asked)
{
  morpheus_result *result = NULL;

  assert(morpheus_analyze(context,(const uint8_t *)asked->word,
                          strlen(asked->word),asked->options,&result) ==
         MORPHEUS_OK);
  return result;
}

static void
assert_same(const morpheus_result *left, const morpheus_result *right)
{
  size_t i;

  assert(morpheus_result_count(left) == morpheus_result_count(right));
  for (i = 0; i < morpheus_result_count(left); i++) {
    morpheus_analysis first;
    morpheus_analysis second;

    assert(morpheus_result_get(left,i,&first) == MORPHEUS_OK);
    assert(morpheus_result_get(right,i,&second) == MORPHEUS_OK);
    assert(!memcmp(&first,&second,sizeof first));
  }
}

static void
check(const char *root, morpheus_language language, const request *asked,
      size_t count)
{
  morpheus_result **expected = calloc(count,sizeof *expected);
  morpheus_context *context;
  size_t found = 0;
  size_t round;
  size_t i;

  assert(expected);
  for (i = 0; i < count; i++) {
    context = open_context(root,language);
    expected[i] = analyze(context,asked + i);
    found += morpheus_result_count(expected[i]) != 0;
    morpheus_close(context);
  }
  assert(found + 4 >= count);
  /* Forwards, backwards, then by leaps. */
  context = open_context(root,language);
  for (round = 0; round < ROUNDS; round++)
    for (i = 0; i < count; i++) {
      size_t at = round == 0 ? i : round == 1 ? count - 1 - i
                                              : i * (count - round) % count;
      morpheus_result *result = analyze(context,asked + at);

      assert_same(result,expected[at]);
      morpheus_result_free(result);
    }
  morpheus_close(context);
  for (i = 0; i < count; i++) morpheus_result_free(expected[i]);
  free(expected);
}

/*
 * Even the first reading of a word in a new context may take a preverb from
 * the memory, since a word is read several times: poti-, for pro/s, keeps the
 * dialects of its table there.
 */
static void
check_preverb_dialects(void)
{
  static const request asked = { "potamw=|", 0 };
  morpheus_context *context = open_context(MORPHEUS_TEST_GREEK_STEMLIB,
                                           MORPHEUS_LANGUAGE_GREEK);
  morpheus_result *result = analyze(context,&asked);
  size_t found = 0;
  size_t i;

  for (i = 0; i < morpheus_result_count(result); i++) {
    morpheus_analysis analysis;

    assert(morpheus_result_get(result,i,&analysis) == MORPHEUS_OK);
    if (strcmp(analysis.lemma,"prosama/w")) continue;
    found++;
    assert(analysis.dialect ==
           (MORPHEUS_DIALECT_EPIC | MORPHEUS_DIALECT_DORIC));
  }
  assert(found);
  morpheus_result_free(result);
  morpheus_close(context);
}

int main(void)
{
  check_preverb_dialects();
  check(MORPHEUS_TEST_GREEK_STEMLIB,MORPHEUS_LANGUAGE_GREEK,greek,
        sizeof greek / sizeof *greek);
  check(MORPHEUS_TEST_STEMLIB,MORPHEUS_LANGUAGE_GREEK,greek,
        sizeof greek / sizeof *greek);
  check(MORPHEUS_TEST_STEMLIB,MORPHEUS_LANGUAGE_LATIN,latin,
        sizeof latin / sizeof *latin);
  return 0;
}
