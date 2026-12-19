// SPDX-License-Identifier: AGPL-3.0-or-later

#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <morpheus/morpheus.h>

#ifndef MORPHEUS_TEST_STEMLIB
#error MORPHEUS_TEST_STEMLIB is required
#endif

static morpheus_context *open_context(uint32_t language)
{
  morpheus_context *context=NULL;
  assert(morpheus_open_path(MORPHEUS_ABI_VERSION,
                            (const uint8_t *)MORPHEUS_TEST_STEMLIB,
                            strlen(MORPHEUS_TEST_STEMLIB),language,
                            &context) == MORPHEUS_OK);
  return(context);
}

static morpheus_scan_options options_for(uint32_t meter)
{
  morpheus_scan_options options;
  memset(&options,0,sizeof options);
  options.version=MORPHEUS_SCAN_OPTIONS_VERSION;
  options.struct_size=sizeof options;
  options.meter=meter;
  return(options);
}

static morpheus_scan_result *scan(morpheus_context *context, const char *text,
                                  const morpheus_scan_options *options)
{
  morpheus_scan_result *result=NULL;
  const morpheus_status status=morpheus_scan(
      context,(const uint8_t *)text,strlen(text),options,&result);
  if(status != MORPHEUS_OK) {
    fprintf(stderr,"%s: %s\n",text,morpheus_status_message(status));
    abort();
  }
  return(result);
}

/* The weights: - u ?, x at the end of a verse, and . for a lost vowel. */
static void weights(const morpheus_scan_result *result, size_t index,
                    char *signs, size_t capacity)
{
  morpheus_scansion scansion;
  uint32_t i;
  assert(morpheus_scan_result_get(result,index,&scansion) == MORPHEUS_OK);
  assert(scansion.struct_size == sizeof scansion);
  assert(scansion.syllable_count < capacity);
  for(i=0;i<scansion.syllable_count;i++) {
    morpheus_syllable syllable;
    assert(morpheus_scan_result_syllable(result,index,i,&syllable) ==
           MORPHEUS_OK);
    assert(syllable.struct_size == sizeof syllable);
    signs[i]=syllable.flags & MORPHEUS_SYLLABLE_VERSE_END ?
        'x' : ".u-?"[syllable.weight];
    assert((syllable.weight == MORPHEUS_WEIGHT_NONE) ==
           !!(syllable.flags & MORPHEUS_SYLLABLE_ELIDED));
  }
  signs[i]=0;
}

static void check(morpheus_context *context, uint32_t meter, const char *text,
                  const char *expected)
{
  const morpheus_scan_options options=options_for(meter);
  morpheus_scan_result *result=scan(context,text,&options);
  char signs[256];
  if(!morpheus_scan_result_count(result)) strcpy(signs,"none");
  else weights(result,0,signs,sizeof signs);
  if(strcmp(signs,expected)) {
    fprintf(stderr,"%s\n  expected %s\n  found    %s\n",text,expected,signs);
    abort();
  }
  morpheus_scan_result_free(result);
}

static morpheus_syllable syllable_of(morpheus_context *context,
                                     uint32_t meter, const char *text,
                                     size_t index)
{
  const morpheus_scan_options options=options_for(meter);
  morpheus_scan_result *result=scan(context,text,&options);
  morpheus_syllable syllable;
  assert(morpheus_scan_result_syllable(result,0,index,&syllable) ==
         MORPHEUS_OK);
  morpheus_scan_result_free(result);
  return(syllable);
}

/* What the first scanner of Morpheus got wrong. */
static void check_inherited_defects(morpheus_context *greek,
                                    morpheus_context *latin)
{
  /* z is two consonants, as c and y. */
  check(greek,MORPHEUS_METER_NONE,"tra/peza","u-u");
  check(greek,MORPHEUS_METER_NONE,"te/toce","u-u");
  /* A stop and a liquid may leave the syllable open. */
  check(greek,MORPHEUS_METER_NONE,"te/knon","?u");
  check(latin,MORPHEUS_METER_NONE,"patris","??");
  /* The u of qu is no vowel, ae and oe are one, j and v are consonants. */
  check(latin,MORPHEUS_METER_NONE,"quoque","uu");
  check(latin,MORPHEUS_METER_NONE,"Troiae","--");
  check(latin,MORPHEUS_METER_NONE,"poena","-?");
  check(latin,MORPHEUS_METER_NONE,"lingua","-?");
  /* Every reading counts: cano is not only a form of canus. */
  check(latin,MORPHEUS_METER_NONE,"cano","?-");
  check(latin,MORPHEUS_METER_NONE,"virum","??");
  /* More syllables than its buffer held. */
  check(greek,MORPHEUS_METER_NONE,
        "e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)e)",
        "uuuuuuuuuuuuuuuuuuuuuuuuuuuu");
}

static void check_greek(morpheus_context *greek)
{
  const uint32_t hexameter=MORPHEUS_METER_HEXAMETER;
  morpheus_syllable syllable;

  check(greek,hexameter,"mh=nin a)/eide qea\\ *phlhi+a/dew *)axilh=os",
        "-uu-uu---uu-uu-x");
  /* The last two vowels of *phlhi+a/dew are one syllable. */
  syllable=syllable_of(greek,hexameter,
                       "mh=nin a)/eide qea\\ *phlhi+a/dew *)axilh=os",11);
  assert(syllable.flags & MORPHEUS_SYLLABLE_SYNIZESIS);
  assert(syllable.foot == 5 && syllable.word == 3);
  assert(syllable.word_offset == 20 && syllable.word_length == 12);
  assert(syllable.offset == 30 && syllable.length == 2);
  check(greek,hexameter,
        "ou)lome/nhn, h(\\ muri/' *)axaioi=s a)/lge' e)/qhke",
        "-uu---uu---uu-x");
  /* A final long vowel before a vowel. */
  syllable=syllable_of(greek,hexameter,
                       "a)/ndra moi e)/nnepe, mou=sa, polu/tropon, o(\\s ma/la polla\\",
                       2);
  assert(syllable.flags == (MORPHEUS_SYLLABLE_CORREPTION|
                            MORPHEUS_SYLLABLE_HIATUS));
  assert(syllable.weight == MORPHEUS_WEIGHT_LIGHT);
  assert(syllable.quantity == MORPHEUS_QUANTITY_LONG);
  check(greek,MORPHEUS_METER_IAMBIC_TRIMETER,
        "qeou\\s me\\n ai)tw= tw=nd' a)pallagh\\n po/nwn","u-u---u---ux");
  /* Elided words without a vowel lend their consonant: t'a)/ndres. */
  check(greek,MORPHEUS_METER_NONE,"e)k t' a)/ndres","--u");
  check(greek,MORPHEUS_METER_NONE,"e)n t' e)te/wn","-uu-");
  /* The accent: a long vowel after ou) in ou)=sa would move it. */
  syllable=syllable_of(greek,MORPHEUS_METER_NONE,"blou=ba",1);
  assert(syllable.quantity == MORPHEUS_QUANTITY_SHORT);
  assert(syllable.evidence == MORPHEUS_EVIDENCE_ACCENT);
}

static void check_latin(morpheus_context *latin)
{
  const uint32_t hexameter=MORPHEUS_METER_HEXAMETER;
  morpheus_syllable syllable;

  check(latin,hexameter,"Arma virumque cano, Troiae qui primus ab oris",
        "-uu-uu-----uu-x");
  check(latin,hexameter,"litora, multum ille et terris iactatus et alto",
        "-uu-.-.-----uu-x");
  /* V for u, and no distinction at all. */
  check(latin,hexameter,"ARMA VIRVMQVE CANO, TROIAE QVI PRIMVS AB ORIS",
        "-uu-uu-----uu-x");
  check(latin,hexameter,"Arma uirumque cano, Troiae qui primus ab oris",
        "-uu-uu-----uu-x");
  /* est loses its vowel, and may end the verse. */
  check(latin,hexameter,
        "tantae molis erat Romanam condere gentem est","---uu-----uu-x.");
  syllable=syllable_of(latin,hexameter,
      "tantae molis erat Romanam condere gentem est",14);
  assert(syllable.flags == (MORPHEUS_SYLLABLE_ELIDED|
                            MORPHEUS_SYLLABLE_PRODELISION));
  /* The meter chooses between the readings of a word. */
  syllable=syllable_of(latin,hexameter,
      "Arma virumque cano, Troiae qui primus ab oris",5);
  assert(syllable.quantity == MORPHEUS_QUANTITY_SHORT);
  syllable=syllable_of(latin,MORPHEUS_METER_NONE,"cano",0);
  assert(syllable.quantity == MORPHEUS_QUANTITY_UNKNOWN);
  assert(syllable.evidence == MORPHEUS_EVIDENCE_READINGS);
  /* What the text marks is followed. */
  syllable=syllable_of(latin,MORPHEUS_METER_NONE,"ca_no_",0);
  assert(syllable.quantity == MORPHEUS_QUANTITY_LONG);
  assert(syllable.evidence == MORPHEUS_EVIDENCE_TEXT);
  assert(syllable.length == 2);
}

/*
 * Every sequence of heavy and light syllables of every length that a meter can
 * have, against a description of the meter. A syllable is ta_ or ta^, and
 * counts as it is marked unless the meter takes a licence, which has a cost
 * that no regular verse reaches.
 */
static int hexameter_fits(const char *signs)
{
  int foot;
  for(foot=0;foot<5;foot++) {
    if(*signs++ != '-') return(0);
    if(signs[0] == '-') signs++;
    else if(signs[0] == 'u' && signs[1] == 'u') signs+=2;
    else return(0);
  }
  return(signs[0] == '-' && signs[1] && !signs[2]);
}

static int pentameter_fits(const char *signs)
{
  int foot;
  for(foot=0;foot<2;foot++) {
    if(*signs++ != '-') return(0);
    if(signs[0] == '-') signs++;
    else if(signs[0] == 'u' && signs[1] == 'u') signs+=2;
    else return(0);
  }
  return(!strncmp(signs,"--uu-uu",7) && signs[7] && !signs[8]);
}

static int trimeter_rest_fits(const char *signs, int element)
{
  if(element == 11) return(signs[0] && !signs[1]);
  if(!signs[0]) return(0);
  switch(element%4) {
  case 2: return(signs[0] == 'u' && trimeter_rest_fits(signs+1,element+1));
  case 0:
    if(trimeter_rest_fits(signs+1,element+1)) return(1);
    break;
  default:
    if(signs[0] == '-') return(trimeter_rest_fits(signs+1,element+1));
    break;
  }
  return(signs[0] == 'u' && signs[1] == 'u' &&
         trimeter_rest_fits(signs+2,element+1));
}

static int trimeter_fits(const char *signs)
{
  return(trimeter_rest_fits(signs,0));
}

static void check_meter(morpheus_context *latin, uint32_t meter,
                        size_t shortest, size_t longest,
                        int (*fits)(const char *), size_t *fitting)
{
  morpheus_scan_options options=options_for(meter);
  size_t length;

  options.flags=MORPHEUS_SCAN_SPELLING_ONLY;
  options.result_limit=1;
  *fitting=0;
  for(length=shortest;length<=longest;length++) {
    unsigned long pattern;
    for(pattern=0;pattern<1ul<<(length-1);pattern++) {
      char signs[32];
      char text[32*4];
      char found[64];
      morpheus_scan_result *result;
      size_t i;
      int same;
      for(i=0;i<length;i++) {
        signs[i]=i+1 == length || pattern>>i&1 ? '-' : 'u';
        memcpy(text+4*i,signs[i] == '-' ? "ta_ " : "ta^ ",4);
      }
      signs[length]=0;
      text[4*length]=0;
      result=scan(latin,text,&options);
      same=0;
      if(morpheus_scan_result_count(result)) {
        weights(result,0,found,sizeof found);
        same=strlen(found) == length && !strncmp(found,signs,length-1);
      }
      if(same != fits(signs)) {
        fprintf(stderr,"meter %u: %s\n",(unsigned)meter,signs);
        abort();
      }
      *fitting+=(size_t)same;
      morpheus_scan_result_free(result);
    }
  }
}

static void check_meters(morpheus_context *latin)
{
  size_t fitting;
  check_meter(latin,MORPHEUS_METER_HEXAMETER,12,17,hexameter_fits,&fitting);
  assert(fitting == 32);
  check_meter(latin,MORPHEUS_METER_PENTAMETER,12,14,pentameter_fits,&fitting);
  assert(fitting == 4);
  check_meter(latin,MORPHEUS_METER_IAMBIC_TRIMETER,12,14,trimeter_fits,
              &fitting);
  assert(fitting > 8);
}

static void check_results(morpheus_context *latin)
{
  morpheus_scan_options options=options_for(MORPHEUS_METER_HEXAMETER);
  const char *verse="Arma virumque cano, Troiae qui primus ab oris";
  morpheus_scan_result *result;
  morpheus_scansion scansion;
  morpheus_syllable syllable;
  uint32_t penalty=0;
  size_t i;

  options.result_limit=MORPHEUS_SCAN_MAX_LIMIT;
  result=scan(latin,verse,&options);
  assert(morpheus_scan_result_count(result) > 1);
  assert(morpheus_scan_result_count(result) <= MORPHEUS_SCAN_MAX_LIMIT);
  for(i=0;i<morpheus_scan_result_count(result);i++) {
    assert(morpheus_scan_result_copy(result,i,&scansion,sizeof scansion) ==
           MORPHEUS_OK);
    assert(scansion.meter == MORPHEUS_METER_HEXAMETER);
    assert(scansion.word_count == 8);
    assert(scansion.penalty >= penalty);
    penalty=scansion.penalty;
  }
  assert(morpheus_scan_result_get(result,i,&scansion) ==
         MORPHEUS_OUT_OF_RANGE);
  assert(morpheus_scan_result_syllable(result,0,99,&syllable) ==
         MORPHEUS_OUT_OF_RANGE);
  assert(morpheus_scan_result_copy(result,0,&scansion,sizeof scansion-1) ==
         MORPHEUS_BUFFER_TOO_SMALL);
  assert(morpheus_scan_result_copy_syllable(result,0,0,&syllable,
                                            sizeof syllable-1) ==
         MORPHEUS_BUFFER_TOO_SMALL);
  assert(morpheus_scan_result_get(NULL,0,&scansion) ==
         MORPHEUS_INVALID_ARGUMENT);
  assert(morpheus_scan_result_get(result,0,NULL) ==
         MORPHEUS_INVALID_ARGUMENT);
  morpheus_scan_result_free(result);
  morpheus_scan_result_free(NULL);
  assert(morpheus_scan_result_count(NULL) == 0);
  assert(morpheus_scansion_size() == sizeof scansion);
  assert(morpheus_syllable_size() == sizeof syllable);
  options.result_limit=1;
  result=scan(latin,verse,&options);
  assert(morpheus_scan_result_count(result) == 1);
  morpheus_scan_result_free(result);
  /* No words, and words without a vowel. */
  result=scan(latin,"",NULL);
  assert(morpheus_scan_result_count(result) == 0);
  morpheus_scan_result_free(result);
  result=scan(latin," . st! ",&options);
  assert(morpheus_scan_result_count(result) == 0);
  morpheus_scan_result_free(result);
}

static void refuse(morpheus_context *context, const char *text, size_t length,
                   const morpheus_scan_options *options,
                   morpheus_status expected)
{
  morpheus_scan_result *result=(morpheus_scan_result *)&length;
  assert(morpheus_scan(context,(const uint8_t *)text,length,options,&result) ==
         expected);
  assert(!result);
}

static void check_refusals(morpheus_context *latin)
{
  static char text[MORPHEUS_SCAN_TEXT_CAPACITY+2];
  morpheus_scan_options options=options_for(MORPHEUS_METER_NONE);
  morpheus_scan_result *result=NULL;

  assert(morpheus_scan(NULL,(const uint8_t *)"a",1,NULL,&result) ==
         MORPHEUS_INVALID_ARGUMENT);
  assert(morpheus_scan(latin,NULL,0,NULL,&result) ==
         MORPHEUS_INVALID_ARGUMENT);
  assert(morpheus_scan(latin,(const uint8_t *)"a",1,NULL,NULL) ==
         MORPHEUS_INVALID_ARGUMENT);
  refuse(latin,"arma\0virum",10,NULL,MORPHEUS_INVALID_ARGUMENT);
  refuse(latin,"c\xc4\x81no",5,NULL,MORPHEUS_INVALID_ARGUMENT);
  refuse(latin,"arma\x7f",5,NULL,MORPHEUS_INVALID_ARGUMENT);
  options.meter=4;
  refuse(latin,"arma",4,&options,MORPHEUS_INVALID_ARGUMENT);
  options=options_for(MORPHEUS_METER_NONE);
  options.flags=2;
  refuse(latin,"arma",4,&options,MORPHEUS_INVALID_ARGUMENT);
  options=options_for(MORPHEUS_METER_NONE);
  options.result_limit=MORPHEUS_SCAN_MAX_LIMIT+1;
  refuse(latin,"arma",4,&options,MORPHEUS_INVALID_ARGUMENT);
  options=options_for(MORPHEUS_METER_NONE);
  options.version=2;
  refuse(latin,"arma",4,&options,MORPHEUS_ABI_MISMATCH);
  options=options_for(MORPHEUS_METER_NONE);
  options.struct_size--;
  refuse(latin,"arma",4,&options,MORPHEUS_ABI_MISMATCH);
  memset(text,'a',sizeof text);
  refuse(latin,text,60,NULL,MORPHEUS_INPUT_TOO_LONG);
  refuse(latin,text,sizeof text-1,NULL,MORPHEUS_INPUT_TOO_LONG);
  /* A whole text of one-letter words is accepted without a meter, and no
   * verse with one. */
  {
    size_t i;
    for(i=1;i<MORPHEUS_SCAN_TEXT_CAPACITY;i+=2) text[i]=' ';
    text[MORPHEUS_SCAN_TEXT_CAPACITY]=0;
    result=scan(latin,text,NULL);
    assert(morpheus_scan_result_count(result) == 1);
    morpheus_scan_result_free(result);
    options=options_for(MORPHEUS_METER_HEXAMETER);
    result=scan(latin,text,&options);
    assert(morpheus_scan_result_count(result) == 0);
    morpheus_scan_result_free(result);
  }
}

int main(void)
{
  morpheus_context *greek=open_context(MORPHEUS_LANGUAGE_GREEK);
  morpheus_context *latin=open_context(MORPHEUS_LANGUAGE_LATIN);

  check_inherited_defects(greek,latin);
  check_greek(greek);
  check_latin(latin);
  check_meters(latin);
  check_results(latin);
  check_refusals(latin);
  morpheus_close(latin);
  morpheus_close(greek);
  return(0);
}
