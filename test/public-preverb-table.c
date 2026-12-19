// SPDX-License-Identifier: AGPL-3.0-or-later

/*
 * Analyzes Latin compounds with the preverb table as distributed, then with
 * its lines in another order or given twice, which made the analysis loop
 * forever (issue #162). Then Greek ones with a table whose preverbs were taken
 * apart and put together again without end (issue #181).
 */

#include <assert.h>
#include <stdint.h>
#include <string.h>

#include <morpheus/morpheus.h>

static const char *const words[]={
  "permanserint", "transtulit", "redeunt", "prodest", "nostra"
};
enum { WORDS=sizeof words/sizeof words[0] };

static void count_analyses(const char *root, size_t *counts)
{
  morpheus_config config={
    MORPHEUS_ABI_VERSION,sizeof config,root,MORPHEUS_LANGUAGE_LATIN
  };
  morpheus_context *context=NULL;
  morpheus_result *result=NULL;
  char chain[32];
  size_t length;
  size_t i;

  assert(morpheus_open(&config,&context)==MORPHEUS_OK);
  for(i=0;i!=WORDS;i++) {
    assert(morpheus_analyze(context,(const uint8_t *)words[i],
                            strlen(words[i]),0,&result)==MORPHEUS_OK);
    counts[i]=morpheus_result_count(result);
    morpheus_result_free(result);
  }
  /*
   * More preverbs than the engine has room to name: the word is no compound.
   * Their names were written past their buffer.
   */
  for(length=15;length!=28;length++) {
    memset(chain,'e',length);
    memcpy(chain+length,"fero",5);
    assert(morpheus_analyze(context,(const uint8_t *)chain,strlen(chain),0,
                            &result)==MORPHEUS_OK);
    morpheus_result_free(result);
  }
  morpheus_close(context);
}

/*
 * Compounds whose preverb the table reads as two others, one shorter than the
 * endings a preverb is compared with, and one that took minutes.
 */
static void analyze_greek(const char *root)
{
  static const char *const compounds[]={
    "paradi/dwmi", "para/gw", "sumparadi/dwmi", "a)naba/llw", "kataba/llw",
    "aa)/gw", "nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnle/gw"
  };
  morpheus_config config={
    MORPHEUS_ABI_VERSION,sizeof config,root,MORPHEUS_LANGUAGE_GREEK
  };
  morpheus_context *context=NULL;
  morpheus_result *result=NULL;
  size_t i;

  assert(morpheus_open(&config,&context)==MORPHEUS_OK);
  for(i=0;i!=sizeof compounds/sizeof compounds[0];i++) {
    assert(morpheus_analyze(context,(const uint8_t *)compounds[i],
                            strlen(compounds[i]),0,&result)==MORPHEUS_OK);
    morpheus_result_free(result);
  }
  /* The simple verbs do not need the table. */
  assert(morpheus_analyze(context,(const uint8_t *)"di/dwmi",7,0,&result)==
         MORPHEUS_OK);
  assert(morpheus_result_count(result)==1);
  morpheus_result_free(result);
  morpheus_close(context);
}

int main(int argc, char **argv)
{
  size_t expected[WORDS];
  size_t counts[WORDS];
  size_t i;
  int root;

  assert(argc>3);
  count_analyses(argv[1],expected);
  for(i=0;i!=WORDS;i++) assert(expected[i]);
  analyze_greek(argv[2]);
  for(root=3;root!=argc;root++) {
    count_analyses(argv[root],counts);
    for(i=0;i!=WORDS;i++) assert(counts[i]==expected[i]);
  }
  return(0);
}
