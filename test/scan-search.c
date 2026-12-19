// SPDX-License-Identifier: AGPL-3.0-or-later

/*
 * The search of verse_fit() against a plain enumeration: every reading of every
 * word, every weight, every elision and every synizesis. The rules are those of
 * the engine on both sides: what is checked is that the cheapest scansions are
 * found, all of them, at their price and in order.
 */

#include <assert.h>
#include <stdlib.h>
#include <string.h>

#include "../src/scan/verse.h"

#define BUDGET 3000
#define MOST_FOUND 4096

typedef struct {
  int cost;
  size_t count;
  char weights[VERSE_NUCLEI];
} answer;

typedef struct {
  prosody_language language;
  meter_kind meter;
  verse_word words[VERSE_WORDS];
  size_t word_count;
  size_t chosen[VERSE_WORDS];
  answer *found;
  size_t found_count;
} problem;

static unsigned long seed=1;

static int draw(int below)
{
  seed=(seed*1103515245ul+12345ul)&0x7ffffffful;
  return((int)(seed>>8)%below);
}

static const prosody_variant *variant_at(const problem *verse, size_t word)
{
  return(verse->words[word].variants+verse->chosen[word]);
}

static void record(problem *verse, const answer *path)
{
  size_t i;
  for(i=0;i<verse->found_count;i++) {
    answer *known=verse->found+i;
    if(known->count != path->count ||
       memcmp(known->weights,path->weights,path->count)) continue;
    if(path->cost < known->cost) known->cost=path->cost;
    return;
  }
  assert(verse->found_count < MOST_FOUND);
  verse->found[verse->found_count++]=*path;
}

/* Whether nothing is heard after the last vowel of this word. */
static int is_last_heard(const problem *verse, size_t word)
{
  if(word+1 == verse->word_count) return(1);
  return(word+2 == verse->word_count &&
         variant_at(verse,word+1)->count == 1 &&
         prosody_loses_first(variant_at(verse,word+1),variant_at(verse,word)));
}

static void enumerate(problem *verse, answer path, size_t word, size_t vowel,
                      int state, int heard);

static void syllable(problem *verse, const answer *path, size_t word,
                     size_t vowel, int state, int heard, prosody_costs costs)
{
  const int last=vowel+1 == variant_at(verse,word)->count;
  int heavy;

  if(last && is_last_heard(verse,word)) {
    const meter_move move=meter_finish(verse->meter,verse->language,state);
    answer next=*path;
    if(move.state == METER_NO_STATE) return;
    next.cost+=move.cost+(costs.heavy < costs.light ? costs.heavy :
                                                      costs.light);
    if(word+1 < verse->word_count) next.cost+=variant_at(verse,word+1)->cost;
    next.weights[next.count++]='x';
    if(next.cost <= BUDGET) record(verse,&next);
    return;
  }
  for(heavy=0;heavy<2;heavy++) {
    meter_move moves[2];
    const size_t count=meter_read(verse->meter,verse->language,state,heavy,
                                  moves);
    size_t i;
    for(i=0;i<count;i++) {
      answer next=*path;
      next.cost+=moves[i].cost+(heavy ? costs.heavy : costs.light);
      next.weights[next.count++]=heavy ? '-' : 'u';
      enumerate(verse,next,word,vowel+1,moves[i].state,1);
    }
  }
  if(last) {
    answer next=*path;
    next.cost+=costs.dropped;
    enumerate(verse,next,word,vowel+1,state,heard);
  }
}

static prosody_costs costs_of(const problem *verse, size_t word, size_t vowel)
{
  const prosody_variant *variant=variant_at(verse,word);
  const prosody_style style=meter_style(verse->meter);
  if(vowel+1 < variant->count)
    return(prosody_inner_costs(verse->language,style,variant,vowel));
  return(prosody_final_costs(verse->language,style,variant,
      word+1 < verse->word_count ?
          (prosody_onset)variant_at(verse,word+1)->onset :
          PROSODY_BEFORE_NOTHING));
}

static void enumerate(problem *verse, answer path, size_t word, size_t vowel,
                      int state, int heard)
{
  const prosody_variant *variant;

  if(path.cost > BUDGET) return;
  variant=variant_at(verse,word);
  if(vowel == variant->count) {
    if(heard) {
      const meter_move move=meter_word_end(verse->meter,verse->language,state);
      path.cost+=move.cost;
      state=move.state;
    }
    if(++word == verse->word_count) return;
    path.cost+=variant_at(verse,word)->cost;
    vowel=0;
    heard=0;
    variant=variant_at(verse,word);
    if(path.cost > BUDGET) return;
  }
  if(!vowel && word &&
     prosody_loses_first(variant,variant_at(verse,word-1))) {
    enumerate(verse,path,word,vowel+1,state,heard);
    return;
  }
  {
    prosody_costs costs=costs_of(verse,word,vowel);
    if(vowel+1 < variant->count) {
      costs.heavy+=variant->nuclei[vowel].split_cost;
      costs.light+=variant->nuclei[vowel].split_cost;
    }
    syllable(verse,&path,word,vowel,state,heard,costs);
  }
  if(vowel+1 < variant->count &&
     variant->nuclei[vowel].merge_cost < PROSODY_NEVER)
    syllable(verse,&path,word,vowel+1,state,heard,
             verse_merged_costs(verse->language,variant,vowel,
                                costs_of(verse,word,vowel+1)));
}

static void every_reading(problem *verse, size_t word)
{
  if(word == verse->word_count) {
    answer start;
    memset(&start,0,sizeof start);
    start.cost=variant_at(verse,0)->cost;
    enumerate(verse,start,0,0,meter_start(verse->meter),0);
    return;
  }
  for(verse->chosen[word]=0;verse->chosen[word]<verse->words[word].count;
      verse->chosen[word]++) every_reading(verse,word+1);
}

static void invent_variant(prosody_variant *variant, size_t count, int coda,
                           int final_m, int latin, int est)
{
  size_t i;
  memset(variant,0,sizeof *variant);
  variant->count=count;
  variant->onset=(uint8_t)(1+draw(PROSODY_ONSET_COUNT-1));
  if(variant->onset == PROSODY_BEFORE_EST)
    variant->onset=PROSODY_BEFORE_VOWEL;
  if(est) variant->onset=PROSODY_BEFORE_EST;
  variant->coda=(uint8_t)coda;
  variant->final_m=(uint8_t)final_m;
  variant->joins=(uint8_t)(!latin && !coda && !draw(4));
  variant->cost=draw(3) ? 0 : draw(200);
  for(i=0;i<count;i++) {
    prosody_nucleus *nucleus=&variant->nuclei[i];
    nucleus->first=nucleus->last=(uint8_t)i;
    nucleus->closure=(uint8_t)draw(PROSODY_CLOSED+1);
    nucleus->long_cost=draw(3)*150;
    nucleus->short_cost=draw(3)*150+draw(9);
    nucleus->merge_cost=PROSODY_NEVER;
    if(i+1 < count && nucleus->closure == PROSODY_NO_CONSONANT) {
      nucleus->merge_cost=draw(500);
      nucleus->split_cost=draw(2) ? 0 : draw(300);
    }
  }
}

static int by_cost(const void *a, const void *b)
{
  const answer *first=a;
  const answer *second=b;
  return(first->cost-second->cost);
}

static int check_verse(problem *verse, size_t limit)
{
  verse_scansion got[VERSE_SCANSIONS];
  size_t count;
  size_t i;

  verse->found_count=0;
  every_reading(verse,0);
  qsort(verse->found,verse->found_count,sizeof *verse->found,by_cost);
  assert(verse_fit(verse->language,verse->meter,verse->words,
                   verse->word_count,BUDGET,limit,got,&count) == VERSE_OK);
  assert(count == (verse->found_count < limit ? verse->found_count : limit));
  for(i=0;i<count;i++) {
    size_t j;
    /* Equal costs may come in either order. */
    assert(got[i].cost == verse->found[i].cost);
    for(j=0;j<verse->found_count;j++) {
      size_t k;
      const answer *same=verse->found+j;
      if(same->cost != got[i].cost || same->count != got[i].weight_count)
        continue;
      for(k=0;k<same->count;k++)
        if(same->weights[k] != (got[i].weights[k] == VERSE_HEAVY ? '-' :
                                got[i].weights[k] == VERSE_LIGHT ? 'u' : 'x'))
          break;
      if(k == same->count) break;
    }
    assert(j < verse->found_count);
  }
  return(verse->found_count > 1);
}

int main(void)
{
  static const size_t longest[]={0,15,14,13};
  problem verse;
  int trial;
  int several=0;

  memset(&verse,0,sizeof verse);
  verse.found=malloc(MOST_FOUND*sizeof *verse.found);
  assert(verse.found);
  for(trial=0;trial<8000;trial++) {
    size_t vowels;
    size_t i;
    verse.language=draw(2) ? PROSODY_LATIN : PROSODY_GREEK;
    verse.meter=(meter_kind)(1+draw(3));
    vowels=11+(size_t)draw((int)longest[verse.meter]-10);
    verse.word_count=0;
    while(vowels) {
      verse_word *word=verse.words+verse.word_count;
      size_t count=1+(size_t)draw(4);
      const int est=verse.language == PROSODY_LATIN && verse.word_count &&
                    !draw(6);
      const int coda=est ? 2 : draw(3);
      const int final_m=coda == 1 && verse.language == PROSODY_LATIN &&
                        draw(2);
      if(est) count=1;
      if(count > vowels) count=vowels;
      vowels-=count;
      word->count=1+(size_t)draw(2);
      word->variants=calloc(word->count,sizeof *word->variants);
      assert(word->variants);
      for(i=0;i<word->count;i++)
        invent_variant(word->variants+i,count,coda,final_m,
                       verse.language == PROSODY_LATIN,est);
      verse.word_count++;
    }
    several+=check_verse(&verse,1+(size_t)draw(VERSE_SCANSIONS));
    for(i=0;i<verse.word_count;i++) free(verse.words[i].variants);
  }
  free(verse.found);
  /* The verses must not be trivial. */
  assert(several > 1000);
  return(0);
}
