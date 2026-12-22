// SPDX-License-Identifier: AGPL-3.0-or-later

/*
 * A Latin word is read in many spellings: a final n as an s, a u as a v, an i
 * as a j, without its enclitic, and each of them again in the same way. The
 * words below took from seconds to minutes each before the search had a limit;
 * the time limit of this test in CMakeLists.txt is what tells.
 */

#include <assert.h>
#include <stdint.h>
#include <string.h>

#include <morpheus/morpheus.h>

#ifndef MORPHEUS_TEST_STEMLIB
#error MORPHEUS_TEST_STEMLIB is required
#endif

static size_t
analyses(morpheus_context *context, const char *word, morpheus_options options,
         const char *lemma)
{
  morpheus_result *result = NULL;
  morpheus_analysis analysis;
  size_t found = 0;
  size_t i;

  assert(morpheus_analyze(context,(const uint8_t *)word,strlen(word),options,
                          &result) == MORPHEUS_OK);
  for (i = 0; i < morpheus_result_count(result); i++) {
    assert(morpheus_result_get(result,i,&analysis) == MORPHEUS_OK);
    if (!strcmp(analysis.lemma,lemma)) found++;
  }
  morpheus_result_free(result);
  return found;
}

int main(void)
{
  static const char *const slow[] = {
    "iuiuiuiuiuiuiuiunnnnnnnnnnnn",
    "iuiuiuiuiuiuiuiuiuiuiuiuiuiunnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn",
    "uiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuiuin",
    "Iuiuiuiuiuiuiuiuiuiuiuiuiuiunnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn",
    "IVIVIVIVIVIVIVIVIVIVNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNQVEQVEQVE",
    "aduniuueiuuuineuniueunueninueiinneueueuniiiiueuuconadiiconn"
  };
  /* Those that need the most spellings, and one read after a slow word. */
  static const struct { const char *word, *lemma; } ordinary[] = {
    { "conuiuendum", "convivo#1" }, { "CVIVSCVMQVE", "quicumque" },
    { "VIRTVSQVE", "virtus" }, { "Iniuria", "injuria" },
    { "uenitne", "venio" }, { "jejunus", "jejunus" }
  };
  morpheus_config config = {
    MORPHEUS_ABI_VERSION, sizeof config, MORPHEUS_TEST_STEMLIB,
    MORPHEUS_LANGUAGE_LATIN
  };
  morpheus_context *context = NULL;
  size_t i;

  assert(morpheus_open(&config,&context) == MORPHEUS_OK);
  for (i = 0; i < sizeof slow / sizeof *slow; i++) {
    analyses(context,slow[i],0,"");
    analyses(context,slow[i],MORPHEUS_OPTION_STRICT_CASE,"");
  }
  for (i = 0; i < sizeof ordinary / sizeof *ordinary; i++) {
    analyses(context,slow[0],0,"");
    assert(analyses(context,ordinary[i].word,0,
                    ordinary[i].lemma));
  }
  morpheus_close(context);
  return 0;
}
