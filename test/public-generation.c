// SPDX-License-Identifier: AGPL-3.0-or-later

#if !defined(_WIN32) && !defined(__EMSCRIPTEN__)
#define HAVE_DESCRIPTOR_LIMIT 1
#if !defined(_DARWIN_C_SOURCE)
#define _XOPEN_SOURCE 700
#endif
#endif

#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include <morpheus/morpheus.h>

#ifdef HAVE_DESCRIPTOR_LIMIT
#include <sys/resource.h>
#include <unistd.h>
#endif

static morpheus_context *open_context(const char *root)
{
  morpheus_config config={
    MORPHEUS_ABI_VERSION,sizeof config,root,MORPHEUS_LANGUAGE_GREEK
  };
  morpheus_context *context=NULL;
  assert(morpheus_open(&config,&context)==MORPHEUS_OK);
  assert(context);
  return(context);
}

static morpheus_generation_options default_options(void)
{
  morpheus_generation_options options={0};
  options.version=MORPHEUS_GENERATION_OPTIONS_VERSION;
  options.struct_size=sizeof options;
  return(options);
}

/*
 * Whether lemma generates surface, and whether any of its surfaces contains
 * fragment.
 */
static void generated_surfaces(morpheus_context *context, const char *lemma,
                               const char *surface, const char *fragment,
                               int *has_surface, int *has_fragment)
{
  morpheus_generation_result *result=NULL;
  morpheus_generation item;
  size_t i;

  *has_surface=0;
  *has_fragment=0;
  assert(morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),NULL,
                           &result)==MORPHEUS_OK);
  for(i=0;i!=morpheus_generation_result_count(result);i++) {
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    if(!strcmp(item.surface,surface)) *has_surface=1;
    if(strstr(item.surface,fragment)) *has_fragment=1;
  }
  assert(morpheus_generation_result_count(result));
  morpheus_generation_result_free(result);
}

#ifdef HAVE_DESCRIPTOR_LIMIT
static size_t generated_count(morpheus_context *context, const char *lemma)
{
  morpheus_generation_result *result=NULL;
  size_t count;

  assert(morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),NULL,
                           &result)==MORPHEUS_OK);
  count=morpheus_generation_result_count(result);
  morpheus_generation_result_free(result);
  return(count);
}
#endif

/*
 * Without a file descriptor, or with a single one, a request gives every
 * form or fails, and the context gives every form again afterwards. first is
 * a lemma to generate before, so that only some of the files are still to
 * be read, or NULL.
 */
static void check_unreadable_files(const char *root, const char *lemma,
                                   const char *first, int descriptors)
{
#ifdef HAVE_DESCRIPTOR_LIMIT
  morpheus_context *reference=open_context(root);
  const size_t expected=generated_count(reference,lemma);
  morpheus_context *context=open_context(root);
  morpheus_generation_result *result=NULL;
  struct rlimit saved;
  struct rlimit limited;
  morpheus_status status;
  int next;

  morpheus_close(reference);
  assert(expected);
  if(first) assert(generated_count(context,first));
  assert(!getrlimit(RLIMIT_NOFILE,&saved));
  next=dup(0);
  if(next < 0) next=dup(1);
  assert(next >= 0);
  close(next);
  limited=saved;
  limited.rlim_cur=(rlim_t)(next+descriptors);
  assert(!setrlimit(RLIMIT_NOFILE,&limited));
  status=morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),NULL,
                           &result);
  assert(!setrlimit(RLIMIT_NOFILE,&saved));
  if(!descriptors) assert(status==MORPHEUS_STEMLIB_ERROR);
  if(status==MORPHEUS_OK)
    assert(morpheus_generation_result_count(result)==expected);
  else
    assert(status==MORPHEUS_STEMLIB_ERROR && !result);
  morpheus_generation_result_free(result);
  assert(generated_count(context,lemma)==expected);
  morpheus_close(context);
#else
  (void)root; (void)lemma; (void)first; (void)descriptors;
#endif
}

/* The size of the file, read into buffer. */
static size_t read_file(const char *path, char *buffer, size_t capacity)
{
  FILE *file=fopen(path,"rb");
  size_t size;

  assert(file);
  size=fread(buffer,1,capacity,file);
  assert(size && size < capacity && !ferror(file));
  fclose(file);
  return(size);
}

static void write_file(const char *path, const char *buffer, size_t size)
{
  FILE *file=fopen(path,"wb");

  assert(file);
  assert(fwrite(buffer,1,size,file)==size);
  assert(!fclose(file));
}

/* A relative path still serves after a change of directory (issue #160). */
static void check_relative_path(const char *root)
{
#ifdef HAVE_DESCRIPTOR_LIMIT
  morpheus_context *reference=open_context(root);
  const size_t expected=generated_count(reference,"a)polu/w");
  morpheus_context *context;
  char previous[4096];

  morpheus_close(reference);
  assert(getcwd(previous,sizeof previous));
  assert(!chdir(root));
  context=open_context(".");
  assert(!chdir("/"));
  assert(generated_count(context,"a)polu/w")==expected);
  morpheus_close(context);
  assert(!chdir(previous));
#else
  (void)root;
#endif
}

/* The data moved while a context is open: the request fails. */
static void check_moved_data(const char *root)
{
  char path[1024];
  char moved[1024];
  morpheus_context *context=open_context(root);
  morpheus_generation_result *result=NULL;
  size_t expected;

  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,NULL,
                           &result)==MORPHEUS_OK);
  morpheus_generation_result_free(result);
  result=NULL;
  assert(snprintf(path,sizeof path,"%s/Greek",root) < (int)sizeof path);
  assert(snprintf(moved,sizeof moved,"%s/Moved",root) < (int)sizeof moved);
  assert(!rename(path,moved));
  assert(morpheus_generate(context,(const uint8_t *)"lu/w",4,NULL,
                           &result)==MORPHEUS_STEMLIB_ERROR);
  assert(!result);
  assert(!rename(moved,path));
  assert(morpheus_generate(context,(const uint8_t *)"lu/w",4,NULL,
                           &result)==MORPHEUS_OK);
  expected=morpheus_generation_result_count(result);
  morpheus_generation_result_free(result);
  morpheus_close(context);

  context=open_context(root);
  assert(morpheus_generate(context,(const uint8_t *)"lu/w",4,NULL,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result)==expected);
  morpheus_generation_result_free(result);
  morpheus_close(context);
}

/*
 * Cuts a data file once the context is open, when only keep bytes are left,
 * then restores it: the request fails, and the next one is complete. root is
 * a copy of the data, which the test may change.
 */
static void check_cut_file(const char *root, const char *name,
                           const char *lemma, size_t keep)
{
  static char content[1 << 20];
  char path[1024];
  morpheus_context *context=open_context(root);
  morpheus_generation_result *result=NULL;
  size_t expected;
  size_t size;

  assert(snprintf(path,sizeof path,"%s/Greek/%s",root,name) <
         (int)sizeof path);
  assert(morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),NULL,
                           &result)==MORPHEUS_OK);
  expected=morpheus_generation_result_count(result);
  assert(expected);
  morpheus_generation_result_free(result);
  morpheus_close(context);

  context=open_context(root);
  size=read_file(path,content,sizeof content);
  assert(keep < size);
  write_file(path,content,keep);
  result=NULL;
  assert(morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),NULL,
                           &result)==MORPHEUS_STEMLIB_ERROR);
  assert(!result);
  write_file(path,content,size);
  assert(morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),NULL,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result)==expected);
  morpheus_generation_result_free(result);
  morpheus_close(context);
}

/*
 * Generates lemma and checks that every record carries canonical as its
 * lemma and is a verb form. Returns the record count, and whether a record
 * has surface (when surface is not NULL).
 */
static size_t generate_compound(morpheus_context *context, const char *lemma,
                                const char *canonical, const char *surface,
                                int *has_surface)
{
  morpheus_generation_result *result=NULL;
  morpheus_generation item;
  size_t count;
  size_t i;

  if(has_surface) *has_surface=0;
  assert(morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),NULL,
                           &result)==MORPHEUS_OK);
  assert(result);
  count=morpheus_generation_result_count(result);
  for(i=0;i!=count;i++) {
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    assert(!strcmp(item.lemma,canonical));
    assert(item.part_of_speech==MORPHEUS_PART_OF_SPEECH_VERB);
    if(surface && !strcmp(item.surface,surface)) *has_surface=1;
  }
  morpheus_generation_result_free(result);
  return(count);
}

static int has_flag(const morpheus_generation *item, unsigned flag)
{
  return(item->morph_flags[flag/8u]>>(flag%8u)&1);
}

/*
 * The dialects of the first record of lemma that has surface, when dialect
 * allows it (0 for any), in *label; returns how many records have it. The
 * request is exhaustive: default_records() makes the ordinary one.
 */
static size_t dialect_records(morpheus_context *context, const char *lemma,
                              const char *surface, morpheus_dialect dialect,
                              morpheus_dialect *label, int *mixed)
{
  morpheus_generation_options options=default_options();
  morpheus_generation_result *result=NULL;
  morpheus_generation item;
  size_t found=0;
  size_t i;

  options.dialect=dialect;
  options.flags=MORPHEUS_GENERATION_EXHAUSTIVE;
  assert(morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),
                           &options,&result)==MORPHEUS_OK);
  for(i=0;i!=morpheus_generation_result_count(result);i++) {
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    if(dialect) assert(!has_flag(&item,MORPHEUS_MORPH_FLAG_MIXED_DIALECTS));
    if(strcmp(item.surface,surface)) continue;
    if(!found++ && label) *label=item.dialect;
    if(mixed) *mixed=has_flag(&item,MORPHEUS_MORPH_FLAG_MIXED_DIALECTS);
  }
  morpheus_generation_result_free(result);
  return(found);
}

/*
 * How many records of lemma have surface without options. None has mixed
 * dialects, which only an exhaustive request returns.
 */
static size_t default_records(morpheus_context *context, const char *lemma,
                              const char *surface)
{
  morpheus_generation_result *result=NULL;
  morpheus_generation item;
  size_t found=0;
  size_t i;

  assert(morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),NULL,
                           &result)==MORPHEUS_OK);
  for(i=0;i!=morpheus_generation_result_count(result);i++) {
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    assert(!has_flag(&item,MORPHEUS_MORPH_FLAG_MIXED_DIALECTS));
    found+=!strcmp(item.surface,surface);
  }
  morpheus_generation_result_free(result);
  return(found);
}

/*
 * Counts the records of lemma that carry flag and tells whether they all
 * begin with prefix and all have the dialect *dialect (when not NULL, *dialect
 * becomes 0 when they differ). Returns the number of records.
 */
static size_t flagged_records(morpheus_context *context, const char *lemma,
                              morpheus_generation_flags request_flags,
                              unsigned int flag, const char *prefix,
                              size_t *flagged, int *all_prefixed,
                              morpheus_dialect *dialect)
{
  morpheus_generation_options options=default_options();
  morpheus_generation_result *result=NULL;
  morpheus_generation item;
  size_t count;
  size_t i;

  *flagged=0;
  *all_prefixed=1;
  options.flags=request_flags;
  assert(morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),
                           &options,&result)==MORPHEUS_OK);
  count=morpheus_generation_result_count(result);
  for(i=0;i!=count;i++) {
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    if(!(item.morph_flags[flag/8u] & (1u<<(flag%8u)))) continue;
    (*flagged)++;
    if(strncmp(item.surface,prefix,strlen(prefix))) *all_prefixed=0;
    if(dialect && item.dialect!=*dialect) *dialect=0;
  }
  morpheus_generation_result_free(result);
  return(count);
}

static void flagged_surfaces(morpheus_context *context, const char *lemma,
                             unsigned int flag, const char *prefix,
                             size_t *flagged, int *all_prefixed)
{
  (void)flagged_records(context,lemma,0,flag,prefix,flagged,all_prefixed,NULL);
}

/*
 * The spellings of a preverb that analysis reads: the elided a)mfi/ before a
 * vowel alone, and, after another preverb, those that the table of raw
 * preverbs has without a breathing (hn for a)na/, not e)par for para/).
 */
static void check_inner_preverbs(morpheus_context *context)
{
  size_t flagged;
  int prefixed;

  assert(default_records(context,"a)mfi/-lu/w","a)mfe/lue"));
  assert(default_records(context,"a)mfi/-lu/w","a)mfie/lue"));
  assert(!default_records(context,"a)mfi/-lu/w","a)/mflue"));
  flagged_surfaces(context,"a)mfi/-lu/w",
                   MORPHEUS_MORPH_FLAG_ELIDED_PREVERB,"a)mfe",&flagged,
                   &prefixed);
  assert(flagged && prefixed);
  assert(default_records(context,"su/n,a)mfi/-lu/w","sunamfe/lue"));

  assert(default_records(context,"paralu/w","e)pare/lue"));
  assert(default_records(context,"su/n-paralu/w","sumpare/lue"));
  assert(default_records(context,"su/n-paralu/w","cumpare/lue"));
  assert(!default_records(context,"su/n-paralu/w","sunepare/lue"));
  assert(default_records(context,"para/-a)nalu/w","parane/lue"));
  assert(default_records(context,"para/-a)nalu/w","parhne/lue"));
  /* After parai, the engine cuts the vowel of the next preverb. */
  assert(default_records(context,"paralu/w","parai/lue"));
  assert(!default_records(context,"para/-a)nalu/w","paraine/lue"));
}

/* Whether surface is generated as a first singular and as a third plural. */
static void homograph_readings(morpheus_context *context, const char *lemma,
                               const char *surface, int *first_singular,
                               int *third_plural)
{
  morpheus_generation_result *result=NULL;
  morpheus_generation item;
  size_t i;

  *first_singular=0;
  *third_plural=0;
  assert(morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),NULL,
                           &result)==MORPHEUS_OK);
  for(i=0;i!=morpheus_generation_result_count(result);i++) {
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    if(strcmp(item.surface,surface)) continue;
    if(item.person==MORPHEUS_PERSON_FIRST &&
       item.number==MORPHEUS_NUMBER_SINGULAR) *first_singular=1;
    if(item.person==MORPHEUS_PERSON_THIRD &&
       item.number==MORPHEUS_NUMBER_PLURAL) *third_plural=1;
  }
  morpheus_generation_result_free(result);
}

int main(int argc, char **argv)
{
  static const uint8_t canonicalized[]="!lo_-+^/gos";
  static const uint8_t embedded_nul[]={'l','o',0,'g','o','s'};
  morpheus_context *context;
  morpheus_generation_result *result=NULL;
  morpheus_generation_options options;
  morpheus_generation item;
  morpheus_truncated_fields truncated=99;
  char long_lemma[64];
  size_t i;
  size_t duals=0;
  size_t duplicates=0;

  assert(argc==5);
  assert(morpheus_generation_size()==sizeof(morpheus_generation));
  context=open_context(argv[1]);
  assert(morpheus_generate(context,canonicalized,sizeof canonicalized-1,NULL,
                           &result)==MORPHEUS_OK);
  assert(result);
  assert(morpheus_generation_result_count(result)==18);
  morpheus_close(context);
  context=NULL;
  for(i=0;i!=18;i++) {
    size_t previous;
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    assert(item.struct_size==sizeof item);
    assert(item.part_of_speech==MORPHEUS_PART_OF_SPEECH_NOUN);
    assert(!strcmp(item.lemma,"lo/gos"));
    if(item.number==MORPHEUS_NUMBER_DUAL) duals++;
    for(previous=0;previous!=i;previous++) {
      morpheus_generation earlier;
      assert(morpheus_generation_result_get(result,previous,&earlier)==
             MORPHEUS_OK);
      if(!strcmp(earlier.surface,item.surface)) {
        duplicates++;
        break;
      }
    }
    assert(morpheus_generation_result_truncated_fields(result,i,&truncated)==
           MORPHEUS_OK);
    assert(!truncated);
  }
  assert(duals==3);
  assert(duplicates);
  assert(morpheus_generation_result_copy(result,0,&item,sizeof item-1)==
         MORPHEUS_BUFFER_TOO_SMALL);
  assert(morpheus_generation_result_get(result,18,&item)==
         MORPHEUS_OUT_OF_RANGE);
  assert(morpheus_generation_result_get(NULL,0,&item)==
         MORPHEUS_INVALID_ARGUMENT);
  assert(morpheus_generation_result_get(result,0,NULL)==
         MORPHEUS_INVALID_ARGUMENT);
  assert(morpheus_generation_result_truncated_fields(result,18,&truncated)==
         MORPHEUS_OUT_OF_RANGE);
  morpheus_generation_result_free(result);
  result=NULL;

  context=open_context(argv[1]);
  options=default_options();
  options.flags=MORPHEUS_GENERATION_EXCLUDE_DUALS;
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,&options,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result)==15);
  morpheus_generation_result_free(result);
  result=NULL;

  options=default_options();
  options.number=MORPHEUS_NUMBER_DUAL;
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,&options,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result)==3);
  morpheus_generation_result_free(result);
  result=NULL;

  /* The endings in -i/w are of Laconia: no form had a region (issue #301). */
  options=default_options();
  options.geographic_region=MORPHEUS_REGION_LACONIA;
  assert(morpheus_generate(context,(const uint8_t *)"lu/w",4,&options,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result)>0);
  assert(morpheus_generation_result_get(result,0,&item)==MORPHEUS_OK);
  assert(item.geographic_region & MORPHEUS_REGION_LACONIA);
  morpheus_generation_result_free(result);
  result=NULL;

  options=default_options();
  options.dialect=MORPHEUS_DIALECT_ATTIC;
  options.result_limit=1;
  assert(morpheus_generate(context,(const uint8_t *)"multiple",8,&options,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result)==1);
  assert(morpheus_generation_result_get(result,0,&item)==MORPHEUS_OK);
  assert(item.dialect==MORPHEUS_DIALECT_ATTIC);
  assert(!strcmp(item.surface,"prw=ton"));
  morpheus_generation_result_free(result);
  result=NULL;

  options.dialect=MORPHEUS_DIALECT_IONIC;
  assert(morpheus_generate(context,(const uint8_t *)"multiple",8,&options,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result)==1);
  assert(morpheus_generation_result_get(result,0,&item)==MORPHEUS_OK);
  assert(item.dialect==MORPHEUS_DIALECT_IONIC);
  assert(!strcmp(item.surface,"deu/teron"));
  morpheus_generation_result_free(result);
  result=NULL;

  options=default_options();
  assert(morpheus_generate(context,(const uint8_t *)"multiple",8,&options,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result)==2);
  morpheus_generation_result_free(result);
  result=NULL;

  options.part_of_speech=MORPHEUS_PART_OF_SPEECH_VERB;
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,&options,
                           &result)==MORPHEUS_OK);
  assert(result && !morpheus_generation_result_count(result));
  morpheus_generation_result_free(result);
  result=NULL;

  options=default_options();
  options.result_limit=17;
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,&options,
                           &result)==MORPHEUS_RESULT_LIMIT_EXCEEDED);
  assert(!result);
  assert(!strcmp(morpheus_status_message(MORPHEUS_RESULT_LIMIT_EXCEEDED),
                 "generation result limit exceeded"));
  assert(morpheus_generate(context,(const uint8_t *)"missing",7,NULL,
                           &result)==MORPHEUS_OK);
  assert(result && !morpheus_generation_result_count(result));
  assert(!morpheus_generation_result_skipped_records(result));
  morpheus_generation_result_free(result);
  result=NULL;
  assert(!morpheus_generation_result_skipped_records(NULL));

  /* A record the engine cannot generate is skipped and counted. */
  assert(morpheus_generate(context,(const uint8_t *)"partial",7,NULL,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result)==18);
  assert(morpheus_generation_result_skipped_records(result)==1);
  morpheus_generation_result_free(result);
  result=NULL;
  options=default_options();
  options.number=MORPHEUS_NUMBER_DUAL;
  assert(morpheus_generate(context,(const uint8_t *)"partial",7,&options,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result)==3);
  assert(morpheus_generation_result_skipped_records(result)==1);
  morpheus_generation_result_free(result);
  result=NULL;
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,NULL,
                           &result)==MORPHEUS_OK);
  assert(!morpheus_generation_result_skipped_records(result));
  morpheus_generation_result_free(result);
  result=NULL;

  /*
   * Stem flags reach the record as they reach an analysis: h(duter is an
   * irregular comparative stem, so its forms are comparatives.
   */
  assert(morpheus_generate(context,(const uint8_t *)"h(du/s",6,NULL,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result));
  for(i=0;i!=morpheus_generation_result_count(result);i++) {
    const unsigned flag=MORPHEUS_MORPH_FLAG_IRREGULAR_COMPARATIVE;
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    assert(item.degree==MORPHEUS_DEGREE_COMPARATIVE);
    assert(item.morph_flags[flag/8u] & (1u<<(flag%8u)));
  }
  {
    size_t all=morpheus_generation_result_count(result);
    morpheus_generation_result_free(result);
    result=NULL;
    options=default_options();
    options.degree=MORPHEUS_DEGREE_COMPARATIVE;
    assert(morpheus_generate(context,(const uint8_t *)"h(du/s",6,&options,
                             &result)==MORPHEUS_OK);
    assert(morpheus_generation_result_count(result)==all);
  }
  morpheus_generation_result_free(result);
  result=NULL;

  /*
   * A form has the dialects that its preverb, augment, stem and ending all
   * allow. After r, an ending in -h is Ionic and epic, not Attic (xw/rhn,
   * as analysis reads it). A form whose parts share no dialect has all those
   * that they name, as in analysis: the Doric stem a(_duter with the Ionic
   * and epic -hn. It belongs to none of them, and a request for one leaves
   * it out.
   */
  {
    size_t eta=0;
    morpheus_dialect label=0;
    int is_mixed=0;
    const morpheus_dialect mixed=MORPHEUS_DIALECT_DORIC|
                                 MORPHEUS_DIALECT_IONIC|MORPHEUS_DIALECT_EPIC;

    assert(morpheus_generate(context,(const uint8_t *)"xw/ra",5,NULL,
                             &result)==MORPHEUS_OK);
    for(i=0;i!=morpheus_generation_result_count(result);i++) {
      assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
      if(strcmp(item.surface,"xw/rhn") && strcmp(item.surface,"xw/rhs") &&
         strcmp(item.surface,"xw/rh|")) continue;
      assert(item.dialect==(MORPHEUS_DIALECT_IONIC|MORPHEUS_DIALECT_EPIC));
      eta++;
    }
    assert(eta==3);
    morpheus_generation_result_free(result);
    result=NULL;
    assert(dialect_records(context,"h(du/s","a(_dute/rhn",0,&label,
                           &is_mixed));
    assert(label==mixed && is_mixed);
    assert(!default_records(context,"h(du/s","a(_dute/rhn"));
    assert(default_records(context,"h(du/s","a(_dute/ra_n")==1);
    assert(!dialect_records(context,"h(du/s","a(_dute/rhn",
                            MORPHEUS_DIALECT_IONIC,NULL,NULL));
    assert(dialect_records(context,"h(du/s","a(_dute/ra_n",
                           MORPHEUS_DIALECT_DORIC,&label,NULL)==1);
    assert(label==MORPHEUS_DIALECT_DORIC);
    /*
     * A record that forces its ending states the form's dialects: the
     * Aeolic stem takes the ending the table calls epic.
     */
    assert(morpheus_generate(context,(const uint8_t *)"eu)tri/aina",11,NULL,
                             &result)==MORPHEUS_OK);
    assert(morpheus_generation_result_count(result)==1);
    assert(morpheus_generation_result_get(result,0,&item)==MORPHEUS_OK);
    assert(!strcmp(item.surface,"eu)tri/aina"));
    assert(item.dialect==(MORPHEUS_DIALECT_AEOLIC|MORPHEUS_DIALECT_EPIC));
    morpheus_generation_result_free(result);
    result=NULL;
  }

  /*
   * Analysis reads an indicative without its augment as Homeric or Ionic,
   * and generation returns these forms too: lu/on is an imperfect as well
   * as a participle, a)po/luon an imperfect of the compound. Their readings
   * are indicative and their dialects Ionic or epic. Those whose parts name
   * others only have their labels, as in analysis, but a request for Attic
   * leaves them all out. When no part names a dialect, the form is Homeric
   * and Ionic.
   */
  {
    const unsigned flag=MORPHEUS_MORPH_FLAG_UNAUGMENTED;
    int first_singular=0;
    int third_plural=0;
    int participle=0;
    size_t unaugmented=0;

    assert(morpheus_generate(context,(const uint8_t *)"lu/w",4,NULL,
                             &result)==MORPHEUS_OK);
    for(i=0;i!=morpheus_generation_result_count(result);i++) {
      assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
      if(item.morph_flags[flag/8u] & (1u<<(flag%8u))) {
        unaugmented++;
        assert(item.mood==MORPHEUS_MOOD_INDICATIVE);
        assert(item.dialect);
      }
      if(strcmp(item.surface,"lu/on")) continue;
      if(item.mood==MORPHEUS_MOOD_PARTICIPLE) participle=1;
      if(item.tense==MORPHEUS_TENSE_IMPERFECT) {
        assert(item.dialect==
               (MORPHEUS_DIALECT_HOMERIC|MORPHEUS_DIALECT_IONIC));
        if(item.person==MORPHEUS_PERSON_FIRST) first_singular=1;
        if(item.person==MORPHEUS_PERSON_THIRD) third_plural=1;
      }
    }
    assert(unaugmented && participle && first_singular && third_plural);
    morpheus_generation_result_free(result);
    result=NULL;
    /*
     * Analysis reads the verbal adjective in -to/s as a lemma of its own
     * (paideuto/s), never as a form of the verb, so paideut os_on reg_conj
     * adds nothing to paideu/w. The verbal adjective in -te/os (paideut
     * verb_adj2) is the verb's, and the adjective a)bol os_on of a)/bolos
     * keeps its forms.
     */
    {
      size_t in_teos=0;
      size_t verb_forms=0;

      assert(morpheus_generate(context,(const uint8_t *)"paideu/w",8,NULL,
                               &result)==MORPHEUS_OK);
      for(i=0;i!=morpheus_generation_result_count(result);i++) {
        assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
        /* Nor do the noun and the adjective of its derivation. */
        if(item.part_of_speech!=MORPHEUS_PART_OF_SPEECH_ADJECTIVE) {
          assert(item.part_of_speech==MORPHEUS_PART_OF_SPEECH_VERB);
          verb_forms++;
          continue;
        }
        assert(!strncmp(item.surface,"paideute",8));
        in_teos++;
      }
      assert(in_teos && verb_forms);
      morpheus_generation_result_free(result);
      result=NULL;
    }
    /* A noun that no derivation gives keeps its forms beside a verb's. */
    assert(default_records(context,"homonym","lo/gos"));
    assert(default_records(context,"homonym","lu/ei"));
    assert(!default_records(context,"homonym","lo/gtos"));
    check_inner_preverbs(context);
    assert(morpheus_generate(context,(const uint8_t *)"a)/bolos",8,NULL,
                             &result)==MORPHEUS_OK);
    assert(morpheus_generation_result_count(result));
    assert(morpheus_generation_result_get(result,0,&item)==MORPHEUS_OK);
    assert(item.part_of_speech==MORPHEUS_PART_OF_SPEECH_ADJECTIVE);
    morpheus_generation_result_free(result);
    result=NULL;
    {
      size_t flagged;
      int prefixed;

      /* The preverb comes first, without an augment (not a)pe/luon). */
      (void)flagged_records(context,"a)polu/w",
                            MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS,flag,
                            "a)po",&flagged,&prefixed,NULL);
      assert(flagged && prefixed);
    }
    /*
     * lelhk ... plup ind act attic end:h is Attic, and an unaugmented form
     * Ionic or epic: analysis reads lelh/kh all the same, as Attic, and a
     * request for Attic has the augmented e)lelh/kh alone.
     */
    {
      morpheus_dialect label=0;

      assert(dialect_records(context,"lanqa/nw","e)lelh/kh",
                             MORPHEUS_DIALECT_ATTIC,NULL,NULL));
      assert(dialect_records(context,"lanqa/nw","lelh/kh",0,&label,NULL));
      assert(label==MORPHEUS_DIALECT_ATTIC);
      assert(!default_records(context,"lanqa/nw","lelh/kh"));
      assert(!dialect_records(context,"lanqa/nw","lelh/kh",
                              MORPHEUS_DIALECT_ATTIC,NULL,NULL));
    }
    /*
     * The unaugmented forms of a preverb variant come last (ka/lluon,
     * apocope and unaugmented), and MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS
     * leaves them out with the other variants.
     */
    {
      const unsigned apocope=MORPHEUS_MORPH_FLAG_APOCOPE;
      morpheus_generation_options options=default_options();
      size_t both=0;
      size_t plain=0;
      int kalluon=0;

      assert(morpheus_generate(context,(const uint8_t *)"katalu/w",8,NULL,
                               &result)==MORPHEUS_OK);
      for(i=0;i!=morpheus_generation_result_count(result);i++) {
        assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
        if(!(item.morph_flags[flag/8u] & (1u<<(flag%8u))) ||
           !(item.morph_flags[apocope/8u] & (1u<<(apocope%8u))))
          continue;
        both++;
        assert(item.mood==MORPHEUS_MOOD_INDICATIVE);
        if(!strcmp(item.surface,"ka/lluon") &&
           item.tense==MORPHEUS_TENSE_IMPERFECT) kalluon=1;
      }
      assert(both && kalluon);
      morpheus_generation_result_free(result);
      result=NULL;
      options.flags=MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS;
      assert(morpheus_generate(context,(const uint8_t *)"katalu/w",8,&options,
                               &result)==MORPHEUS_OK);
      for(i=0;i!=morpheus_generation_result_count(result);i++) {
        assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
        assert(!(item.morph_flags[apocope/8u] & (1u<<(apocope%8u))));
        if(item.morph_flags[flag/8u] & (1u<<(flag%8u))) plain++;
      }
      assert(plain);
      morpheus_generation_result_free(result);
      result=NULL;
    }
  }

  /* The stem-boundary hyphen of a)nqr-wp does not reach the surfaces. */
  assert(morpheus_generate(context,(const uint8_t *)"a)/nqrwpos",10,NULL,
                           &result)==MORPHEUS_OK);
  assert(morpheus_generation_result_count(result)==18);
  {
    int saw_nominative=0;
    for(i=0;i!=18;i++) {
      assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
      assert(!strchr(item.surface,'-'));
      if(!strcmp(item.surface,"a)/nqrwpos")) saw_nominative=1;
    }
    assert(saw_nominative);
  }
  morpheus_generation_result_free(result);
  result=NULL;

  /*
   * Compounds are composed from the simple verb's records, under the names
   * analysis reports: the listed compound (a)po/-lu/w is listed as
   * a)polu/w), a hyphenated name when the list has none (a)mfi/-lu/w,
   * canonically a)mfi/lu/w), and stems that occur only in compounds
   * (-dhme/w), which the simple lemma never generates.
   */
  {
    size_t simple;
    size_t listed;

    assert(morpheus_generate(context,(const uint8_t *)"lu/w",4,NULL,
                             &result)==MORPHEUS_OK);
    simple=morpheus_generation_result_count(result);
    assert(simple);
    morpheus_generation_result_free(result);
    result=NULL;
    int found;

    listed=generate_compound(context,"a)polu/w","a)polu/w","a)polu/w",&found);
    assert(listed>=simple && found);
    assert(generate_compound(context,"a)mfi/-lu/w","a)mfi/lu/w","a)mfilu/w",
                             &found)>=simple && found);
    assert(generate_compound(context,"a)po/-lu/w","a)polu/w",NULL,NULL)==0);
    assert(generate_compound(context,"e)pidhme/w","e)pidhme/w",NULL,NULL));
    assert(generate_compound(context,"dhme/w","dhme/w",NULL,NULL)==0);
    assert(generate_compound(context,"-dhme/w","dhme/w",NULL,NULL)==0);
  }

  /*
   * The variants of a single preverb that analysis accepts come with their
   * flags, each spelled as the preverb table spells it: apocope (a)l-lu/w,
   * ka/l-lu), ἐς for εἰς, ξυν- for συν-, ἐνι- for ἐν-, and the unaspirated
   * preverb before a rough breathing (kati/zw).
   */
  {
    size_t flagged;
    int prefixed;

    flagged_surfaces(context,"a)nalu/w",MORPHEUS_MORPH_FLAG_APOCOPE,"a)",
                     &flagged,&prefixed);
    assert(flagged && prefixed);
    flagged_surfaces(context,"katalu/w",MORPHEUS_MORPH_FLAG_APOCOPE,"ka",
                     &flagged,&prefixed);
    assert(flagged && prefixed);
    flagged_surfaces(context,"ei)se/xw",MORPHEUS_MORPH_FLAG_SHORT_EIS,"e)",
                     &flagged,&prefixed);
    assert(flagged && prefixed);
    flagged_surfaces(context,"sullu/w",MORPHEUS_MORPH_FLAG_SIGMA_TO_CI,"cu",
                     &flagged,&prefixed);
    assert(flagged && prefixed);
    flagged_surfaces(context,"kaqi/zw",MORPHEUS_MORPH_FLAG_UNASPIRATED_PREVERB,
                     "ka",&flagged,&prefixed);
    assert(flagged && prefixed);
    /*
     * Analysis finds others by the sounds that meet, whatever the verb: a)po/
     * cut before any consonant (a)p-lu/w), and a consonant doubled after the
     * preverb (a)pol-lu/w). Only an exhaustive request returns them. An -i is
     * never cut.
     */
    flagged_surfaces(context,"a)polu/w",MORPHEUS_MORPH_FLAG_APOCOPE,"a)",
                     &flagged,&prefixed);
    assert(!flagged);
    flagged_surfaces(context,"a)polu/w",MORPHEUS_MORPH_FLAG_DOUBLED_CONSONANT,
                     "a)po",&flagged,&prefixed);
    assert(!flagged);
    flagged_records(context,"a)polu/w",MORPHEUS_GENERATION_EXHAUSTIVE,
                    MORPHEUS_MORPH_FLAG_APOCOPE,"a)",&flagged,&prefixed,NULL);
    assert(flagged && prefixed);
    flagged_records(context,"a)polu/w",MORPHEUS_GENERATION_EXHAUSTIVE,
                    MORPHEUS_MORPH_FLAG_DOUBLED_CONSONANT,"a)po",&flagged,
                    &prefixed,NULL);
    assert(flagged && prefixed);
    flagged_records(context,"a)polu/w",
                    MORPHEUS_GENERATION_EXHAUSTIVE|
                        MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS,
                    MORPHEUS_MORPH_FLAG_DOUBLED_CONSONANT,"a)po",&flagged,
                    &prefixed,NULL);
    assert(!flagged);
    /* Of several preverbs, the first has its variant too: cundialu/w. */
    flagged_surfaces(context,"sundialu/w",MORPHEUS_MORPH_FLAG_SIGMA_TO_CI,
                     "cu",&flagged,&prefixed);
    assert(flagged && prefixed);
    flagged_surfaces(context,"e)pidhme/w",MORPHEUS_MORPH_FLAG_APOCOPE,"",
                     &flagged,&prefixed);
    assert(!flagged);
  }

  /*
   * A name without a number stands for all its homographs, each form under its
   * own lemma, whether a lemma has the bare name (o(do/s) or not (ce/nos). A
   * name with a number is that homograph alone.
   */
  {
    const struct { const char *asked, *surface; size_t count; } homographs[] = {
      { "o(do/s", "proodou=", 1 }, { "o(do/s", "o(do/n", 2 },
      { "o(do/s1", "proodou=", 0 }, { "o(do/s1", "o(do/n", 1 },
      { "o(do/s2", "o(do/n", 1 }, { "o(do/s3", "o(do/n", 0 },
      { "ce/nos", "ce/non", 1 }, { "ce/nos2", "ce/non", 1 },
      { "ce/nos1", "ce/non", 0 }
    };
    size_t entry;

    for(entry=0;entry != sizeof homographs/sizeof *homographs;entry++)
      assert(default_records(context,homographs[entry].asked,
                             homographs[entry].surface)==
             homographs[entry].count);
    assert(morpheus_generate(context,(const uint8_t *)"o(do/s",6,NULL,
                             &result)==MORPHEUS_OK);
    for(i=0;i!=morpheus_generation_result_count(result);i++) {
      assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
      assert(!strcmp(item.lemma,strcmp(item.surface,"proodou=")
                                    ? strchr(item.lemma,'1') ? "o(do/s1"
                                                             : "o(do/s2"
                                    : "o(do/s"));
    }
    morpheus_generation_result_free(result);
  }

  /*
   * Two more spellings come with the variants: Attic prou)- for proe-, and
   * cu- in the nominals of su/n as in its verbs. Not cu- in a word that has no
   * su/n (su=kon). The rule of derivation that the table gives for other verbs
   * (nomi/cw, after the velars of sthri/zw) is left to an exhaustive request.
   */
  {
    size_t flagged;
    int prefixed;

    assert(default_records(context,"pro/-lu/w","prou)/luon")==2);
    assert(default_records(context,"pro/-lu/w","proe/luon")==2);
    assert(default_records(context,"su/mmaxos","cu/mmaxos"));
    flagged_surfaces(context,"su/mmaxos",MORPHEUS_MORPH_FLAG_SIGMA_TO_CI,"cu",
                     &flagged,&prefixed);
    assert(flagged && prefixed);
    flagged_records(context,"su/mmaxos",
                    MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS,
                    MORPHEUS_MORPH_FLAG_SIGMA_TO_CI,"cu",&flagged,&prefixed,
                    NULL);
    assert(!flagged);
    assert(default_records(context,"su=kon","su=kon"));
    assert(!default_records(context,"su=kon","cu=kon"));
    assert(default_records(context,"nomi/zw","nomi/sw"));
    assert(!default_records(context,"nomi/zw","nomi/cw"));
    assert(dialect_records(context,"nomi/zw","nomi/cw",0,NULL,NULL));
  }

  /*
   * A variant keeps every reading of a surface: cune/luon, like sune/luon,
   * is a first singular and a third plural. Analysis reads the unaspirated
   * preverb as Ionic, and so does generation.
   * MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS leaves the variants out.
   */
  {
    size_t flagged;
    size_t all;
    size_t plain;
    int prefixed;
    int first_singular;
    int third_plural;
    morpheus_dialect dialect=MORPHEUS_DIALECT_IONIC;

    homograph_readings(context,"sullu/w","sune/luon",&first_singular,
                       &third_plural);
    assert(first_singular && third_plural);
    homograph_readings(context,"sullu/w","cune/luon",&first_singular,
                       &third_plural);
    assert(first_singular && third_plural);
    assert(dialect_records(context,"kaqi/zw","kati/zw",0,&dialect,NULL));
    assert(dialect==MORPHEUS_DIALECT_IONIC);
    flagged_records(context,"kaqi/zw",0,
                    MORPHEUS_MORPH_FLAG_UNASPIRATED_PREVERB,"ka",&flagged,
                    &prefixed,NULL);
    assert(flagged && prefixed);
    /*
     * e(ry reg_fut doric end:w= forces its ending, so its forms keep the
     * union of their parts' dialects. With an unaspirated preverb, the Doric
     * future is called Ionic, as in analysis, and a request for a dialect,
     * Doric or Ionic, leaves it out.
     */
    assert(dialect_records(context,"a)fe/rpw","a)peryw=",0,&dialect,NULL));
    assert(dialect==MORPHEUS_DIALECT_IONIC);
    assert(!dialect_records(context,"a)fe/rpw","a)peryw=",
                            MORPHEUS_DIALECT_DORIC,NULL,NULL));
    assert(!dialect_records(context,"a)fe/rpw","a)peryw=",
                            MORPHEUS_DIALECT_IONIC,NULL,NULL));
    all=flagged_records(context,"katalu/w",0,MORPHEUS_MORPH_FLAG_APOCOPE,
                        "ka",&flagged,&prefixed,NULL);
    assert(flagged);
    plain=flagged_records(context,"katalu/w",
                          MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS,
                          MORPHEUS_MORPH_FLAG_APOCOPE,"ka",&flagged,
                          &prefixed,NULL);
    assert(!flagged && plain && plain<all);
    flagged_records(context,"kaqi/zw",
                    MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS,
                    MORPHEUS_MORPH_FLAG_UNASPIRATED_PREVERB,"ka",&flagged,
                    &prefixed,NULL);
    assert(!flagged);
  }

  /*
   * A comma joins a record's keys as a space does, as the analysis index
   * reads them: xalk os_ou suff_acc,masc is suffix-accented (xalko/s, not
   * xa/lkos), and ui( irreg_decl3 masc os_ou,suff_acc,masc an os_ou stem.
   */
  {
    int has_surface;
    int has_recessive;

    generated_surfaces(context,"xalko/s","xalko/s","xa/lk",&has_surface,
                       &has_recessive);
    assert(has_surface && !has_recessive);
    generated_surfaces(context,"ui(o/s","ui(o/n","ui(o/n",&has_surface,
                       &has_recessive);
    assert(has_surface);
  }

  /*
   * An irregular form that can take a movable nu comes with it too, as the
   * analysis index holds it: a)ndra/sin beside a)ndra/si. A form the data
   * spell out with its nu (a)ndrsi/n) comes once.
   */
  {
    const unsigned flag=MORPHEUS_MORPH_FLAG_NU_MOVABLE;
    size_t with_nu=0;
    size_t spelled=0;

    assert(morpheus_generate(context,(const uint8_t *)"a)nh/r",6,NULL,
                             &result)==MORPHEUS_OK);
    for(i=0;i!=morpheus_generation_result_count(result);i++) {
      assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
      if(!strcmp(item.surface,"a)ndra/sin")) {
        assert(item.morph_flags[flag/8u] & (1u<<(flag%8u)));
        assert(item.grammatical_case==MORPHEUS_CASE_DATIVE &&
               item.number==MORPHEUS_NUMBER_PLURAL);
        with_nu++;
      }
      if(!strcmp(item.surface,"a)ndrsi/n")) spelled++;
    }
    assert(with_nu==1 && spelled==1);
    morpheus_generation_result_free(result);
    result=NULL;
  }

  /*
   * The movable nu of a third person in -e, on the simple verb and on a
   * compound of it (h)/i+en, a)nh/i+en), and the dialects that a record
   * names after a comma (epic,ionic) on both forms.
   */
  {
    const unsigned flag=MORPHEUS_MORPH_FLAG_NU_MOVABLE;
    const char *lemmas[2]={"ei)=mi","a)/neimi"};
    const char *bare[2]={"h)/i+e","a)nh/i+e"};
    const char *with_nu[2]={"h)/i+en","a)nh/i+en"};
    size_t lemma;

    for(lemma=0;lemma!=2;lemma++) {
      size_t found_bare=0;
      size_t found_nu=0;

      assert(morpheus_generate(context,(const uint8_t *)lemmas[lemma],
                               strlen(lemmas[lemma]),NULL,&result)==
             MORPHEUS_OK);
      for(i=0;i!=morpheus_generation_result_count(result);i++) {
        assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
        assert(item.dialect==(MORPHEUS_DIALECT_IONIC|MORPHEUS_DIALECT_EPIC));
        if(!strcmp(item.surface,bare[lemma])) {
          assert(!(item.morph_flags[flag/8u] & (1u<<(flag%8u))));
          found_bare++;
        }
        if(!strcmp(item.surface,with_nu[lemma])) {
          assert(item.morph_flags[flag/8u] & (1u<<(flag%8u)));
          assert(item.person==MORPHEUS_PERSON_THIRD &&
                 item.number==MORPHEUS_NUMBER_SINGULAR);
          found_nu++;
        }
      }
      assert(found_bare==1 && found_nu==1);
      morpheus_generation_result_free(result);
      result=NULL;
    }
  }

  /*
   * A comma joins a record's own preverb to its other keys too: the
   * aor2,pb:e)pi/ stem filed under au)re/w belongs to the compound that
   * analysis names after e)pi/, and the simple verb, left with no record,
   * returns nothing.
   */
  {
    assert(morpheus_generate(context,(const uint8_t *)"au)re/w",7,NULL,
                             &result)==MORPHEUS_OK);
    assert(morpheus_generation_result_count(result)==0);
    morpheus_generation_result_free(result);
    result=NULL;
  }

  /*
   * Analysis reads a clitic with any accent as it reads it without.
   * Generation returns those that the clitic itself takes: a proclitic accented as the
   * analysis index accents it (o(/, oi(/), an enclitic with an acute on its
   * ultima (tino/s, tisi/, tisi/n with its movable nu), a genitive or dative
   * of two syllables also with a circumflex (tinw=n), and e)sti(n) also as
   * e)/sti(n). ti/nos and tou=, which are the interrogative and the article,
   * are no forms of tis, though analysis reads them so. The accented form keeps the reading and the clitic's
   * flag. An enclitic whose record writes an accent takes that one (a)/tta,
   * not a)tta/), and the acute goes before a diaeresis (tinoii/+n). A verb
   * takes it only in an indicative of one or two syllables: the infinitive
   * e)men and the trisyllabic e)a_si, marked enclitic, stay unaccented. An
   * elided form (sf') and a compound (a)/peimi) take no accent of this
   * pass.
   */
  {
    static const struct {
      const char *lemma;
      const char *surface;
      unsigned flag;
    } accented[] = {
      { "o(", "o(/", MORPHEUS_MORPH_FLAG_PROCLITIC },
      { "o(", "oi(/", MORPHEUS_MORPH_FLAG_PROCLITIC },
      { "o(", "o(", MORPHEUS_MORPH_FLAG_PROCLITIC },
      { "tis", "tino/s", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "tis", "tinos", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "tis", "tisi/", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "tis", "tisi/n", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "ei)=nai", "e)sti/", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "ei)=nai", "e)sti/n", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "ei)=nai", "e)/sti", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "ei)=nai", "e)/stin", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "ei)=nai", "ei)si/n", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "tis", "tinw/n", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "tis", "tinw=n", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "tis", "a)/tta", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "tis", "tinoii/+n", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "ei)=nai", "e)a_si", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "ei)=nai", "e)men", MORPHEUS_MORPH_FLAG_ENCLITIC },
      { "ei)mi/", "ei)mi/", MORPHEUS_MORPH_FLAG_ENCLITIC }
    };
    static const struct {
      const char *lemma;
      const char *surface;
    } absent[] = {
      { "tis", "a)tta/" },
      { "tis", "ti/nos" },
      { "tis", "tino=s" },
      { "tis", "tou=" },
      { "tis", "tw=|" },
      { "o(", "oi(=" },
      { "ei)=nai", "e)a_si/" },
      { "ei)=nai", "e)a_si/n" },
      { "ei)=nai", "e)me/n" }
    };
    static const char *const unchanged[] = { "sfei=s", "a)/peimi1" };
    size_t entry;

    for(entry=0;entry!=sizeof accented/sizeof accented[0];entry++) {
      const unsigned flag=accented[entry].flag;
      size_t found=0;

      assert(morpheus_generate(context,
                               (const uint8_t *)accented[entry].lemma,
                               strlen(accented[entry].lemma),NULL,
                               &result)==MORPHEUS_OK);
      for(i=0;i!=morpheus_generation_result_count(result);i++) {
        assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
        if(strcmp(item.surface,accented[entry].surface)) continue;
        assert(item.morph_flags[flag/8u] & (1u<<(flag%8u)));
        if(!strncmp(item.surface,"e)st",4) ||
           !strncmp(item.surface,"e)/st",5))
          assert(item.person==MORPHEUS_PERSON_THIRD &&
                 item.number==MORPHEUS_NUMBER_SINGULAR &&
                 item.tense==MORPHEUS_TENSE_PRESENT);
        found++;
      }
      assert(found==1);
      morpheus_generation_result_free(result);
      result=NULL;
    }
    for(entry=0;entry!=sizeof absent/sizeof absent[0];entry++) {
      assert(morpheus_generate(context,(const uint8_t *)absent[entry].lemma,
                               strlen(absent[entry].lemma),NULL,&result)==
             MORPHEUS_OK);
      for(i=0;i!=morpheus_generation_result_count(result);i++) {
        assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
        assert(strcmp(item.surface,absent[entry].surface));
      }
      morpheus_generation_result_free(result);
      result=NULL;
    }
    for(entry=0;entry!=sizeof unchanged/sizeof unchanged[0];entry++) {
      assert(morpheus_generate(context,(const uint8_t *)unchanged[entry],
                               strlen(unchanged[entry]),NULL,&result)==
             MORPHEUS_OK);
      assert(morpheus_generation_result_count(result)==1);
      assert(morpheus_generation_result_get(result,0,&item)==MORPHEUS_OK);
      assert(!strcmp(item.surface,entry ? "a)/peimi" : "sf'"));
      morpheus_generation_result_free(result);
      result=NULL;
    }
  }

  /*
   * pro and peri do not elide before a vowel; the engine marks the hiatus
   * with '+', which surfaces keep only as the diaeresis of an iota or
   * upsilon that would otherwise form a diphthong: proe/xw, perie/xw, but
   * proi/+sxw (προΐσχω).
   */
  {
    int has_surface;
    int has_mark;

    generated_surfaces(context,"proe/xw","proe/xw","pro+",&has_surface,
                       &has_mark);
    assert(has_surface && !has_mark);
    generated_surfaces(context,"perie/xw","perie/xw","peri+",&has_surface,
                       &has_mark);
    assert(has_surface && !has_mark);
    generated_surfaces(context,"proi/sxw","proi/+sxw","pro+",&has_surface,
                       &has_mark);
    assert(has_surface && !has_mark);
  }

  assert(morpheus_generate(context,NULL,0,NULL,&result)==
         MORPHEUS_INVALID_ARGUMENT);
  assert(morpheus_generate(context,embedded_nul,sizeof embedded_nul,NULL,
                           &result)==MORPHEUS_INVALID_ARGUMENT);
  assert(morpheus_generate(context,(const uint8_t *)"",0,NULL,&result)==
         MORPHEUS_INVALID_ARGUMENT);
  options=default_options();
  options.version++;
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,&options,
                           &result)==MORPHEUS_ABI_MISMATCH);
  options=default_options();
  options.struct_size--;
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,&options,
                           &result)==MORPHEUS_ABI_MISMATCH);
  options=default_options();
  options.voice=UINT32_C(8);
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,&options,
                           &result)==MORPHEUS_INVALID_ARGUMENT);
  options=default_options();
  options.dialect=UINT32_C(1)<<31;
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,&options,
                           &result)==MORPHEUS_INVALID_ARGUMENT);
  options=default_options();
  options.flags=MORPHEUS_GENERATION_EXHAUSTIVE<<1;
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,&options,
                           &result)==MORPHEUS_INVALID_ARGUMENT);
  /* Every paradigm fits the default limit. */
  assert(MORPHEUS_GENERATION_DEFAULT_LIMIT==MORPHEUS_GENERATION_MAX_LIMIT);
  options=default_options();
  options.result_limit=MORPHEUS_GENERATION_MAX_LIMIT+1;
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,&options,
                           &result)==MORPHEUS_INVALID_ARGUMENT);
  memset(long_lemma,'a',sizeof long_lemma);
  assert(morpheus_generate(context,(const uint8_t *)long_lemma,
                           sizeof long_lemma,NULL,&result)==
         MORPHEUS_INPUT_TOO_LONG);
  options=default_options();
  options.number=MORPHEUS_NUMBER_DUAL;
  options.flags=MORPHEUS_GENERATION_EXCLUDE_DUALS;
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,&options,
                           &result)==MORPHEUS_INVALID_ARGUMENT);
  morpheus_close(context);

  context=open_context(argv[2]);
  assert(morpheus_generate(context,(const uint8_t *)"lo/gos",6,NULL,
                           &result)==MORPHEUS_STEMLIB_ERROR);
  assert(!result);
  morpheus_close(context);
  {
    morpheus_config other={
      MORPHEUS_ABI_VERSION,sizeof other,argv[2],MORPHEUS_LANGUAGE_LATIN
    };
    /* Latin needs its index, as Greek does. */
    context=NULL;
    assert(morpheus_open(&other,&context)==MORPHEUS_OK);
    assert(morpheus_generate(context,(const uint8_t *)"amo",3,NULL,&result)==
           MORPHEUS_STEMLIB_ERROR);
    assert(!result);
    morpheus_close(context);
  }
  check_relative_path(argv[1]);
  check_unreadable_files(argv[1],"a)polu/w",NULL,0);
  check_unreadable_files(argv[1],"a)polu/w",NULL,1);
  check_unreadable_files(argv[1],"a)polu/w","lo/gos",0);
  check_unreadable_files(argv[1],"lo/gos","lu/w",0);

  /* An ending table that is there and cannot be read is not a missing one. */
  check_moved_data(argv[4]);
  check_cut_file(argv[4],"endtables/out/os_ou.out","lo/gos",0);
  check_cut_file(argv[4],"endtables/out/os_ou.out","lo/gos",100);
  /* Tables of text, cut inside the first field of their first line. */
  check_cut_file(argv[4],"rule_files/raw_preverbs.table","a)polu/w",2);
  check_cut_file(argv[4],"rule_files/stemtypes.table","a)polu/w",2);

  /* Without the list of compound verbs, no context opens. */
  context=NULL;
  assert(morpheus_open_path(MORPHEUS_ABI_VERSION,(const uint8_t *)argv[3],
                            strlen(argv[3]),MORPHEUS_LANGUAGE_GREEK,&context)==
         MORPHEUS_STEMLIB_ERROR);
  assert(!context);
  morpheus_generation_result_free(NULL);
  assert(!morpheus_generation_result_count(NULL));
  return(0);
}
