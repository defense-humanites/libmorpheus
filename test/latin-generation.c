// SPDX-License-Identifier: AGPL-3.0-or-later

#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <morpheus/morpheus.h>

/*
 * Latin generation, on the index of the qualified corpus, and the data of this
 * repository, as the packages correct them and as they are published:
 *
 *   ROOT PARADIGMS PUBLISHED NO_INDEX GREEK_INDEX NO_COMPOUNDS ITALIAN
 *
 * Every form of PARADIGMS must be generated, and analysis must read every
 * generated form as generation describes it. The four last arguments are data
 * that the request must refuse.
 */

static morpheus_context *open_context(const char *root,
                                      morpheus_language language)
{
  morpheus_config config={
    MORPHEUS_ABI_VERSION,sizeof config,root,language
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

/* The letters of a form, without its quantities, joints and accents. */
static void letters(char *output, size_t capacity, const char *input)
{
  size_t size=0;

  for(;*input;input++) {
    if(strchr("_^+-",*input)) continue;
    assert(size+1 < capacity);
    output[size++]=*input;
  }
  output[size]='\0';
}

static morpheus_generation_result *generate(
    morpheus_context *context, const char *lemma,
    const morpheus_generation_options *options)
{
  morpheus_generation_result *result=NULL;

  assert(morpheus_generate(context,(const uint8_t *)lemma,strlen(lemma),
                           options,&result)==MORPHEUS_OK);
  return(result);
}

static size_t count(morpheus_context *context, const char *lemma)
{
  morpheus_generation_result *result=generate(context,lemma,NULL);
  const size_t found=morpheus_generation_result_count(result);

  morpheus_generation_result_free(result);
  return(found);
}

/* Whether lemma gives the form, under the name `owner` if there is one. */
static int gives(morpheus_context *context, const char *lemma,
                 const char *form, const char *owner,
                 const morpheus_generation_options *options)
{
  morpheus_generation_result *result=generate(context,lemma,options);
  morpheus_generation item;
  char surface[MORPHEUS_TEXT_CAPACITY];
  size_t i;
  int found=0;

  for(i=0;!found && i!=morpheus_generation_result_count(result);i++) {
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    letters(surface,sizeof surface,item.surface);
    found=!strcmp(surface,form) && (!owner || !strcmp(item.lemma,owner));
  }
  morpheus_generation_result_free(result);
  return(found);
}

typedef struct {
  const char *name;
  uint32_t value;
} label;

static uint32_t value_of(const label *labels, const char *name)
{
  for(;labels->name;labels++)
    if(!strcmp(labels->name,name)) return(labels->value);
  return(0);
}

static const label tenses[]={
  {"pres",MORPHEUS_TENSE_PRESENT},{"imperf",MORPHEUS_TENSE_IMPERFECT},
  {"fut",MORPHEUS_TENSE_FUTURE},{"perf",MORPHEUS_TENSE_PERFECT},
  {"plup",MORPHEUS_TENSE_PLUPERFECT},
  {"futperf",MORPHEUS_TENSE_FUTURE_PERFECT},{NULL,0}
};
static const label moods[]={
  {"ind",MORPHEUS_MOOD_INDICATIVE},{"subj",MORPHEUS_MOOD_SUBJUNCTIVE},
  {"imperat",MORPHEUS_MOOD_IMPERATIVE},{"inf",MORPHEUS_MOOD_INFINITIVE},
  {"part",MORPHEUS_MOOD_PARTICIPLE},{"gerundive",MORPHEUS_MOOD_GERUNDIVE},
  {"supine",MORPHEUS_MOOD_SUPINE},{NULL,0}
};
static const label persons[]={
  {"1st",MORPHEUS_PERSON_FIRST},{"2nd",MORPHEUS_PERSON_SECOND},
  {"3rd",MORPHEUS_PERSON_THIRD},{NULL,0}
};
static const label numbers[]={
  {"sg",MORPHEUS_NUMBER_SINGULAR},{"pl",MORPHEUS_NUMBER_PLURAL},{NULL,0}
};
static const label cases[]={
  {"nom",MORPHEUS_CASE_NOMINATIVE},{"voc",MORPHEUS_CASE_VOCATIVE},
  {"gen",MORPHEUS_CASE_GENITIVE},{"dat",MORPHEUS_CASE_DATIVE},
  {"acc",MORPHEUS_CASE_ACCUSATIVE},{"abl",MORPHEUS_CASE_ABLATIVE},{NULL,0}
};
static const label genders[]={
  {"masc",MORPHEUS_GENDER_MASCULINE},{"fem",MORPHEUS_GENDER_FEMININE},
  {"neut",MORPHEUS_GENDER_NEUTER},{NULL,0}
};

/*
 * Whether a generated form has the features of a paradigm. A label that the
 * data leave out, as the number of an indeclinable or the gender of an
 * infinitive, is no contradiction; a wrong one is. The imperatives of the data
 * have no tense that tells amato from ama.
 */
static int has_features(const morpheus_generation *item, const char *features)
{
  char copy[64];
  char *word;
  int mood=0;

  assert(strlen(features) < sizeof copy);
  strcpy(copy,features);
  for(word=strtok(copy," ");word;word=strtok(NULL," ")) {
    uint32_t value;

    if((value=value_of(tenses,word))) {
      if(item->mood!=MORPHEUS_MOOD_IMPERATIVE && (uint32_t)item->tense!=value)
        return(0);
    } else if((value=value_of(moods,word))) {
      mood=1;
      if((uint32_t)item->mood!=value) return(0);
    } else if((value=value_of(persons,word))) {
      if((uint32_t)item->person!=value) return(0);
    } else if((value=value_of(numbers,word))) {
      if(item->number && (uint32_t)item->number!=value) return(0);
    } else if((value=value_of(cases,word))) {
      if(!((uint32_t)item->grammatical_case & value)) return(0);
    } else if((value=value_of(genders,word))) {
      if(item->gender && !((uint32_t)item->gender & value)) return(0);
    } else if(!strcmp(word,"act")) {
      /* miraturus is active in form, and labelled as of a deponent. */
      if(item->voice && !(item->voice & MORPHEUS_VOICE_ACTIVE)) return(0);
    } else {
      assert(!strcmp(word,"pass") || !strcmp(word,"dep"));
      if(item->voice==MORPHEUS_VOICE_ACTIVE) return(0);
    }
  }
  return(mood || !item->mood);
}

static int has_form(const morpheus_generation_result *result,
                    const char *features, const char *form)
{
  morpheus_generation item;
  char surface[MORPHEUS_TEXT_CAPACITY];
  size_t i;

  for(i=0;i!=morpheus_generation_result_count(result);i++) {
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    letters(surface,sizeof surface,item.surface);
    if(!strcmp(surface,form) && has_features(&item,features)) return(1);
  }
  return(0);
}

/* Reads `lemma TAB features TAB forms`; the fields point into line. */
static int read_row(FILE *input, char *line, int capacity, char *fields[3])
{
  while(fgets(line,capacity,input)) {
    char *cursor=line;
    int field;

    line[strcspn(line,"\r\n")]='\0';
    if(!*line || *line=='#') continue;
    for(field=0;field!=3;field++) {
      fields[field]=cursor;
      cursor=strchr(cursor,'\t');
      if(cursor) *cursor++='\0';
      assert(!cursor==(field==2));
      if(field==2) break;
    }
    return(1);
  }
  return(0);
}

/* Analysis reads each form, under the same lemma, with the same features. */
static void check_round_trip(morpheus_context *context,
                             const morpheus_generation_result *result)
{
  morpheus_generation item;
  morpheus_analysis reading;
  size_t i;

  for(i=0;i!=morpheus_generation_result_count(result);i++) {
    char surface[MORPHEUS_TEXT_CAPACITY];
    char lemma[MORPHEUS_TEXT_CAPACITY];
    char read_lemma[MORPHEUS_TEXT_CAPACITY];
    morpheus_result *analyses=NULL;
    size_t j;
    int found=0;

    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    letters(surface,sizeof surface,item.surface);
    letters(lemma,sizeof lemma,item.lemma);
    assert(morpheus_analyze(context,(const uint8_t *)surface,strlen(surface),
                            0,&analyses)==MORPHEUS_OK);
    for(j=0;!found && j!=morpheus_result_count(analyses);j++) {
      assert(morpheus_result_get(analyses,j,&reading)==MORPHEUS_OK);
      letters(read_lemma,sizeof read_lemma,reading.lemma);
      found=!strcmp(lemma,read_lemma) &&
            item.part_of_speech==reading.part_of_speech &&
            item.tense==reading.tense && item.mood==reading.mood &&
            item.voice==reading.voice && item.person==reading.person &&
            item.number==reading.number &&
            item.grammatical_case==reading.grammatical_case &&
            item.gender==reading.gender && item.degree==reading.degree;
    }
    if(!found)
      fprintf(stderr,"%s: analysis does not read %s\n",item.lemma,
              item.surface);
    assert(found);
    morpheus_result_free(analyses);
  }
}

static void check_paradigms(morpheus_context *context, const char *paradigms)
{
  FILE *input=fopen(paradigms,"r");
  morpheus_generation_result *result=NULL;
  char current[64]="";
  char line[256];
  char *fields[3];
  int lemmas=0;
  int forms=0;
  int failures=0;

  assert(input);
  while(read_row(input,line,sizeof line,fields)) {
    char *form;
    char *next;

    if(strcmp(current,fields[0])) {
      morpheus_generation_result_free(result);
      assert(strlen(fields[0]) < sizeof current);
      strcpy(current,fields[0]);
      result=generate(context,current,NULL);
      assert(morpheus_generation_result_count(result));
      /* `mel ior_ius_comp`, of bonus: a class without endings in the data. */
      if(morpheus_generation_result_skipped_records(result)!=
         (size_t)!strcmp(current,"bonus")) {
        fprintf(stderr,"%s: unexpected count of skipped records\n",current);
        failures++;
      }
      check_round_trip(context,result);
      lemmas++;
    }
    for(form=fields[2];form;form=next) {
      next=strchr(form,'|');
      if(next) *next++='\0';
      forms++;
      /* The data label fieri by its ending, as a passive. */
      if(has_form(result,strcmp(form,"fieri") ? fields[1] : "pres inf pass",
                  form)) continue;
      fprintf(stderr,"%s (%s): %s is missing\n",current,fields[1],form);
      failures++;
    }
  }
  morpheus_generation_result_free(result);
  assert(!fclose(input));
  assert(!failures);
  assert(lemmas==58 && forms==3401);
}

static void check_homographs(morpheus_context *context)
{
  morpheus_generation_result *result;
  morpheus_generation item;
  size_t i;

  /* dico: dicere, and dicare. Each form has the name of its own verb. */
  assert(gives(context,"dico","dicit","dico#2",NULL) ||
         gives(context,"dico","dicit","dico#1",NULL));
  assert(gives(context,"dico","dicat",NULL,NULL));
  assert(gives(context,"dico","dixit",NULL,NULL));
  assert(gives(context,"dico","dicavit",NULL,NULL));
  assert(count(context,"dico")==
         count(context,"dico#1")+count(context,"dico#2"));
  assert(!gives(context,"dico#1","dixit",NULL,NULL) !=
         !gives(context,"dico#2","dixit",NULL,NULL));
  assert(!gives(context,"dico#1","dicavit",NULL,NULL) !=
         !gives(context,"dico#2","dicavit",NULL,NULL));
  result=generate(context,"dico",NULL);
  for(i=0;i!=morpheus_generation_result_count(result);i++) {
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    assert(!strcmp(item.lemma,"dico#1") || !strcmp(item.lemma,"dico#2"));
  }
  morpheus_generation_result_free(result);
  /* incubo: the verb, a compound, and the noun, numbered. */
  assert(gives(context,"incubo","incubat","incubo",NULL));
  assert(gives(context,"incubo","incubonem","incubo#2",NULL));
  /* Homographs that the data number without the mark. */
  assert(gives(context,"caro","carnis","caro2",NULL));
  assert(gives(context,"intercido","intercidit","intercido1",NULL));
  assert(gives(context,"vas","vasis","vas1",NULL) ||
         gives(context,"vas","vadis","vas1",NULL));
  /* Nouns that the list of compound verbs takes for se-nato and a-uro. */
  assert(gives(context,"senator","senatorem","senator",NULL));
  assert(!gives(context,"senator","senatat",NULL,NULL));
  assert(gives(context,"auris","aurem","auris",NULL));
  assert(!gives(context,"auris","auret",NULL,NULL));
  assert(!count(context,"avide"));
  /* Compounds that the index does not have under their name. */
  assert(gives(context,"absum","abest","absum",NULL));
  /*
   * A bare name that a lemma has gives its numbered homographs too: amicus,
   * the noun, and amicus#1, the adjective.
   */
  assert(gives(context,"amicus","amicum","amicus",NULL));
  assert(gives(context,"amicus","amicissimus","amicus#1",NULL));
  assert(!gives(context,"amicus#1","amicum","amicus",NULL));
  assert(count(context,"amicus")==count(context,"amicus#1")+
         count(context,"amicus#2")+13);
  /* A number that no lemma has is not another lemma. */
  assert(!count(context,"dico#3"));
  assert(!count(context,"amo#1"));
}

/* Whether a result has a record, to the byte. */
static int has_record(const morpheus_generation_result *result,
                      const morpheus_generation *wanted)
{
  morpheus_generation item;
  size_t i;

  for(i=0;i<morpheus_generation_result_count(result);i++) {
    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    if(!memcmp(&item,wanted,sizeof item)) return(1);
  }
  return(0);
}

/*
 * The variants of the preverb add records, and change none: a form of two
 * records of one stem, only one of which has no_comp (e_rapienda), is
 * described in the same way with and without them.
 */
static void check_variants_only_add(morpheus_context *context)
{
  static const char *const lemmas[]={
    "eripio","adicio","aggredior","afficio","affero","abdo","circumdo"
  };
  morpheus_generation_options options=default_options();
  size_t lemma;
  size_t i;

  options.flags=MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS;
  for(lemma=0;lemma<sizeof lemmas/sizeof *lemmas;lemma++) {
    morpheus_generation_result *all=generate(context,lemmas[lemma],NULL);
    morpheus_generation_result *own=generate(context,lemmas[lemma],&options);

    assert(morpheus_generation_result_count(own));
    for(i=0;i<morpheus_generation_result_count(own);i++) {
      morpheus_generation item;

      assert(morpheus_generation_result_get(own,i,&item)==MORPHEUS_OK);
      assert(has_record(all,&item));
    }
    morpheus_generation_result_free(own);
    morpheus_generation_result_free(all);
  }
}

/*
 * A form comes again when its flags alone differ, as facilem does, with and
 * without no-comparison: two records of the data say so.
 */
static void check_flags_distinguish(morpheus_context *context)
{
  morpheus_generation_result *result=generate(context,"facilis",NULL);
  const size_t total=morpheus_generation_result_count(result);
  size_t pairs=0;
  size_t i;
  size_t j;

  for(i=0;i<total;i++) {
    morpheus_generation first;

    assert(morpheus_generation_result_get(result,i,&first)==MORPHEUS_OK);
    for(j=i+1;j<total;j++) {
      morpheus_generation second;

      assert(morpheus_generation_result_get(result,j,&second)==MORPHEUS_OK);
      if(!memcmp(first.morph_flags,second.morph_flags,
                 sizeof first.morph_flags)) continue;
      memcpy(second.morph_flags,first.morph_flags,sizeof first.morph_flags);
      if(!memcmp(&first,&second,sizeof first)) pairs++;
    }
  }
  assert(pairs);
  morpheus_generation_result_free(result);
}

/*
 * The hyphen that parts a stem in some sources distinguishes nothing: the data
 * have both ne_quam and ne_-quam, which the result spells alike.
 */
static void check_hyphens(morpheus_context *context)
{
  morpheus_generation_result *result=generate(context,"nequam",NULL);
  const size_t total=morpheus_generation_result_count(result);
  size_t i;
  size_t j;

  assert(total);
  for(i=0;i<total;i++) {
    morpheus_generation first;

    assert(morpheus_generation_result_get(result,i,&first)==MORPHEUS_OK);
    for(j=i+1;j<total;j++) {
      morpheus_generation second;

      assert(morpheus_generation_result_get(result,j,&second)==MORPHEUS_OK);
      assert(memcmp(&first,&second,sizeof first));
    }
  }
  morpheus_generation_result_free(result);
}

static void check_compounds(morpheus_context *context)
{
  morpheus_generation_options options=default_options();

  /* The spelling of the name first; the others are variants. */
  assert(gives(context,"affero","affert",NULL,NULL));
  assert(gives(context,"affero","adfert",NULL,NULL));
  assert(gives(context,"affero","attulit",NULL,NULL));
  options.flags=MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS;
  assert(gives(context,"affero","affert",NULL,&options));
  assert(!gives(context,"affero","adfert",NULL,&options));
  /* The spelling follows the name at each stem, not its first letters. */
  assert(gives(context,"affero","attulit",NULL,&options));
  assert(gives(context,"affero","allatus",NULL,&options));
  assert(!gives(context,"affero","adtulit",NULL,&options));
  assert(gives(context,"refero","retulit",NULL,&options));
  assert(gives(context,"refero","redfert",NULL,NULL));
  assert(!gives(context,"refero","redfert",NULL,&options));
  assert(gives(context,"profero","protulit",NULL,&options));
  assert(!gives(context,"profero","prodfert",NULL,&options));
  assert(gives(context,"traduco","traducit",NULL,&options));
  assert(gives(context,"traduco","transducit",NULL,NULL));
  assert(!gives(context,"traduco","transducit",NULL,&options));
  assert(gives(context,"transfero","translatus",NULL,&options));
  assert(gives(context,"absum","abfuit",NULL,&options));
  assert(!gives(context,"absum","absfuit",NULL,&options));
  /*
   * red- and prod- before a vowel, and trans- before eo. Analysis also reads
   * what Latin does not write, reit and traitum: other spellings.
   */
  assert(gives(context,"redeo","redit",NULL,NULL));
  assert(gives(context,"prodeo","prodit",NULL,NULL));
  assert(gives(context,"redeo","reit",NULL,NULL));
  assert(!gives(context,"redeo","reit",NULL,&options));
  assert(gives(context,"prodeo","proit",NULL,NULL));
  assert(!gives(context,"prodeo","proit",NULL,&options));
  assert(gives(context,"transeo","transiit",NULL,NULL));
  assert(gives(context,"transeo","traitum",NULL,NULL));
  assert(!gives(context,"transeo","traitum",NULL,&options));
  /* A stem for compounds only: rigo is no form of rego, corrigo is one of
     corrigo. */
  assert(!gives(context,"rego","rigit",NULL,NULL));
  assert(gives(context,"corrigo","corrigit",NULL,NULL));
  assert(gives(context,"corrigo","correxit",NULL,NULL));
  /* Stems marked no_comp, which some compounds keep: analysis reads all. */
  assert(gives(context,"circumdo","circumdedit",NULL,&options));
  assert(gives(context,"abdo","abdidit",NULL,&options));
  assert(gives(context,"abdo","abdedit",NULL,NULL));
  assert(!gives(context,"abdo","abdedit",NULL,&options));
  /* The active perfect of deponents, which analysis and late texts have. */
  assert(gives(context,"causor","causavi",NULL,&options));
  assert(!gives(context,"causor","causat",NULL,NULL));
  assert(gives(context,"supergredior","supergreditur",NULL,NULL) ||
         gives(context,"supergredior","supergraditur",NULL,NULL));
  /* Entries that analysis does not reach, the list not being in order. */
  assert(gives(context,"effodio","effodit",NULL,NULL));
  assert(gives(context,"revereor","reveretur",NULL,NULL));
  assert(gives(context,"dispergo","dispergit",NULL,NULL));
  /* Latin does not double the perfect of every verb, nor lose a deponent. */
  assert(gives(context,"simulo","simulavit",NULL,NULL));
  assert(!gives(context,"simulo","sesimulavit",NULL,NULL));
  assert(gives(context,"aggredior","aggressus",NULL,NULL));
  assert(!gives(context,"aggredior","aggressit",NULL,NULL));
  /* The contracted perfects of analysis. */
  assert(gives(context,"amo","amasti",NULL,NULL));
  assert(gives(context,"peto","petisse",NULL,NULL));
  /* Both perfects of a verb in -ire. */
  assert(gives(context,"munio","munivit",NULL,NULL));
  assert(gives(context,"munio","muniit",NULL,NULL));
  assert(gives(context,"munio","munierunt",NULL,NULL));
}

static void check_options(morpheus_context *context)
{
  morpheus_generation_options options=default_options();
  morpheus_generation_result *result;
  morpheus_generation item;
  size_t i;

  options.tense=MORPHEUS_TENSE_IMPERFECT;
  options.mood=MORPHEUS_MOOD_INDICATIVE;
  options.voice=MORPHEUS_VOICE_ACTIVE;
  options.person=MORPHEUS_PERSON_THIRD;
  options.number=MORPHEUS_NUMBER_SINGULAR;
  result=generate(context,"amo",&options);
  assert(morpheus_generation_result_count(result));
  for(i=0;i!=morpheus_generation_result_count(result);i++) {
    char surface[MORPHEUS_TEXT_CAPACITY];

    assert(morpheus_generation_result_get(result,i,&item)==MORPHEUS_OK);
    letters(surface,sizeof surface,item.surface);
    assert(!strcmp(surface,"amabat"));
  }
  morpheus_generation_result_free(result);
  options=default_options();
  options.result_limit=3;
  result=NULL;
  assert(morpheus_generate(context,(const uint8_t *)"amo",3,&options,&result)
         ==MORPHEUS_RESULT_LIMIT_EXCEEDED);
  assert(!result);
}

static void check_refusal(const char *root, morpheus_language language,
                          morpheus_status expected)
{
  morpheus_context *context=open_context(root,language);
  morpheus_generation_result *result=NULL;

  assert(morpheus_generate(context,(const uint8_t *)"amo",3,NULL,&result)==
         expected);
  assert(!result);
  morpheus_close(context);
}

/* Without the list of compound verbs, no context opens. */
static void check_incomplete(const char *root)
{
  morpheus_context *context=NULL;

  assert(morpheus_open_path(MORPHEUS_ABI_VERSION,(const uint8_t *)root,
                            strlen(root),MORPHEUS_LANGUAGE_LATIN,&context)==
         MORPHEUS_STEMLIB_ERROR);
  assert(!context);
}

int main(int argc, char **argv)
{
  morpheus_context *context;
  morpheus_context *other;
  size_t expected;

  assert(argc==8);
  context=open_context(argv[1],MORPHEUS_LANGUAGE_LATIN);
  check_paradigms(context,argv[2]);
  check_homographs(context);
  check_compounds(context);
  check_variants_only_add(context);
  check_flags_distinguish(context);
  check_hyphens(context);
  check_options(context);
  assert(!count(context,"nullumverbum"));

  /* Contexts are independent: neither sees the other's requests. */
  expected=count(context,"capio");
  other=open_context(argv[1],MORPHEUS_LANGUAGE_LATIN);
  assert(count(other,"capio")==expected);
  assert(count(context,"dies")==count(other,"dies"));
  assert(count(context,"capio")==expected);
  morpheus_close(other);
  assert(count(context,"capio")==expected);
  morpheus_close(context);

  /* The list of compounds as published is not in order, and has other nouns. */
  context=open_context(argv[3],MORPHEUS_LANGUAGE_LATIN);
  check_homographs(context);
  check_compounds(context);
  morpheus_close(context);

  check_refusal(argv[4],MORPHEUS_LANGUAGE_LATIN,MORPHEUS_STEMLIB_ERROR);
  check_refusal(argv[5],MORPHEUS_LANGUAGE_LATIN,MORPHEUS_STEMLIB_ERROR);
  check_incomplete(argv[6]);
  check_refusal(argv[7],MORPHEUS_LANGUAGE_ITALIAN,MORPHEUS_INVALID_ARGUMENT);
  return(0);
}
