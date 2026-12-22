// SPDX-License-Identifier: AGPL-3.0-or-later

/*
 * An unaspirated preverb before a rough breathing is Ionic: a)pi/keto. A
 * preverb that another one follows is not unaspirated for the breathing of the
 * verb, which it does not touch: e)pani/statai.
 */

#include <assert.h>
#include <stdint.h>
#include <string.h>

#include <morpheus/morpheus.h>

#ifndef MORPHEUS_TEST_STEMLIB
#error MORPHEUS_TEST_STEMLIB is required
#endif

int main(void)
{
  static const struct {
    const char *word, *lemma;
    uint32_t dialect;
    int unaspirated;
  } readings[] = {
    { "a)pi/keto", "a)fikne/omai", MORPHEUS_DIALECT_IONIC, 1 },
    /* parts that the tables call Attic do not take that away */
    { "katelei=n", "kaqaire/w", MORPHEUS_DIALECT_IONIC, 1 },
    { "e)pai/rei", "e)faire/w", MORPHEUS_DIALECT_IONIC, 1 },
    { "e)pani/statai", "e)pani/sthmi", 0, 0 },
    { "metani/statai", "metani/sthmi", 0, 0 },
    { "e)panafe/rw", "e)panafe/rw", 0, 0 },
    { "e)pufai/nw", "e)pi/-u(fai/nw", MORPHEUS_DIALECT_IONIC, 1 },
    /* u(pe/r and u(po/ have a rough breathing of their own; without the flag
       these forms would have no reading. The label goes by the stem alone */
    { "katupe/rkeitai", "kaqupe/rkeimai", 0, 1 },
    { "a)ntupokri/nesqai", "a)nqupokri/nomai", 0, 1 }
  };
  morpheus_config config = {
    MORPHEUS_ABI_VERSION, sizeof config, MORPHEUS_TEST_STEMLIB,
    MORPHEUS_LANGUAGE_GREEK
  };
  morpheus_context *context = NULL;
  size_t i, j;

  assert(morpheus_open(&config,&context) == MORPHEUS_OK);
  for (i = 0; i < sizeof readings / sizeof *readings; i++) {
    morpheus_result *result = NULL;
    size_t found = 0;

    assert(morpheus_analyze(context,(const uint8_t *)readings[i].word,
                            strlen(readings[i].word),0,&result) ==
           MORPHEUS_OK);
    for (j = 0; j < morpheus_result_count(result); j++) {
      const unsigned flag = MORPHEUS_MORPH_FLAG_UNASPIRATED_PREVERB;
      morpheus_analysis analysis;

      assert(morpheus_result_get(result,j,&analysis) == MORPHEUS_OK);
      /* no reading is of every dialect */
      assert(analysis.dialect != MORPHEUS_DIALECT_KNOWN_MASK);
      if (strcmp(analysis.lemma,readings[i].lemma)) continue;
      found++;
      assert(analysis.dialect == readings[i].dialect);
      assert((analysis.morph_flags[flag/8] >> flag%8 & 1) ==
             readings[i].unaspirated);
    }
    assert(found);
    morpheus_result_free(result);
  }
  morpheus_close(context);
  return 0;
}
