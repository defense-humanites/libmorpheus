// SPDX-License-Identifier: AGPL-3.0-or-later

/*
 * The same analyses whatever the way the stem library is named: by an
 * absolute path, or by a relative one before a change of directory (issue
 * #160), and under a directory whose name has a colon.
 *
 * Usage: test DIRECTORY NAME, the library being DIRECTORY/NAME.
 */

#define _POSIX_C_SOURCE 200809L

#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

#include <morpheus/morpheus.h>

static const char *const words[]={
  "arma", "virumque", "permanserint", "VOLVIT", "redeunt"
};
enum { WORDS=sizeof words/sizeof words[0] };

static morpheus_context *open_latin(const char *path)
{
  morpheus_config config={
    MORPHEUS_ABI_VERSION,sizeof config,path,MORPHEUS_LANGUAGE_LATIN
  };
  morpheus_context *context=NULL;

  assert(morpheus_open(&config,&context)==MORPHEUS_OK);
  return(context);
}

static size_t analysis_count(morpheus_context *context, const char *word)
{
  morpheus_result *result=NULL;
  size_t count;

  assert(morpheus_analyze(context,(const uint8_t *)word,strlen(word),0,
                          &result)==MORPHEUS_OK);
  count=morpheus_result_count(result);
  morpheus_result_free(result);
  return(count);
}

int main(int argc, char **argv)
{
  morpheus_context *absolute;
  morpheus_context *relative;
  morpheus_context *dotted;
  char path[4096];
  size_t i;

  assert(argc==3);
  assert(snprintf(path,sizeof path,"%s/%s",argv[1],argv[2]) <
         (int)sizeof path);
  absolute=open_latin(path);
  assert(snprintf(path,sizeof path,"../%s",argv[2]) < (int)sizeof path);
  assert(!chdir(argv[1]));
  relative=open_latin(argv[2]);
  assert(!chdir(argv[2]));
  dotted=open_latin(path);
  assert(!chdir("/"));
  for(i=0;i!=WORDS;i++) {
    const size_t expected=analysis_count(absolute,words[i]);

    assert(expected);
    assert(analysis_count(relative,words[i])==expected);
    assert(analysis_count(dotted,words[i])==expected);
  }
  morpheus_close(dotted);
  morpheus_close(relative);
  morpheus_close(absolute);
  return(0);
}
