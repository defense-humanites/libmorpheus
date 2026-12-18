// SPDX-License-Identifier: AGPL-3.0-or-later

/*
 * The analyses do not depend on the locale of the process (issue #159). The
 * locales to try come as arguments. Those the system lacks are left out, and
 * those where its own tolower('I') is 'i': they would prove nothing. Where
 * none is left, public_symbols still checks that the library calls nothing
 * that follows the locale.
 */

#include <assert.h>
#include <ctype.h>
#include <locale.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include <morpheus/morpheus.h>

static const char *const words[]={
  "In", "Inter", "Imperium", "Itaque", "INITIUM", "IVS", "Verbum"
};
enum { WORDS=sizeof words/sizeof words[0] };

static void count_analyses(const char *root, size_t *counts)
{
  morpheus_config config={
    MORPHEUS_ABI_VERSION,sizeof config,root,MORPHEUS_LANGUAGE_LATIN
  };
  morpheus_context *context=NULL;
  morpheus_result *result=NULL;
  size_t i;

  assert(morpheus_open(&config,&context)==MORPHEUS_OK);
  for(i=0;i!=WORDS;i++) {
    assert(morpheus_analyze(context,(const uint8_t *)words[i],
                            strlen(words[i]),0,&result)==MORPHEUS_OK);
    counts[i]=morpheus_result_count(result);
    morpheus_result_free(result);
  }
  morpheus_close(context);
}

int main(int argc, char **argv)
{
  size_t expected[WORDS];
  size_t counts[WORDS];
  int tried=0;
  int locale;
  size_t i;

  assert(argc>2);
  count_analyses(argv[1],expected);
  for(i=0;i!=WORDS;i++) assert(expected[i]);
  for(locale=2;locale!=argc;locale++) {
    if(!setlocale(LC_ALL,argv[locale]) || tolower('I')=='i') continue;
    tried++;
    count_analyses(argv[1],counts);
    for(i=0;i!=WORDS;i++) assert(counts[i]==expected[i]);
  }
  printf("locales tried: %d\n",tried);
  return(tried ? 0 : 77);
}
