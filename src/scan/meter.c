// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Antoine Boquet

#include "meter.h"

/*
 * The hexameter and the pentameter count feet from 0 and places inside a foot:
 * 0 awaits the first, heavy syllable, 1 follows it, 2 follows the first of two
 * light ones. The trimeter counts its twelve elements, x - u - x - u - x - u -,
 * and whether the first half of a heavy one resolved into two light syllables
 * was read. A second half of the states remembers that the verse has had its
 * caesura.
 */

#define CAESURA 40

static const meter_move refused={METER_NO_STATE,0,0};

prosody_style meter_style(meter_kind meter)
{
  return(meter == METER_IAMBIC_TRIMETER ? PROSODY_IAMBIC : PROSODY_DACTYLIC);
}

int meter_start(meter_kind meter)
{
  (void)meter;
  return(0);
}

static meter_move to(int state, int cost, int foot)
{
  const meter_move move={state,cost,(unsigned)foot};
  return(move);
}

static meter_move read_hexameter(prosody_language language, int state,
                                 int heavy)
{
  const int seen=state >= CAESURA ? CAESURA : 0;
  const int foot=(state-seen)/3;
  const int place=(state-seen)%3;

  if(place == 0)
    return(heavy ? to(seen+foot*3+1,0,foot+1) : refused);
  if(foot == 5) return(refused);        /* the last syllable is meter_finish */
  if(place == 1) {
    if(!heavy) return(to(seen+foot*3+2,0,foot+1));
    /* A spondee in the fifth foot is rare in Greek, and a feat in Latin. */
    return(to(seen+(foot+1)*3,
              foot != 4 ? 0 : language == PROSODY_GREEK ? 250 : 600,foot+1));
  }
  return(heavy ? refused : to(seen+(foot+1)*3,0,foot+1));
}

/* Third-foot caesurae: after the first syllable, or the first light one. A
 * verse without them has one in the fourth foot. */
static meter_move end_word_hexameter(prosody_language language, int state)
{
  const int seen=state >= CAESURA ? CAESURA : 0;
  const int place=state-seen;
  int cost=0;

  /* Hermann's bridge: no word ends between the two light syllables of the fourth
   * foot. */
  if(language == PROSODY_GREEK && place == 3*3+2) cost=350;
  if(place == 2*3+1 || place == 2*3+2 || place == 3*3+1)
    return(to(place+CAESURA,cost,0));
  return(to(state,cost,0));
}

/* Two feet and a half, twice; only the first two feet allow spondees. */
static meter_move read_pentameter(int state, int heavy)
{
  const int foot=state/3;
  const int place=state%3;

  if(place == 0) return(heavy ? to(foot*3+1,0,foot+1) : refused);
  if(foot == 2 || foot == 5) return(refused);
  if(place == 1) {
    if(!heavy) return(to(foot*3+2,0,foot+1));
    return(foot < 2 ? to((foot+1)*3,0,foot+1) : refused);
  }
  return(heavy ? refused : to((foot+1)*3,0,foot+1));
}

#define RESOLVED 12

static size_t one(meter_move move, meter_move moves[2])
{
  moves[0]=move;
  return(move.state == METER_NO_STATE ? 0 : 1);
}

static size_t read_trimeter(int state, int heavy, meter_move moves[2])
{
  const int seen=state >= CAESURA ? CAESURA : 0;
  const int resolved=(state-seen) >= RESOLVED;
  const int element=(state-seen)%RESOLVED;
  const int metron=element/4+1;
  const int next=seen+element+1;

  if(element == 11) return(0);          /* the last syllable is meter_finish */
  if(resolved) return(one(heavy ? refused : to(next,0,metron),moves));
  if(heavy) return(one(element%4 == 2 ? refused : to(next,0,metron),moves));
  switch(element%4) {
  case 2: return(one(to(next,0,metron),moves));
  case 0:
    /* Two light ones for a free element: the first foot admits it, the others
     * for the sake of a name. */
    moves[0]=to(next,0,metron);
    moves[1]=to(seen+RESOLVED+element,element ? 600 : 300,metron);
    return(2);
  default:
    return(one(to(seen+RESOLVED+element,element == 5 ? 300 : 450,metron),
               moves));
  }
}

size_t meter_read(meter_kind meter, prosody_language language, int state,
                  int heavy, meter_move moves[2])
{
  switch(meter) {
  case METER_HEXAMETER:
    return(one(read_hexameter(language,state,heavy),moves));
  case METER_PENTAMETER: return(one(read_pentameter(state,heavy),moves));
  case METER_IAMBIC_TRIMETER: return(read_trimeter(state,heavy,moves));
  default: return(0);
  }
}

meter_move meter_word_end(meter_kind meter, prosody_language language,
                          int state)
{
  if(meter == METER_HEXAMETER) return(end_word_hexameter(language,state));
  if(meter == METER_PENTAMETER) {
    /* The halves meet between two words. */
    return(to(state == 2*3+1 ? 3*3 : state,0,0));
  }
  if(state < CAESURA && (state == 5 || state == 7))
    return(to(state+CAESURA,0,0));
  return(to(state,0,0));
}

meter_move meter_finish(meter_kind meter, prosody_language language, int state)
{
  const int seen=state >= CAESURA;
  (void)language;
  switch(meter) {
  case METER_HEXAMETER:
    if(state-(seen ? CAESURA : 0) != 5*3+1) return(refused);
    return(to(state,seen ? 0 : 450,6));
  case METER_PENTAMETER:
    return(state == 5*3 ? to(state,0,6) : refused);
  case METER_IAMBIC_TRIMETER:
    if(state-(seen ? CAESURA : 0) != 11) return(refused);
    return(to(state,seen ? 0 : 400,3));
  default: return(refused);
  }
}
