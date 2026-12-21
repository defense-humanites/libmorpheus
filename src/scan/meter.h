// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Antoine Boquet

#ifndef MORPHEUS_METER_H
#define MORPHEUS_METER_H

#include "prosody.h"

/*
 * A meter is a small automaton that reads heavy and light syllables and the
 * ends of words. Costs are those of prosody.h.
 */

typedef enum {
  METER_HEXAMETER=1,
  METER_PENTAMETER=2,
  METER_IAMBIC_TRIMETER=3
} meter_kind;

/* One more than the largest state of any meter. */
#define METER_STATE_COUNT 64
#define METER_NO_STATE -1

typedef struct {
  int state;                     /* METER_NO_STATE: the meter refuses */
  int cost;
  unsigned foot;                 /* from 1; the metron for a trimeter */
} meter_move;

prosody_style meter_style(meter_kind meter);
int meter_start(meter_kind meter);

/* Read one syllable: the number of moves, of which there are two when a light
 * syllable may stand alone or begin a resolution. */
size_t meter_read(meter_kind meter, prosody_language language, int state,
                  int heavy, meter_move moves[2]);

/* A word ends here, after at least one syllable of the verse. */
meter_move meter_word_end(meter_kind meter, prosody_language language,
                          int state);

/* Read the last syllable of the verse, of either weight. */
meter_move meter_finish(meter_kind meter, prosody_language language,
                        int state);

#endif
