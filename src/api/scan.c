// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Antoine Boquet

#include "api_internal.h"

#include <stdlib.h>
#include <string.h>

#include "../scan/verse.h"
#include "../morphlib/runtime_context_internal.h"

#include <gkstring.h>

/* A verse that costs more than this is refused. */
#define GREATEST_PENALTY 1500
/* Without a meter, a weight is given when the other is this much less likely. */
#define PLAIN_MARGIN 150

typedef struct {
  morpheus_scansion summary;
  morpheus_syllable *syllables;
} scansion;

struct morpheus_scansion_result {
  size_t count;
  scansion *scansions;
};

/* The text, word by word. */
typedef struct {
  prosody_word *words;
  size_t word_count;
  /* Words with a vowel. The others, such as d', belong to their neighbors. */
  verse_word *sounding;
  size_t *places;                /* where they are among the words */
  size_t sounding_count;
} reading_of_text;

size_t morpheus_scansion_size(void)
{
  return(sizeof(morpheus_scansion));
}

size_t morpheus_syllable_size(void)
{
  return(sizeof(morpheus_syllable));
}

static void free_text(reading_of_text *text)
{
  size_t i;
  for(i=0;i<text->sounding_count;i++) free(text->sounding[i].variants);
  free(text->sounding);
  free(text->places);
  free(text->words);
}

static morpheus_status split_text(prosody_language language,
                                  const char *bytes, size_t length,
                                  reading_of_text *text)
{
  size_t position=0;
  size_t capacity=0;

  for(;;) {
    prosody_word word;
    const int found=prosody_next_word(language,bytes,length,&position,&word);
    if(found == 0) return(MORPHEUS_OK);
    if(found == -1) return(MORPHEUS_INVALID_ARGUMENT);
    if(found == -2) return(MORPHEUS_INPUT_TOO_LONG);
    if(text->word_count == capacity) {
      prosody_word *grown;
      capacity=capacity ? capacity*2 : 16;
      grown=realloc(text->words,capacity*sizeof *grown);
      if(!grown) return(MORPHEUS_NO_MEMORY);
      text->words=grown;
    }
    text->words[text->word_count++]=word;
  }
}

static size_t count_vowels(prosody_language language, const prosody_word *word)
{
  static const char *const vowels[]={"aehiouw","aeiouy"};
  size_t count=0;
  size_t i;
  for(i=0;i<word->count;i++)
    count+=strchr(vowels[language],word->letters[i]) != NULL;
  return(count);
}

static int has_vowel(prosody_language language, const prosody_word *word)
{
  return(count_vowels(language,word) > 0);
}

/* A form of another dialect than that of the verse is the less likely one. */
static int foreign_cost(prosody_language language, prosody_style style,
                        morpheus_dialect dialect)
{
  static const morpheus_dialect expected[PROSODY_STYLE_COUNT]={
    [PROSODY_PLAIN]=MORPHEUS_DIALECT_ATTIC|MORPHEUS_DIALECT_IONIC|
                    MORPHEUS_DIALECT_PROSE,
    [PROSODY_DACTYLIC]=MORPHEUS_DIALECT_EPIC|MORPHEUS_DIALECT_IONIC,
    [PROSODY_IAMBIC]=MORPHEUS_DIALECT_ATTIC
  };
  if(language != PROSODY_GREEK || !dialect || (dialect & expected[style]))
    return(0);
  return(150);
}

/* The readings of a word that tell its vowels apart, without duplicates. */
static morpheus_status read_word(morpheus_context *context,
                                 prosody_language language,
                                 prosody_style style,
                                 const prosody_word *word, int spelling_only,
                                 prosody_reading *readings, size_t *count)
{
  morpheus_result *result=NULL;
  morpheus_status status;
  size_t i;

  *count=0;
  if(!spelling_only) {
    status=morpheus_analyze(context,(const uint8_t *)word->form,
                            strlen(word->form),0,&result);
    if(status != MORPHEUS_OK) return(status);
    for(i=0;i<result->count && *count<PROSODY_READINGS;i++) {
      const morpheus_analysis *analysis=result->analyses+i;
      prosody_reading reading;
      size_t j;
      if(!prosody_align(language,word,analysis->workword,analysis->lemma,
                        analysis->preverb,
                        analysis->crasis[0] != 0,&reading)) continue;
      reading.cost=foreign_cost(language,style,analysis->dialect);
      for(j=0;j<*count;j++)
        if(!memcmp(readings[j].marks,reading.marks,sizeof reading.marks) &&
           !memcmp(readings[j].apart,reading.apart,sizeof reading.apart) &&
           readings[j].closed_prefix == reading.closed_prefix &&
           readings[j].capital == reading.capital) break;
      if(j == *count) readings[(*count)++]=reading;
      else if(reading.cost < readings[j].cost) readings[j].cost=reading.cost;
    }
    morpheus_result_free(result);
  }
  if(!*count) {
    prosody_unknown_reading(word,readings);
    *count=1;
  }
  *count=prosody_compare(language,word,readings,*count,PROSODY_READINGS);
  return(MORPHEUS_OK);
}

/* Whether the text has more words, or more vowels, than any verse: two letters
 * to a syllable at most, or nearly. */
static int exceeds_verse(prosody_language language, const reading_of_text *text)
{
  size_t words=0;
  size_t vowels=0;
  size_t i;
  for(i=0;i<text->word_count;i++) {
    const size_t count=count_vowels(language,text->words+i);
    words+=count > 0;
    vowels+=count;
  }
  return(words > VERSE_WORDS || vowels > 2*VERSE_NUCLEI);
}

static morpheus_status read_words(morpheus_context *context,
                                  prosody_language language,
                                  prosody_style style, int spelling_only,
                                  reading_of_text *text)
{
  size_t i;
  size_t next_lead=0;            /* first of the voiceless words before */

  if(!text->word_count) return(MORPHEUS_OK);
  text->sounding=calloc(text->word_count,sizeof *text->sounding);
  text->places=calloc(text->word_count,sizeof *text->places);
  if(!text->sounding || !text->places) return(MORPHEUS_NO_MEMORY);
  for(i=0;i<text->word_count;i++) {
    const prosody_word *word=text->words+i;
    prosody_reading readings[PROSODY_READINGS];
    verse_word *sounding=text->sounding+text->sounding_count;
    char lead[16];
    size_t lead_length=0;
    size_t tail=0;
    size_t count;
    size_t j;
    morpheus_status status;

    if(!has_vowel(language,word)) continue;
    for(j=next_lead;j<i;j++) {
      size_t letter;
      if(text->words[j].aphaeresis && text->sounding_count) continue;
      for(letter=0;letter<text->words[j].count;letter++)
        if(lead_length+1 < sizeof lead)
          lead[lead_length++]=text->words[j].letters[letter];
    }
    lead[lead_length]=0;
    for(j=i+1;j<text->word_count && !has_vowel(language,text->words+j) &&
        text->words[j].aphaeresis;j++) tail+=text->words[j].count;
    next_lead=i+1;
    status=read_word(context,language,style,word,spelling_only,readings,
                     &count);
    if(status != MORPHEUS_OK) return(status);
    sounding->variants=calloc(count,sizeof *sounding->variants);
    if(!sounding->variants) return(MORPHEUS_NO_MEMORY);
    text->places[text->sounding_count++]=i;
    for(j=0;j<count;j++) {
      prosody_variant *variant=sounding->variants+sounding->count;
      size_t other;
      prosody_syllabify(language,style,word,readings+j,lead,tail,variant);
      for(other=0;other<sounding->count;other++)
        if(!memcmp(sounding->variants+other,variant,sizeof *variant)) break;
      if(other == sounding->count && variant->count) sounding->count++;
      else memset(variant,0,sizeof *variant);
    }
    if(!sounding->count) {
      /* Every vowel of the word was taken for a consonant. */
      text->sounding_count--;
      free(sounding->variants);
      sounding->variants=NULL;
    }
  }
  return(MORPHEUS_OK);
}

static morpheus_scansion_result *create_result(size_t count)
{
  morpheus_scansion_result *result=calloc(1,sizeof *result);
  if(!result) return(NULL);
  if(count) {
    result->scansions=calloc(count,sizeof *result->scansions);
    if(!result->scansions) {
      free(result);
      return(NULL);
    }
  }
  result->count=count;
  return(result);
}

static morpheus_evidence public_evidence(uint8_t reason)
{
  switch(reason) {
  case PROSODY_BY_TEXT: return(MORPHEUS_EVIDENCE_TEXT);
  case PROSODY_BY_SPELLING: return(MORPHEUS_EVIDENCE_SPELLING);
  case PROSODY_BY_ACCENT: return(MORPHEUS_EVIDENCE_ACCENT);
  case PROSODY_BY_MARK: return(MORPHEUS_EVIDENCE_MARKED);
  case PROSODY_BY_SILENCE: return(MORPHEUS_EVIDENCE_UNMARKED);
  default: return(MORPHEUS_EVIDENCE_NONE);
  }
}

static void place_syllable(morpheus_syllable *syllable,
                           const prosody_word *word, size_t word_index,
                           const prosody_nucleus *first,
                           const prosody_nucleus *last)
{
  syllable->struct_size=sizeof *syllable;
  syllable->word=(uint32_t)word_index;
  syllable->word_offset=(uint32_t)word->start;
  syllable->word_length=(uint32_t)(word->end-word->start);
  syllable->offset=(uint32_t)word->offsets[first->first];
  syllable->length=(uint32_t)(word->ends[last->last]-
                              word->offsets[first->first]);
}

/* Whether the consonants after the vowel close its syllable for certain, or
 * may. */
static prosody_closure closure_after(const prosody_variant *variant,
                                     size_t index, prosody_onset next)
{
  if(index+1 < variant->count)
    return((prosody_closure)variant->nuclei[index].closure);
  if(variant->elided && prosody_before_vowel(next))
    return((prosody_closure)variant->coda_closure);
  if(variant->coda >= 2) return(PROSODY_CLOSED);
  if(next == PROSODY_BEFORE_EST && (!variant->coda || variant->final_m))
    return(PROSODY_CLOSED);
  if(variant->final_double &&
     (prosody_before_vowel(next) || next == PROSODY_BEFORE_EST))
    return(PROSODY_GLIDE);      /* hic and hoc, as if two consonants */
  if(prosody_before_vowel(next) || next == PROSODY_BEFORE_EST)
    return(variant->coda && !variant->final_m ? PROSODY_ONE_CONSONANT :
                                                PROSODY_NO_CONSONANT);
  if(next == PROSODY_BEFORE_NOTHING)
    return(variant->coda ? PROSODY_ONE_CONSONANT : PROSODY_NO_CONSONANT);
  if(variant->coda) return(PROSODY_CLOSED);
  switch(next) {
  case PROSODY_BEFORE_STOP_AND_LIQUID: return(PROSODY_STOP_AND_LIQUID);
  case PROSODY_BEFORE_VOICED_AND_LIQUID: return(PROSODY_VOICED_AND_LIQUID);
  case PROSODY_BEFORE_CLUSTER:
  case PROSODY_BEFORE_S_CLUSTER: return(PROSODY_CLOSED);
  default: return(PROSODY_ONE_CONSONANT);
  }
}

/* What the words alone tell of a vowel. */
static void judge_vowel(morpheus_syllable *syllable,
                        const prosody_nucleus *nucleus,
                        prosody_closure closure)
{
  syllable->evidence=(uint32_t)public_evidence(nucleus->reason);
  if(nucleus->long_cost < nucleus->short_cost)
    syllable->quantity=MORPHEUS_QUANTITY_LONG;
  else if(nucleus->long_cost > nucleus->short_cost)
    syllable->quantity=MORPHEUS_QUANTITY_SHORT;
  else if(nucleus->reason == PROSODY_BY_MARK)
    syllable->evidence=MORPHEUS_EVIDENCE_READINGS;        /* mihi, illius */
  /* The data often leave a long vowel unmarked in a closed syllable, which is
   * heavy anyway; and an unknown word tells nothing. */
  if(nucleus->reason == PROSODY_BY_NOTHING ||
     (nucleus->reason == PROSODY_BY_SILENCE && closure == PROSODY_CLOSED))
    syllable->quantity=MORPHEUS_QUANTITY_UNKNOWN;
}

/* A last vowel kept before the next word; what is left of an elided word ends
 * with the vowel before the lost one. */
static int in_hiatus(const prosody_variant *variant, size_t index,
                     prosody_closure closure, prosody_onset next)
{
  return(closure == PROSODY_NO_CONSONANT && index+1 == variant->count &&
         !variant->elided && prosody_before_vowel(next));
}

static int is_long(const prosody_nucleus *nucleus)
{
  return(nucleus->long_cost < nucleus->short_cost);
}

/* What the weight that the meter wants adds to it. */
static void explain_weight(morpheus_syllable *syllable,
                           const prosody_nucleus *nucleus,
                           prosody_closure closure)
{
  const int heavy=syllable->weight == MORPHEUS_WEIGHT_HEAVY;
  const int weak=nucleus->reason >= PROSODY_BY_SILENCE ||
                 nucleus->long_cost == nucleus->short_cost;
  const int long_vowel=is_long(nucleus);

  if(closure == PROSODY_STOP_AND_LIQUID ||
     closure == PROSODY_VOICED_AND_LIQUID)
    syllable->flags|=MORPHEUS_SYLLABLE_STOP_AND_LIQUID;
  if(closure == PROSODY_CLOSED && heavy)
    syllable->flags|=MORPHEUS_SYLLABLE_CLOSED;
  if(heavy) {
    if(closure == PROSODY_CLOSED || (long_vowel && !weak)) return;
    if(closure >= PROSODY_STOP_AND_LIQUID) {
      if(!long_vowel) syllable->flags|=MORPHEUS_SYLLABLE_CLOSED;
      return;
    }
    if(weak) {
      syllable->quantity=MORPHEUS_QUANTITY_LONG;
      syllable->evidence=MORPHEUS_EVIDENCE_METER;
    } else syllable->flags|=MORPHEUS_SYLLABLE_LENGTHENED;
    return;
  }
  if(closure == PROSODY_CLOSED) {
    /* Before *za/kunqos and *ska/mandros. */
    syllable->flags|=MORPHEUS_SYLLABLE_SHORTENED;
    return;
  }
  if(weak) {
    if(long_vowel || nucleus->long_cost == nucleus->short_cost ||
       nucleus->reason == PROSODY_BY_NOTHING) {
      syllable->quantity=MORPHEUS_QUANTITY_SHORT;
      syllable->evidence=MORPHEUS_EVIDENCE_METER;
    }
    return;
  }
  if(long_vowel)
    syllable->flags|=closure == PROSODY_NO_CONSONANT ?
        MORPHEUS_SYLLABLE_CORREPTION : MORPHEUS_SYLLABLE_SHORTENED;
}

static int same_vowels(const prosody_variant *a, const prosody_variant *b)
{
  size_t i;
  if(a->count != b->count || a->onset != b->onset) return(0);
  for(i=0;i<a->count;i++)
    if(a->nuclei[i].first != b->nuclei[i].first ||
       a->nuclei[i].last != b->nuclei[i].last ||
       (a->nuclei[i].merge_cost < a->nuclei[i].split_cost) !=
           (b->nuclei[i].merge_cost < b->nuclei[i].split_cost)) return(0);
  return(1);
}

/* Whether readings that divide the word alike give a vowel two quantities. */
static int readings_differ(const verse_word *word,
                           const prosody_variant *chosen, size_t index)
{
  size_t i;
  for(i=0;i<word->count;i++)
    if(same_vowels(chosen,word->variants+i) &&
       is_long(&word->variants[i].nuclei[index]) !=
           is_long(&chosen->nuclei[index])) return(1);
  return(0);
}

/* Two vowels in one syllable: a diphthong that the spelling leaves in doubt, or
 * a synizesis, for which there is no evidence but the meter. */
static void join_vowels(morpheus_syllable *syllable,
                        const prosody_nucleus *first, prosody_closure closure)
{
  const int light=syllable->weight == MORPHEUS_WEIGHT_LIGHT;

  syllable->quantity=MORPHEUS_QUANTITY_LONG;
  if(first->split_cost) syllable->evidence=MORPHEUS_EVIDENCE_SPELLING;
  else {
    syllable->flags|=MORPHEUS_SYLLABLE_SYNIZESIS;
    syllable->evidence=MORPHEUS_EVIDENCE_METER;
    if(light) syllable->quantity=MORPHEUS_QUANTITY_UNKNOWN;
  }
  if(closure == PROSODY_CLOSED && syllable->weight == MORPHEUS_WEIGHT_HEAVY)
    syllable->flags|=MORPHEUS_SYLLABLE_CLOSED;
  if(light && (first->split_cost || closure == PROSODY_NO_CONSONANT))
    syllable->flags|=closure == PROSODY_NO_CONSONANT ?
        MORPHEUS_SYLLABLE_CORREPTION : MORPHEUS_SYLLABLE_SHORTENED;
}

static morpheus_status fill_verse(scansion *destination, uint32_t meter,
                                  const reading_of_text *text,
                                  const verse_scansion *source)
{
  size_t vowel=0;
  size_t count=0;
  size_t i;

  destination->syllables=calloc(source->count,sizeof(morpheus_syllable));
  if(!destination->syllables) return(MORPHEUS_NO_MEMORY);
  for(i=0;i<text->sounding_count;i++) {
    const prosody_variant *variant=
        text->sounding[i].variants+source->variants[i];
    const prosody_onset next=i+1 < text->sounding_count ?
        (prosody_onset)text->sounding[i+1].variants[source->variants[i+1]].onset
        : PROSODY_BEFORE_NOTHING;
    const prosody_word *word=text->words+text->places[i];
    size_t j;
    for(j=0;j<variant->count;j++) {
      const prosody_nucleus *first=&variant->nuclei[j];
      const prosody_nucleus *nucleus=first;
      morpheus_syllable *syllable=destination->syllables+count++;
      const int merged=source->fates[vowel] == VERSE_MERGED;
      prosody_closure closure;
      if(merged) {
        nucleus=&variant->nuclei[++j];
        vowel++;
      }
      place_syllable(syllable,word,text->places[i],first,nucleus);
      closure=closure_after(variant,j,next);
      judge_vowel(syllable,nucleus,closure);
      syllable->foot=source->feet[vowel];
      if(source->fates[vowel] == VERSE_HEAVY)
        syllable->weight=MORPHEUS_WEIGHT_HEAVY;
      else if(source->fates[vowel] == VERSE_LIGHT)
        syllable->weight=MORPHEUS_WEIGHT_LIGHT;
      if(merged) join_vowels(syllable,first,closure);
      else if(readings_differ(text->sounding+i,variant,j) &&
              (closure == PROSODY_CLOSED ||
               source->fates[vowel] >= VERSE_DROPPED)) {
        /* The verse chose a reading, but not for this vowel. */
        syllable->quantity=MORPHEUS_QUANTITY_UNKNOWN;
        syllable->evidence=MORPHEUS_EVIDENCE_READINGS;
      }
      switch(source->fates[vowel]) {
      case VERSE_DROPPED:
        syllable->flags|=variant->joins && j+1 == variant->count &&
            variant->nuclei[j].long_cost < variant->nuclei[j].short_cost ?
            MORPHEUS_SYLLABLE_SYNIZESIS|MORPHEUS_SYLLABLE_ELIDED :
            MORPHEUS_SYLLABLE_ELIDED;
        break;
      case VERSE_LOST:
        syllable->flags|=MORPHEUS_SYLLABLE_PRODELISION|
                         MORPHEUS_SYLLABLE_ELIDED;
        break;
      case VERSE_FREE:
        syllable->weight=MORPHEUS_WEIGHT_EITHER;
        syllable->flags|=MORPHEUS_SYLLABLE_VERSE_END;
        break;
      default:
        if(!merged) explain_weight(syllable,nucleus,closure);
        if(in_hiatus(variant,j,closure,next))
          syllable->flags|=MORPHEUS_SYLLABLE_HIATUS;
        break;
      }
      vowel++;
    }
  }
  destination->summary.struct_size=sizeof destination->summary;
  destination->summary.meter=meter;
  destination->summary.penalty=(uint32_t)(source->cost > 0 ? source->cost : 0);
  destination->summary.syllable_count=(uint32_t)count;
  destination->summary.word_count=(uint32_t)text->word_count;
  return(MORPHEUS_OK);
}

static morpheus_status scan_verse(prosody_language language, uint32_t meter,
                                  const reading_of_text *text, size_t limit,
                                  morpheus_scansion_result **result)
{
  verse_scansion found[VERSE_SCANSIONS];
  morpheus_scansion_result *owned;
  size_t count;
  size_t i;

  if(verse_fit(language,(meter_kind)meter,text->sounding,text->sounding_count,
               GREATEST_PENALTY,limit,found,&count) != VERSE_OK)
    return(MORPHEUS_NO_MEMORY);
  owned=create_result(count);
  if(!owned) return(MORPHEUS_NO_MEMORY);
  for(i=0;i<count;i++) {
    const morpheus_status status=fill_verse(owned->scansions+i,meter,text,
                                            found+i);
    if(status != MORPHEUS_OK) {
      morpheus_scansion_result_free(owned);
      return(status);
    }
  }
  *result=owned;
  return(MORPHEUS_OK);
}

/* The reading whose division into syllables is the likeliest, and the most
 * frequent one. */
static const prosody_variant *plain_variant(const verse_word *word)
{
  const prosody_variant *best=word->variants;
  size_t best_support=0;
  size_t i;
  for(i=0;i<word->count;i++) {
    const prosody_variant *variant=word->variants+i;
    size_t support=0;
    size_t j;
    for(j=0;j<word->count;j++)
      support+=(size_t)same_vowels(variant,word->variants+j);
    if(variant->cost < best->cost ||
       (variant->cost == best->cost && support > best_support)) {
      best=variant;
      best_support=support;
    }
  }
  return(best);
}

static int least(int a, int b)
{
  return(a < b ? a : b);
}

static void scan_plain_word(prosody_language language,
                            const reading_of_text *text, size_t index,
                            morpheus_syllable *syllables, size_t *count)
{
  const verse_word *word=text->sounding+index;
  const prosody_word *written=text->words+text->places[index];
  const prosody_variant *chosen=plain_variant(word);
  const prosody_variant *previous=
      index ? plain_variant(text->sounding+index-1) : NULL;
  const prosody_onset next=index+1 < text->sounding_count ?
      (prosody_onset)plain_variant(text->sounding+index+1)->onset :
      PROSODY_BEFORE_NOTHING;
  size_t i;

  for(i=0;i<chosen->count;i++) {
    const prosody_nucleus *first=&chosen->nuclei[i];
    const int merged=i+1 < chosen->count &&
                     first->merge_cost < first->split_cost;
    const size_t at=merged ? i+1 : i;
    const prosody_nucleus *nucleus=&chosen->nuclei[at];
    const prosody_closure closure=closure_after(chosen,at,next);
    morpheus_syllable *syllable=syllables+(*count)++;
    prosody_costs costs={PROSODY_NEVER,PROSODY_NEVER,PROSODY_NEVER};
    size_t j;

    place_syllable(syllable,written,text->places[index],first,nucleus);
    judge_vowel(syllable,nucleus,closure);
    for(j=0;j<word->count;j++) {
      const prosody_variant *variant=word->variants+j;
      prosody_costs each;
      if(!same_vowels(chosen,variant)) continue;
      each=at+1 < variant->count ?
          prosody_inner_costs(language,PROSODY_PLAIN,variant,at) :
          prosody_final_costs(language,PROSODY_PLAIN,variant,next);
      if(merged) each=verse_merged_costs(language,variant,i,each);
      costs.heavy=least(costs.heavy,each.heavy);
      costs.light=least(costs.light,each.light);
      costs.dropped=least(costs.dropped,each.dropped);
    }
    if(merged) {
      join_vowels(syllable,first,closure);
      i=at;
    } else if(readings_differ(word,chosen,at)) {
      syllable->quantity=MORPHEUS_QUANTITY_UNKNOWN;
      syllable->evidence=MORPHEUS_EVIDENCE_READINGS;
    }
    if(i == 0 && prosody_loses_first(chosen,previous)) {
      syllable->flags|=MORPHEUS_SYLLABLE_PRODELISION|MORPHEUS_SYLLABLE_ELIDED;
      continue;
    }
    if(costs.dropped < costs.heavy && costs.dropped < costs.light) {
      syllable->flags|=MORPHEUS_SYLLABLE_ELIDED;
      continue;
    }
    if(closure == PROSODY_STOP_AND_LIQUID ||
       closure == PROSODY_VOICED_AND_LIQUID)
      syllable->flags|=MORPHEUS_SYLLABLE_STOP_AND_LIQUID;
    if(in_hiatus(chosen,at,closure,next))
      syllable->flags|=MORPHEUS_SYLLABLE_HIATUS;
    if(costs.light-costs.heavy >= PLAIN_MARGIN) {
      syllable->weight=MORPHEUS_WEIGHT_HEAVY;
      if(closure == PROSODY_CLOSED ||
         (closure >= PROSODY_STOP_AND_LIQUID && !merged &&
          !is_long(nucleus)))
        syllable->flags|=MORPHEUS_SYLLABLE_CLOSED;
    } else if(costs.heavy-costs.light >= PLAIN_MARGIN)
      syllable->weight=MORPHEUS_WEIGHT_LIGHT;
    else syllable->weight=MORPHEUS_WEIGHT_EITHER;
  }
}

static morpheus_status scan_plain(prosody_language language,
                                  const reading_of_text *text,
                                  morpheus_scansion_result **result)
{
  morpheus_scansion_result *owned=create_result(text->sounding_count ? 1 : 0);
  size_t vowels=0;
  size_t count=0;
  size_t i;

  if(!owned) return(MORPHEUS_NO_MEMORY);
  *result=owned;
  if(!text->sounding_count) return(MORPHEUS_OK);
  for(i=0;i<text->sounding_count;i++)
    vowels+=plain_variant(text->sounding+i)->count;
  owned->scansions[0].syllables=calloc(vowels,sizeof(morpheus_syllable));
  if(!owned->scansions[0].syllables) {
    morpheus_scansion_result_free(owned);
    *result=NULL;
    return(MORPHEUS_NO_MEMORY);
  }
  for(i=0;i<text->sounding_count;i++)
    scan_plain_word(language,text,i,owned->scansions[0].syllables,&count);
  owned->scansions[0].summary.struct_size=sizeof(morpheus_scansion);
  owned->scansions[0].summary.meter=MORPHEUS_METER_NONE;
  owned->scansions[0].summary.syllable_count=(uint32_t)count;
  owned->scansions[0].summary.word_count=(uint32_t)text->word_count;
  return(MORPHEUS_OK);
}

static morpheus_status read_options(const morpheus_scansion_options *options,
                                    uint32_t *meter, int *spelling_only,
                                    size_t *limit)
{
  *meter=MORPHEUS_METER_NONE;
  *spelling_only=0;
  *limit=(size_t)MORPHEUS_SCANSION_DEFAULT_LIMIT;
  if(!options) return(MORPHEUS_OK);
  if(options->version != MORPHEUS_SCANSION_OPTIONS_VERSION ||
     options->struct_size < sizeof *options) return(MORPHEUS_ABI_MISMATCH);
  if(options->meter > MORPHEUS_METER_IAMBIC_TRIMETER ||
     (options->flags & ~MORPHEUS_SCANSION_SPELLING_ONLY) ||
     options->result_limit > MORPHEUS_SCANSION_MAX_LIMIT)
    return(MORPHEUS_INVALID_ARGUMENT);
  *meter=options->meter;
  *spelling_only=!!(options->flags & MORPHEUS_SCANSION_SPELLING_ONLY);
  if(options->result_limit) *limit=(size_t)options->result_limit;
  return(MORPHEUS_OK);
}

morpheus_status morpheus_scan(
    morpheus_context *context, const uint8_t *text, size_t length,
    const morpheus_scansion_options *options, morpheus_scansion_result **result)
{
  reading_of_text words;
  prosody_language language;
  morpheus_status status;
  uint32_t meter;
  int spelling_only;
  size_t limit;

  if(!context || !text || !result) return(MORPHEUS_INVALID_ARGUMENT);
  *result=NULL;
  status=read_options(options,&meter,&spelling_only,&limit);
  if(status != MORPHEUS_OK) return(status);
  if(context->language == GREEK) language=PROSODY_GREEK;
  else if(context->language == LATIN) language=PROSODY_LATIN;
  else return(MORPHEUS_INVALID_ARGUMENT);
  if(length > MORPHEUS_SCANSION_TEXT_CAPACITY) return(MORPHEUS_INPUT_TOO_LONG);
  memset(&words,0,sizeof words);
  status=split_text(language,(const char *)text,length,&words);
  if(status == MORPHEUS_OK && meter && exceeds_verse(language,&words)) {
    /* Do not analyze the words for nothing. */
    free_text(&words);
    *result=create_result(0);
    return(*result ? MORPHEUS_OK : MORPHEUS_NO_MEMORY);
  }
  if(status == MORPHEUS_OK)
    status=read_words(context,language,
                      meter ? meter_style((meter_kind)meter) : PROSODY_PLAIN,
                      spelling_only,&words);
  if(status == MORPHEUS_OK)
    status=meter ? scan_verse(language,meter,&words,limit,result) :
                   scan_plain(language,&words,result);
  free_text(&words);
  return(status);
}

size_t morpheus_scansion_result_count(const morpheus_scansion_result *result)
{
  return(result ? result->count : 0);
}

morpheus_status morpheus_scansion_result_copy(
    const morpheus_scansion_result *result, size_t index, void *buffer,
    size_t buffer_size)
{
  if(!result || !buffer) return(MORPHEUS_INVALID_ARGUMENT);
  if(index >= result->count) return(MORPHEUS_OUT_OF_RANGE);
  if(buffer_size < sizeof(morpheus_scansion))
    return(MORPHEUS_BUFFER_TOO_SMALL);
  memcpy(buffer,&result->scansions[index].summary,sizeof(morpheus_scansion));
  return(MORPHEUS_OK);
}

morpheus_status morpheus_scansion_result_get(
    const morpheus_scansion_result *result, size_t index,
    morpheus_scansion *scansion)
{
  return(morpheus_scansion_result_copy(result,index,scansion,sizeof *scansion));
}

morpheus_status morpheus_scansion_result_copy_syllable(
    const morpheus_scansion_result *result, size_t index, size_t syllable_index,
    void *buffer, size_t buffer_size)
{
  if(!result || !buffer) return(MORPHEUS_INVALID_ARGUMENT);
  if(index >= result->count ||
     syllable_index >= result->scansions[index].summary.syllable_count)
    return(MORPHEUS_OUT_OF_RANGE);
  if(buffer_size < sizeof(morpheus_syllable))
    return(MORPHEUS_BUFFER_TOO_SMALL);
  memcpy(buffer,result->scansions[index].syllables+syllable_index,
         sizeof(morpheus_syllable));
  return(MORPHEUS_OK);
}

morpheus_status morpheus_scansion_result_syllable(
    const morpheus_scansion_result *result, size_t index, size_t syllable_index,
    morpheus_syllable *syllable)
{
  return(morpheus_scansion_result_copy_syllable(result,index,syllable_index,
                                            syllable,sizeof *syllable));
}

void morpheus_scansion_result_free(morpheus_scansion_result *result)
{
  size_t i;
  if(!result) return;
  for(i=0;i<result->count;i++) free(result->scansions[i].syllables);
  free(result->scansions);
  free(result);
}
