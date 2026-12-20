/* SPDX-License-Identifier: MPL-2.0 */

#ifndef MORPHEUS_GENER_DERIVATION_H
#define MORPHEUS_GENER_DERIVATION_H

#include <stdio.h>

/*
 * Correct two stem alterations of the historical expansion
 * (docs/gener-derivations.md): aspirate dissimilation applies neither to an
 * aorist passive stem ending in its aspirate, as its 1989 exception meant,
 * nor to a regular (`reg_deriv`) derivation, whose stem keeps the aspirates
 * of its noun; consonant euphony applies only at the junction of the stem
 * and the suffix. Without it, the expansion matches the historical `do_conj`.
 */
#define MORPHEUS_GENER_EXPAND_CORRECTED 1u
/*
 * Expand every rule that matches the request, and not the first alone: the
 * Doric and Aeolic future in -a_s- beside that in -hs-, the epic aorist in
 * -ss-. Analysis reads them all. Latin always does so. A Greek record has the
 * key MORPHEUS_GENER_OTHER_RULE when nothing in the table says which verbs or
 * which dialect take its rule (see other_rule() in derivation.c).
 */
#define MORPHEUS_GENER_OTHER_RULE "other_rule"
#define MORPHEUS_GENER_EXPAND_EVERY_RULE 2u

/*
 * Expand one historical principal-part request into one explicit generation
 * record, or into one for each rule that matches. The rule tables are resolved
 * through the active MORPHLIB context. flags is 0 or MORPHEUS_GENER_EXPAND_*.
 *
 * Returns the number of records produced, 0 when no rule matched, and -1 on
 * malformed input, I/O failure, or allocation failure.
 */
int morpheus_gener_expand_derivation(FILE *output, const char *stem,
                                     const char *derivation,
                                     const char *global_keys,
                                     const char *request_keys,
                                     unsigned int flags);

/*
 * Whether a derivation type is a regular derivation (`reg_deriv` in
 * rule_files/derivtypes.table: ew_denom, ow_denom, izw...), as opposed to a
 * primary conjugation (`prim_deriv`: reg_conj) or a verb stem class
 * (`verbstem`: e_suppl, skw, o_stem...).
 */
int morpheus_gener_derivation_is_regular(const char *type, int *regular);

/* The voice bits (ACTIVE, MIDDLE, PASSIVE) fixed by ASCII keys, or zero. */
int morpheus_gener_keys_voice(const char *keys, int *voice);

/*
 * Whether the ASCII keys of a :de: line confine the derivation: they fix a
 * tense or a mood, or mark a present formation (pres_redupl, n_infix) that
 * the expansion applies to every principal part it builds.
 */
int morpheus_gener_keys_confine(const char *keys, int *confined);

#endif
