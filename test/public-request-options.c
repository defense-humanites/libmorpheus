// SPDX-License-Identifier: AGPL-3.0-or-later

#include <assert.h>
#include <string.h>

#include <morpheus/morpheus.h>

#include "../src/morphlib/runtime_context_internal.h"

#ifndef MORPHEUS_TEST_STEMLIB
#error MORPHEUS_TEST_STEMLIB is required
#endif

/*
 * A quick search finds the noun, and leaves out every verb, the one without
 * augment too (issue #157). It still gives the verbs of a form that is
 * nothing else. A name (*lu=sos) does not hide the verb that a capitalized
 * word is in lowercase, but a lowercase noun does, capitalized or not.
 */
static void check_quick(morpheus_context *context)
{
  static const struct { const char *word; size_t verbs; size_t others; }
  cases[]={{"li/qou",0,1},{"filw=n",0,1},{"lu/omen",2,0},
           {"*lu=se",1,1},{"*li/qou",0,1}};
  morpheus_result *result=NULL;
  size_t i;
  size_t j;

  for(i=0;i!=sizeof cases/sizeof cases[0];i++) {
    size_t verbs=0;
    size_t count;
    assert(morpheus_analyze(context,(const uint8_t *)cases[i].word,
                            strlen(cases[i].word),MORPHEUS_OPTION_QUICK,
                            &result)==MORPHEUS_OK);
    count=morpheus_result_count(result);
    for(j=0;j!=count;j++) {
      morpheus_analysis analysis={.struct_size=sizeof analysis};
      assert(morpheus_result_get(result,j,&analysis)==MORPHEUS_OK);
      verbs+=analysis.part_of_speech==MORPHEUS_PART_OF_SPEECH_VERB;
    }
    assert(cases[i].verbs ? verbs>=cases[i].verbs : !verbs);
    assert(cases[i].others ? count-verbs>=cases[i].others : count==verbs);
    morpheus_result_free(result);
    result=NULL;
  }
}

int main(void)
{
  static const uint8_t word[]="a)/nqrwpos";
  const morpheus_options scoped=
      MORPHEUS_OPTION_STRICT_CASE|MORPHEUS_OPTION_NO_CRASIS|
      MORPHEUS_OPTION_QUICK|MORPHEUS_OPTION_HQ_DICTIONARY|
      MORPHEUS_OPTION_DIALECT_ATTIC;
  morpheus_config config={
    MORPHEUS_ABI_VERSION,
    sizeof config,
    MORPHEUS_TEST_STEMLIB,
    MORPHEUS_LANGUAGE_GREEK
  };
  morpheus_context *context=NULL;
  morpheus_context *latin_context=NULL;
  morpheus_result *result=NULL;

  assert(morpheus_open(&config,&context)==MORPHEUS_OK);
  assert(!context->analysis_crasis_disabled);
  assert(!context->analysis_quick_enabled);
  assert(!context->dictionary_hq_mode);
  assert(!context->analysis_wanted_dialects_initialized);
  assert(morpheus_analyze(context,word,sizeof word-1,scoped,&result)==
         MORPHEUS_STEMLIB_ERROR);
  assert(!result);
  assert(context->dictionary_hq_availability_checked);
  assert(!context->dictionary_hq_available);
  assert(morpheus_analyze(context,word,sizeof word-1,
                          MORPHEUS_OPTION_HQ_DICTIONARY,&result)==
         MORPHEUS_STEMLIB_ERROR);
  assert(!result);
  assert(!context->files_opened);
  assert(!context->analysis_crasis_disabled);
  assert(!context->analysis_quick_enabled);
  assert(!context->dictionary_hq_mode);
  assert(!context->analysis_wanted_dialects_initialized);

  assert(morpheus_analyze(context,word,sizeof word-1,
                          MORPHEUS_OPTION_STRICT_CASE,&result)==MORPHEUS_OK);
  assert(morpheus_result_count(result)>0);
  morpheus_result_free(result);
  result=NULL;

  check_quick(context);

  assert(morpheus_analyze(context,word,sizeof word-1,UINT64_C(1)<<63,
                          &result)==MORPHEUS_INVALID_ARGUMENT);
  assert(!result);
  assert(morpheus_analyze(
             context,word,sizeof word-1,
             UINT64_C(1)<<(MORPHEUS_OPTION_DIALECT_SHIFT+9u),&result)==
         MORPHEUS_INVALID_ARGUMENT);
  assert(!result);
  config.language=MORPHEUS_LANGUAGE_LATIN;
  assert(morpheus_open(&config,&latin_context)==MORPHEUS_OK);
  assert(morpheus_analyze(latin_context,word,sizeof word-1,
                          MORPHEUS_OPTION_DIALECT_ATTIC,&result)==
         MORPHEUS_INVALID_ARGUMENT);
  assert(!result);
  morpheus_close(latin_context);
  morpheus_close(context);
  return(0);
}
