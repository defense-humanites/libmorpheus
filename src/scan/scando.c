/* SPDX-License-Identifier: MPL-2.0 */

/*
 * Scan verses, one on each line of the standard input. The program keeps the
 * name and the place of the first metrical scanner of Morpheus, which read one
 * word at a time, and is a client of the public API.
 */

#if !defined(_POSIX_C_SOURCE)
#define _POSIX_C_SOURCE 200809L
#endif

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include <morpheus/morpheus.h>

static const char usage[]=
  "usage: scando [-L] [-m METER] [-n COUNT] [-s] [-v] [-h] < TEXT\n"
  "  -L        the text is Latin, and not Greek in Beta Code\n"
  "  -m METER  hexameter, pentameter, elegiac or trimeter; without it, the\n"
  "            words alone are judged\n"
  "  -n COUNT  give up to COUNT scansions of a verse, 16 at most, the likeliest\n"
  "            first (1)\n"
  "  -s        judge by spelling alone, without analyzing the words\n"
  "  -v        list the syllables, with what each quantity rests on\n"
  "  -h        print this help\n"
  "In a scansion, - is heavy, u light, ? either, x the last syllable of a verse,\n"
  "and | ends a foot. The number is the penalty: a scansion is sure when it has\n"
  "900 at most, and the next one, with -n 2, has 300 more at least.\n"
  "Lines that begin with # are copied, and empty ones are left out.\n"
  "MORPHLIB names the stem library, the directory that holds Greek and Latin.\n";

typedef struct {
  const char *name;
  uint32_t first;
  uint32_t second;               /* of an elegiac couplet */
} meter_name;

static const meter_name meters[]={
  {"hexameter",MORPHEUS_METER_HEXAMETER,MORPHEUS_METER_HEXAMETER},
  {"pentameter",MORPHEUS_METER_PENTAMETER,MORPHEUS_METER_PENTAMETER},
  {"elegiac",MORPHEUS_METER_HEXAMETER,MORPHEUS_METER_PENTAMETER},
  {"trimeter",MORPHEUS_METER_IAMBIC_TRIMETER,MORPHEUS_METER_IAMBIC_TRIMETER}
};

static char weight_sign(const morpheus_syllable *syllable)
{
  switch(syllable->weight) {
  case MORPHEUS_WEIGHT_HEAVY: return('-');
  case MORPHEUS_WEIGHT_LIGHT: return('u');
  case MORPHEUS_WEIGHT_EITHER:
    return(syllable->flags & MORPHEUS_SYLLABLE_VERSE_END ? 'x' : '?');
  default: return('.');
  }
}

static const char *quantity_name(uint32_t quantity)
{
  return(quantity == MORPHEUS_QUANTITY_LONG ? "long" :
         quantity == MORPHEUS_QUANTITY_SHORT ? "short" : "unknown");
}

static const char *evidence_name(uint32_t evidence)
{
  static const char *const names[]={
    "none","text","spelling","accent","marked","unmarked","readings","meter"
  };
  return(evidence < sizeof names/sizeof names[0] ? names[evidence] : "?");
}

static void print_flags(morpheus_syllable_flags flags)
{
  static const struct { morpheus_syllable_flags flag; const char *name; }
  names[]={
    {MORPHEUS_SYLLABLE_ELIDED,"elided"},
    {MORPHEUS_SYLLABLE_PRODELISION,"prodelision"},
    {MORPHEUS_SYLLABLE_SYNIZESIS,"synizesis"},
    {MORPHEUS_SYLLABLE_CORREPTION,"correption"},
    {MORPHEUS_SYLLABLE_HIATUS,"hiatus"},
    {MORPHEUS_SYLLABLE_CLOSED,"closed"},
    {MORPHEUS_SYLLABLE_STOP_AND_LIQUID,"stop-and-liquid"},
    {MORPHEUS_SYLLABLE_LENGTHENED,"lengthened"},
    {MORPHEUS_SYLLABLE_SHORTENED,"shortened"},
    {MORPHEUS_SYLLABLE_VERSE_END,"verse-end"}
  };
  size_t i;
  for(i=0;i<sizeof names/sizeof names[0];i++)
    if(flags & names[i].flag) printf(" %s",names[i].name);
}

/* The weights, divided into feet, or into words without a meter. */
static int print_scansion(const morpheus_scansion_result *result, size_t index,
                          const char *line, int with_meter, int verbose)
{
  morpheus_scansion scansion;
  morpheus_syllable syllable;
  uint32_t group=0;
  uint32_t i;
  int begun=0;

  if(morpheus_scansion_result_get(result,index,&scansion) != MORPHEUS_OK)
    return(0);
  printf("scansion:  ");
  for(i=0;i<scansion.syllable_count;i++) {
    uint32_t place;
    if(morpheus_scansion_result_syllable(result,index,i,&syllable) !=
       MORPHEUS_OK) return(0);
    if(syllable.flags & MORPHEUS_SYLLABLE_ELIDED) continue;
    place=with_meter ? syllable.foot : syllable.word;
    if(begun && place != group) putchar(with_meter ? '|' : ' ');
    putchar(weight_sign(&syllable));
    group=place;
    begun=1;
  }
  if(with_meter) printf("  %u",(unsigned)scansion.penalty);
  putchar('\n');
  if(!verbose) return(1);
  for(i=0;i<scansion.syllable_count;i++) {
    if(morpheus_scansion_result_syllable(result,index,i,&syllable) !=
       MORPHEUS_OK) return(0);
    printf("  %.*s\t%.*s\t%c\t%s\t%s\t",
           (int)syllable.word_length,line+syllable.word_offset,
           (int)syllable.length,line+syllable.offset,
           weight_sign(&syllable),quantity_name(syllable.quantity),
           evidence_name(syllable.evidence));
    print_flags(syllable.flags);
    putchar('\n');
  }
  return(1);
}

int main(int argc, char **argv)
{
  morpheus_scansion_options options;
  morpheus_context *context=NULL;
  morpheus_config config;
  morpheus_status status;
  const meter_name *meter=NULL;
  const char *stemlib;
  char *line=NULL;
  size_t capacity=0;
  ssize_t read;
  int language=MORPHEUS_LANGUAGE_GREEK;
  int verbose=0;
  int failed=0;
  unsigned long verses=0;
  unsigned long number=0;
  int option;

  memset(&options,0,sizeof options);
  options.version=MORPHEUS_SCANSION_OPTIONS_VERSION;
  options.struct_size=sizeof options;
  options.result_limit=1;
  while((option=getopt(argc,argv,"Lm:n:svh")) != -1) {
    switch(option) {
    case 'L': language=MORPHEUS_LANGUAGE_LATIN; break;
    case 'm': {
      size_t i;
      meter=NULL;
      for(i=0;i<sizeof meters/sizeof meters[0];i++)
        if(!strcmp(optarg,meters[i].name)) meter=meters+i;
      if(!meter) {
        fputs(usage,stderr);
        return(1);
      }
      break;
    }
    case 'n': {
      char *end;
      const unsigned long count=strtoul(optarg,&end,10);
      if(*end || !count || count > MORPHEUS_SCANSION_MAX_LIMIT) {
        fputs(usage,stderr);
        return(1);
      }
      options.result_limit=count;
      break;
    }
    case 's': options.flags|=MORPHEUS_SCANSION_SPELLING_ONLY; break;
    case 'v': verbose=1; break;
    case 'h':
      fputs(usage,stdout);
      return(0);
    default:
      fputs(usage,stderr);
      return(1);
    }
  }
  if(optind != argc) {
    fputs(usage,stderr);
    return(1);
  }
  stemlib=getenv("MORPHLIB");
  if(!stemlib) {
    fprintf(stderr,"MORPHLIB not set in your environment!\n");
    return(1);
  }
  memset(&config,0,sizeof config);
  config.abi_version=MORPHEUS_ABI_VERSION;
  config.struct_size=sizeof config;
  config.stemlib_path=stemlib;
  config.language=(uint32_t)language;
  status=morpheus_open(&config,&context);
  if(status != MORPHEUS_OK) {
    fprintf(stderr,"%s\n",morpheus_status_message(status));
    return(1);
  }
  while((read=getline(&line,&capacity,stdin)) != -1) {
    morpheus_scansion_result *result=NULL;
    size_t length=(size_t)read;
    size_t count;
    size_t i;

    number++;
    while(length && line[length-1] && strchr(" \t\r\n",line[length-1]))
      line[--length]=0;
    if(!length) continue;
    printf("%s\n",line);
    if(line[0] == '#') continue;
    options.meter=meter ? verses%2 ? meter->second : meter->first :
                          MORPHEUS_METER_NONE;
    verses++;
    status=morpheus_scan(context,(const uint8_t *)line,length,&options,
                         &result);
    if(status != MORPHEUS_OK) {
      fprintf(stderr,"line %lu: %s\n",number,morpheus_status_message(status));
      failed=1;
      continue;
    }
    count=morpheus_scansion_result_count(result);
    if(!count) printf("scansion:  none\n");
    for(i=0;i<count;i++)
      if(!print_scansion(result,i,line,meter != NULL,verbose)) failed=1;
    morpheus_scansion_result_free(result);
  }
  free(line);
  morpheus_close(context);
  if(fflush(stdout) || ferror(stdout) || ferror(stdin)) failed=1;
  return(failed);
}
