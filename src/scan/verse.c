// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Antoine Boquet

#include "verse.h"

#include <stdlib.h>
#include <string.h>

/*
 * Words are read from left to right. What is known after some of them is the
 * state of the meter and, because the last syllable of a word depends on the
 * beginning of the next, how the next word must begin. For each such pair the
 * cheapest scansions are kept, as many as the caller wants: no other can be
 * part of the answer.
 */

#define PLACES (METER_STATE_COUNT*PROSODY_ONSET_COUNT)

typedef struct {
  size_t kept[PLACES];
  verse_scansion *scansions;     /* PLACES rows of `width` */
  size_t width;
} board;

typedef struct {
  prosody_language language;
  meter_kind meter;
  prosody_style style;
  const verse_word *words;
  size_t word_count;
  int budget;
  board *next;
  /* The word being read. */
  const prosody_variant *variant;
  prosody_onset following;
  size_t word;
  int lost;                      /* its first vowel is */
} reader;

static int same(const verse_scansion *a, const verse_scansion *b)
{
  return(a->weight_count == b->weight_count &&
         !memcmp(a->weights,b->weights,a->weight_count));
}

static int before(const verse_scansion *a, const verse_scansion *b)
{
  if(a->cost != b->cost) return(a->cost < b->cost);
  if(a->count != b->count) return(a->count < b->count);
  return(memcmp(a->fates,b->fates,a->count) < 0);
}

/* Insert into a row of the best, where no two have the same weights. */
static void keep(verse_scansion *row, size_t *kept, size_t width,
                 const verse_scansion *candidate)
{
  size_t i;
  size_t place;

  for(i=0;i<*kept;i++) {
    if(!same(row+i,candidate)) continue;
    if(!before(candidate,row+i)) return;
    memmove(row+i,row+i+1,(*kept-i-1)*sizeof *row);
    (*kept)--;
    break;
  }
  for(place=0;place<*kept && !before(candidate,row+place);place++);
  if(place == width) return;
  if(*kept < width) (*kept)++;
  memmove(row+place+1,row+place,(*kept-place-1)*sizeof *row);
  row[place]=*candidate;
}

static void reach(reader *reading, verse_scansion *path, int state)
{
  const size_t place=(size_t)state*PROSODY_ONSET_COUNT+
                     (size_t)reading->following;
  keep(reading->next->scansions+place*reading->next->width,
       reading->next->kept+place,reading->next->width,path);
}

static void set_fate(verse_scansion *path, size_t at, verse_fate fate,
                     unsigned foot)
{
  path->fates[at]=(uint8_t)fate;
  path->feet[at]=(uint8_t)foot;
}

prosody_costs verse_merged_costs(prosody_language language,
                                 const prosody_variant *variant, size_t first,
                                 prosody_costs second)
{
  const prosody_nucleus *nucleus=&variant->nuclei[first];
  prosody_costs costs=second;

  if(language == PROSODY_LATIN && nucleus->split_cost) {
    /* A diphthong after all. */
    costs.heavy=0;
    costs.light=900;
  } else if(costs.heavy > 100) costs.heavy=100;
  costs.heavy+=nucleus->merge_cost;
  costs.light+=nucleus->merge_cost;
  if(costs.dropped < PROSODY_NEVER) costs.dropped+=nucleus->merge_cost;
  return(costs);
}

static prosody_costs costs_at(const reader *reading, size_t index)
{
  const prosody_variant *variant=reading->variant;
  return(index+1 < variant->count ?
         prosody_inner_costs(reading->language,reading->style,variant,index) :
         prosody_final_costs(reading->language,reading->style,variant,
                             reading->following));
}

static void walk(reader *reading, const verse_scansion *path, size_t index,
                 int state, int sounded);

static void end_word(reader *reading, verse_scansion *path, int state,
                     int sounded)
{
  if(sounded) {
    const meter_move move=meter_word_end(reading->meter,reading->language,
                                         state);
    path->cost+=move.cost;
    state=move.state;
  }
  reach(reading,path,state);
}

/* Whether the last syllable of this word is that of the verse: nothing is heard
 * after it but, perhaps, a last est that has lost its vowel. */
static int closes_verse(const reader *reading)
{
  const size_t after=reading->word+1;
  if(after == reading->word_count) return(1);
  return(after+1 == reading->word_count &&
         reading->following == PROSODY_BEFORE_EST &&
         (!reading->variant->coda || reading->variant->final_m));
}

/* The syllable that ends with the vowel `index`, and begins `merged` before. */
static void take(reader *reading, const verse_scansion *path, size_t index,
                 size_t merged, int state, int sounded, prosody_costs costs)
{
  const int last_of_word=index+1 == reading->variant->count;
  const int last_of_verse=last_of_word && closes_verse(reading);
  const size_t at=path->count+merged;
  verse_scansion next;
  int heavy;

  if(at+1 > VERSE_NUCLEI) return;
  for(heavy=0;heavy<2;heavy++) {
    const int cost=heavy ? costs.heavy : costs.light;
    meter_move moves[2];
    size_t count;
    size_t i;

    if(cost >= PROSODY_NEVER) continue;
    if(last_of_verse) {
      /* Of either weight: one answer, at the cost of the likelier. */
      if(heavy != (costs.heavy <= costs.light)) continue;
      moves[0]=meter_finish(reading->meter,reading->language,state);
      count=moves[0].state == METER_NO_STATE ? 0 : 1;
    } else count=meter_read(reading->meter,reading->language,state,heavy,
                            moves);
    for(i=0;i<count;i++) {
      next=*path;
      next.cost+=moves[i].cost+cost;
      /* Costs only grow: without this, a run of vowels would be divided in
       * every way. */
      if(next.cost > reading->budget) continue;
      next.weights[next.weight_count++]=
          (uint8_t)(last_of_verse ? VERSE_FREE :
                    heavy ? VERSE_HEAVY : VERSE_LIGHT);
      if(merged) set_fate(&next,path->count,VERSE_MERGED,moves[i].foot);
      set_fate(&next,at,last_of_verse ? VERSE_FREE :
                   heavy ? VERSE_HEAVY : VERSE_LIGHT,moves[i].foot);
      next.count=at+1;
      if(last_of_verse) reach(reading,&next,moves[i].state);
      else if(last_of_word) end_word(reading,&next,moves[i].state,1);
      else walk(reading,&next,index+1,moves[i].state,1);
    }
  }
  if(last_of_word && !last_of_verse && costs.dropped < PROSODY_NEVER) {
    next=*path;
    next.cost+=costs.dropped;
    if(next.cost > reading->budget) return;
    if(merged) set_fate(&next,path->count,VERSE_MERGED,0);
    set_fate(&next,at,VERSE_DROPPED,0);
    next.count=at+1;
    end_word(reading,&next,state,sounded);
  }
}

static void walk(reader *reading, const verse_scansion *path, size_t index,
                 int state, int sounded)
{
  const prosody_variant *variant=reading->variant;
  const prosody_nucleus *nucleus=&variant->nuclei[index];

  if(path->count+1 > VERSE_NUCLEI) return;
  if(index == 0 && reading->lost) {
    verse_scansion next=*path;
    set_fate(&next,path->count,VERSE_LOST,0);
    next.count++;
    if(index+1 < variant->count) walk(reading,&next,index+1,state,sounded);
    else if(reading->word+1 < reading->word_count)
      end_word(reading,&next,state,sounded);
    else reach(reading,&next,state);
    return;
  }
  {
    prosody_costs costs=costs_at(reading,index);
    if(index+1 < variant->count && costs.heavy < PROSODY_NEVER)
      costs.heavy+=nucleus->split_cost;
    if(index+1 < variant->count && costs.light < PROSODY_NEVER)
      costs.light+=nucleus->split_cost;
    take(reading,path,index,0,state,sounded,costs);
  }
  if(index+1 < variant->count && nucleus->merge_cost < PROSODY_NEVER)
    take(reading,path,index+1,1,state,sounded,
         verse_merged_costs(reading->language,variant,index,
                            costs_at(reading,index+1)));
}

static int begins_like(const verse_word *words, size_t count, size_t word,
                       prosody_onset onset)
{
  size_t i;
  if(word == count) return(onset == PROSODY_BEFORE_NOTHING);
  for(i=0;i<words[word].count;i++)
    if(words[word].variants[i].onset == onset) return(1);
  return(0);
}

static board *create_board(size_t width)
{
  board *created=calloc(1,sizeof *created);
  if(!created) return(NULL);
  created->width=width;
  created->scansions=malloc(PLACES*width*sizeof *created->scansions);
  if(!created->scansions) {
    free(created);
    return(NULL);
  }
  return(created);
}

static void free_board(board *old)
{
  if(!old) return;
  free(old->scansions);
  free(old);
}

static void read_word(reader *reading, const board *now)
{
  const verse_word *word=reading->words+reading->word;
  int state;

  for(state=0;state<METER_STATE_COUNT;state++) {
    size_t i;
    for(i=0;i<word->count;i++) {
      const prosody_variant *variant=word->variants+i;
      const size_t place=(size_t)state*PROSODY_ONSET_COUNT+variant->onset;
      size_t kept;
      for(kept=0;kept<now->kept[place];kept++) {
        const verse_scansion *path=now->scansions+place*now->width+kept;
        verse_scansion start=*path;
        int following;
        const prosody_variant *previous=reading->word ?
            reading->words[reading->word-1].variants+
                path->variants[reading->word-1] : NULL;
        start.cost+=variant->cost;
        if(start.cost > reading->budget) continue;
        start.variants[reading->word]=(uint8_t)i;
        reading->variant=variant;
        reading->lost=prosody_loses_first(variant,previous);
        for(following=0;following<PROSODY_ONSET_COUNT;following++) {
          if(!begins_like(reading->words,reading->word_count,reading->word+1,
                          (prosody_onset)following)) continue;
          reading->following=(prosody_onset)following;
          walk(reading,&start,0,state,0);
        }
      }
    }
  }
}

verse_status verse_fit(prosody_language language, meter_kind meter,
                       const verse_word *words, size_t word_count, int budget,
                       size_t limit, verse_scansion *scansions, size_t *found)
{
  reader reading;
  board *now;
  board *next;
  verse_scansion start;
  size_t place;
  size_t i;

  *found=0;
  if(!word_count || word_count > VERSE_WORDS || !limit) return(VERSE_OK);
  if(limit > VERSE_SCANSIONS) limit=VERSE_SCANSIONS;
  now=create_board(limit);
  next=create_board(limit);
  if(!now || !next) {
    free_board(now);
    free_board(next);
    return(VERSE_NO_MEMORY);
  }
  memset(&reading,0,sizeof reading);
  reading.language=language;
  reading.meter=meter;
  reading.style=meter_style(meter);
  reading.words=words;
  reading.word_count=word_count;
  reading.budget=budget;
  memset(&start,0,sizeof start);
  for(i=0;i<words[0].count;i++) {
    place=(size_t)meter_start(meter)*PROSODY_ONSET_COUNT+
          words[0].variants[i].onset;
    if(!now->kept[place]) {
      now->scansions[place*limit]=start;
      now->kept[place]=1;
    }
  }
  for(reading.word=0;reading.word<word_count;reading.word++) {
    board *swap;
    memset(next->kept,0,sizeof next->kept);
    reading.next=next;
    read_word(&reading,now);
    swap=now;
    now=next;
    next=swap;
  }
  for(place=0;place<PLACES;place++)
    for(i=0;i<now->kept[place];i++)
      keep(scansions,found,limit,now->scansions+place*limit+i);
  free_board(now);
  free_board(next);
  return(VERSE_OK);
}
