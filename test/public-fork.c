// SPDX-License-Identifier: AGPL-3.0-or-later

/*
 * A context opened before a fork() serves every process it is left to. They
 * share the positions of its open files: none may rely on them (#141).
 */
#define _POSIX_C_SOURCE 200809L

#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

#include <morpheus/morpheus.h>

enum { PROCESSES = 4, ROUNDS = 150 };

static const char *const words[] = {
  "quibus", "eandem", "animus", "rosarum", "amaverunt", "virtutem",
  "dixit", "omnia", "terrae", "bellum", "regibus", "acu",
  "alterum", "auris", "moverunt", "castra"
};
enum { WORDS = sizeof words/sizeof words[0] };

static size_t
analysis_count(morpheus_context *context, const char *word)
{
  morpheus_result *result=NULL;
  size_t count;

  if(morpheus_analyze(context,(const uint8_t *)word,strlen(word),0,&result) !=
     MORPHEUS_OK) return(SIZE_MAX);
  count=morpheus_result_count(result);
  morpheus_result_free(result);
  return(count);
}

int
main(void)
{
  morpheus_config config={
    MORPHEUS_ABI_VERSION, sizeof config, MORPHEUS_TEST_STEMLIB,
    MORPHEUS_LANGUAGE_LATIN
  };
  morpheus_context *context=NULL;
  size_t expected[WORDS];
  pid_t children[PROCESSES];
  int wrong=0;
  size_t i;
  int n;

  assert(morpheus_open(&config,&context) == MORPHEUS_OK);
  for(i=0;i<WORDS;i++) {
    expected[i]=analysis_count(context,words[i]);
    assert(expected[i] && expected[i] != SIZE_MAX);
  }
  for(n=0;n<PROCESSES;n++) {
    children[n]=fork();
    assert(children[n] >= 0);
    if(!children[n]) {
      int round;

      for(round=0;round<ROUNDS;round++)
        for(i=0;i<WORDS;i++) {
          const size_t w=(i*(size_t)(2*n+1)+(size_t)round)%WORDS;

          if(analysis_count(context,words[w]) != expected[w]) _exit(1);
        }
      _exit(0);
    }
  }
  for(n=0;n<PROCESSES;n++) {
    int status;

    assert(waitpid(children[n],&status,0) == children[n]);
    if(!WIFEXITED(status) || WEXITSTATUS(status)) wrong++;
  }
  for(i=0;i<WORDS;i++)
    assert(analysis_count(context,words[i]) == expected[i]);
  morpheus_close(context);
  if(wrong) fprintf(stderr,"%d of %d processes got other analyses\n",
                    wrong,(int)PROCESSES);
  return(wrong != 0);
}
