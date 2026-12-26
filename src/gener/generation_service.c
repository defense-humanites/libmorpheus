/* SPDX-License-Identifier: MPL-2.0 */

#include "generation_service.h"

#include <ascii_ctype.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <modes.h>

#include "derivation.h"
#include "gener_internal.h"
#include "generation_compounds.h"
#include "../morphlib/gkstring.proto.h"
#include "../morphlib/numovable.proto.h"
#include "../morphlib/preverb2.proto.h"
#include "../morphlib/preverb3.proto.h"
#include "../morphlib/setlang.proto.h"
#include "../greeklib/addaccent.proto.h"
#include "../greeklib/getbreath.proto.h"
#include "../greeklib/getsyll.proto.h"
#include "../greeklib/isdiphth.proto.h"
#include "../greeklib/nsylls.proto.h"
#include "../greeklib/stripacc.proto.h"
#include "../morphlib/runtime_context_internal.h"

struct morpheus_generation_service {
	const morpheus_gener_index *index;
	/* The language of the index, GREEK or LATIN. */
	int language;
	morpheus_runtime_context *context;
	morpheus_compound_table *compounds;
};

static morpheus_generation_status
runtime_status(const morpheus_runtime_context *context)
{
	switch (morpheus_runtime_context_error(context)) {
	case MORPHEUS_RUNTIME_ERROR_NO_MEMORY:
		return MORPHEUS_GENERATION_NO_MEMORY;
	case MORPHEUS_RUNTIME_ERROR_INTERNAL:
		return MORPHEUS_GENERATION_ENGINE_ERROR;
	default:
		return MORPHEUS_GENERATION_ENGINE_ERROR;
	}
}

static morpheus_generation_status
compound_failure(morpheus_compound_status status)
{
	return status == MORPHEUS_COMPOUND_UNREADABLE
	           ? MORPHEUS_GENERATION_UNREADABLE
	           : MORPHEUS_GENERATION_NO_MEMORY;
}

static void
release_input(gk_word *input)
{
	free(oddkeys_of(input));
	oddkeys_of(input) = NULL;
	ReleaseGkAnalStorage(input);
}

static void
release_forms(gk_word *forms)
{
	/* Generated forms borrow these pointers from the call-local input. */
	oddkeys_of(forms) = NULL;
	DetachGkAnalStorage(forms);
	FreeGkword(forms);
}

/*
 * The record's keys, with " pb:<preverbs>" appended when the record is
 * generated for a compound, and the keys of a preverb variant after them.
 */
static char *
record_keys(const char *source, const char *preverbs, const char *variant)
{
	char *copy;
	char *cursor;
	size_t length = strlen(source);
	size_t added = preverbs ? strlen(" pb:") + strlen(preverbs) : 0;
	size_t variant_length = variant ? 1 + strlen(variant) : 0;

	copy = malloc(length + added + variant_length + 1);
	if (!copy)
		return NULL;
	memcpy(copy,source,length + 1);
	if (preverbs) {
		memcpy(copy + length," pb:",4);
		memcpy(copy + length + 4,preverbs,strlen(preverbs) + 1);
	}
	if (variant) {
		copy[length + added] = ' ';
		memcpy(copy + length + added + 1,variant,strlen(variant) + 1);
	}
	/*
	 * A comma joins keys as a space does, in any of the record's own keys,
	 * as the analysis index reads them (indexstems.c): xalk os_ou
	 * suff_acc,masc is suffix-accented, and ui( irreg_decl3 masc
	 * os_ou,suff_acc,masc an os_ou stem. The preverbs added after them keep
	 * theirs (a)po/,e)k).
	 */
	for (cursor = copy; cursor != copy + length; cursor++)
		if (*cursor == ',')
			*cursor = ' ';
	return copy;
}

/*
 * The raw forms a request has returned, with their readings, so that a
 * preverb variant or the unaugmented pass returns only the forms that its
 * flags change (an apocope pass on a)na/ also yields the forms where nothing
 * is cut).
 */
typedef struct {
	/* NULL when the slot is free. */
	char *text;
	/* The dialects of the forms given with this reading, or ANY_DIALECT. */
	unsigned dialects;
} surface_slot;

typedef struct {
	surface_slot *slots;
	size_t capacity;
	size_t count;
} surface_set;

/* Above the dialects, which have sixteen bits: a form of no dialect is of all. */
#define ANY_DIALECT (1u << 16)

static size_t
surface_hash(const char *text)
{
	size_t hash = 2166136261u;

	for (; *text; text++)
		hash = (hash ^ (unsigned char)*text) * 16777619u;
	return hash;
}

static void
surface_set_free(surface_set *set)
{
	size_t slot;

	for (slot = 0; slot != set->capacity; slot++)
		free(set->slots[slot].text);
	free(set->slots);
	set->slots = NULL;
	set->capacity = set->count = 0;
}

/* The slot of a text, or the free one where it would go. */
static surface_slot *
surface_set_slot(const surface_set *set, const char *text)
{
	size_t slot;

	for (slot = surface_hash(text) & (set->capacity - 1);
	     set->slots[slot].text; slot = (slot + 1) & (set->capacity - 1))
		if (!strcmp(set->slots[slot].text,text))
			break;
	return set->slots + slot;
}

/* What the set has of a text; NULL when it does not have it. */
static const surface_slot *
surface_set_find(const surface_set *set, const char *text)
{
	const surface_slot *slot;

	if (!set->capacity)
		return NULL;
	slot = surface_set_slot(set,text);
	return slot->text ? slot : NULL;
}

/* Adds a text, or dialects to one. Returns 0 when out of memory. */
static int
surface_set_add(surface_set *set, const char *text, unsigned dialects)
{
	surface_slot *slot;
	size_t length;

	if ((set->count + 1) * 2 > set->capacity) {
		surface_set grown = { 0 };
		size_t old;

		grown.capacity = set->capacity ? set->capacity * 2 : 1024;
		grown.slots = calloc(grown.capacity,sizeof *grown.slots);
		if (!grown.slots)
			return 0;
		for (old = 0; old != set->capacity; old++)
			if (set->slots[old].text)
				*surface_set_slot(&grown,set->slots[old].text) =
					set->slots[old];
		grown.count = set->count;
		free(set->slots);
		*set = grown;
	}
	slot = surface_set_slot(set,text);
	if (!slot->text) {
		length = strlen(text);
		slot->text = malloc(length + 1);
		if (!slot->text)
			return 0;
		memcpy(slot->text,text,length + 1);
		set->count++;
	}
	slot->dialects |= dialects;
	return 1;
}

/* Adds the forms of another set. Returns 0 when out of memory. */
static int
surface_set_merge(surface_set *set, const surface_set *from)
{
	size_t slot;

	for (slot = 0; slot != from->capacity; slot++)
		if (from->slots[slot].text &&
		    !surface_set_add(set,from->slots[slot].text,
		                     from->slots[slot].dialects))
			return 0;
	return 1;
}

/*
 * How the engine joins a Latin preverb to a stem (restore_preverb() in
 * preverb.c): changed before some letters (affert, colloco, circuit), kept as
 * it is (adfert, conloco, circumit), or with a d (redit, prodit). The last two
 * are flags of the preverb, which no key of the data names; analysis gives
 * them to the spelling that it reads (CombPbStemL() in preverb2.c).
 */
typedef enum {
	LATIN_SPELLING_RULE,
	LATIN_SPELLING_RAW,
	LATIN_SPELLING_D,
	/* Of no form: the name is spelled as another preverb. */
	LATIN_SPELLING_NONE
} latin_spelling;

/* One pass of generation for a requested lemma. */
typedef struct {
	morpheus_generation_service *service;
	const char *lemma;
	/* The request's flags (MORPHEUS_GENERATION_SERVICE_*). */
	unsigned flags;
	/* The compound's preverbs, NULL for the lemma's own records. */
	const char *preverbs;
	/* A preverb variant, or NULL. */
	const morpheus_preverb_variant *variant;
	/* Whether the compound has several preverbs. */
	int several_preverbs;
	/* Forms returned so far, which the passes that follow leave out. */
	surface_set *seen;
	/*
	 * The forms of the current variant pass, which join seen when the pass
	 * ends: a variant may give one surface several readings (cune/ballon,
	 * first singular and third plural), and each must reach the visitor.
	 */
	surface_set *added;
	/* The unaugmented pass, alone or combined with a preverb variant. */
	int unaugmented;
	/* The pass of irregular forms with a movable nu. */
	int nu_movable;
	/* The pass of accented clitics, and the accent it gives (CLITIC_*). */
	int clitic_accent;
	/* The pass that spells prou)- for proe-, or cu- for su- (SPELLING_*). */
	int respelling;
	/* Whether the preverb variants are generated. */
	int preverb_variants;
	/* Whether all that analysis recognizes is generated. */
	int exhaustive;
	/* Whether a form already returned, with its reading, is left out. */
	int distinct;
	/* A Latin compound, and how its preverb is joined to the stem. */
	int latin_compound;
	/*
	 * Whether the pass is of the stems that the compound changes, and those
	 * alone (latin_keeps_simple_stem()). They come after the others, whose
	 * records say better what a form of both is.
	 */
	int changed_stems;
	/* Whether an earlier pass has read the same records, and counted them. */
	int read_again;
	latin_spelling spelling;
	/*
	 * The preverb as the name of the compound spells it (af in affero), and
	 * how it is joined to the simple verb there. The forms that follow the
	 * name are kept, or, with other_spelling, left out; NULL to keep all.
	 */
	const char *spelled;
	latin_spelling named_spelling;
	int other_spelling;
	/*
	 * Whether the preverb is trans before eo. The engine writes tra before
	 * any i, which is right of jacio (traicio) and gives trait, traitum here:
	 * analysis reads them, so that they come with the other spellings.
	 */
	int vocalic_trans;
	morpheus_generation_visitor visitor;
	void *state;
	size_t *form_count;
	size_t *skipped_records;
	int *found;
} generation_pass;

/*
 * The dialects that a pass allows its forms: Ionic for an unaspirated preverb
 * before a rough breathing (a)pi/keto), Ionic and epic for a form without its
 * augment. A form that names others only has parts with no dialect in common,
 * and morpheus_generation_form_dialect() labels it as analysis does.
 */
static void
allow_dialects(gk_word *form, Dialect allowed)
{
	Dialect requested = dialect_of(form);

	if (requested & allowed)
		allowed = (Dialect)(requested & allowed);
	set_dialect(form,allowed);
}

/*
 * The dialects of a form whose parts name some with nothing in common: all
 * those they name, as analysis labels it (checkgenwds.c). A form with an
 * unaspirated preverb is Ionic, even when its parts exclude it.
 */
static unsigned
mixed_dialects(gk_word *form)
{
	unsigned named =
	    (unsigned short)(dialect_of(prvb_gstr_of(form)) |
	                     dialect_of(aug1_gstr_of(form)) |
	                     dialect_of(stem_gstr_of(form)) |
	                     dialect_of(ends_gstr_of(form)));

	if (has_morphflag(morphflags_of(prvb_gstr_of(form)),UNASP_PREVERB) &&
	    getbreath(stem_of(form)) == ROUGHBR)
		return IONIC;
	return named;
}

int
morpheus_generation_form_dialect(const gk_word *form, unsigned *dialect)
{
	const unsigned named[] = {
		(unsigned short)dialect_of(prvb_gstr_of(form)),
		(unsigned short)dialect_of(aug1_gstr_of(form)),
		(unsigned short)dialect_of(stem_gstr_of(form)),
		(unsigned short)dialect_of(ends_gstr_of(form)),
		(unsigned short)dialect_of(form)
	};
	unsigned result = 0;
	int constrained = 0;
	size_t part;

	for (part = 0; part != sizeof named / sizeof *named; part++) {
		if (!named[part])
			continue;
		result = constrained ? result & named[part] : named[part];
		constrained = 1;
	}
	if (constrained && !result) {
		if (dialect)
			*dialect = mixed_dialects((gk_word *)form);
		return 0;
	}
	if (dialect)
		*dialect = result;
	return 1;
}

/*
 * Gives every part of a form that names dialects the union of them, so that
 * the form takes them all (see generate_record). The union is that of the
 * form's own parts, as the engine built them (own is the form's dialect
 * before the pass asked for any); the dialects the pass allows then restrict
 * it, as they do any form: an unaspirated preverb stays Ionic. Returns 0, and
 * changes nothing, when the pass allows none of them.
 */
static int
join_dialects(gk_word *form, Dialect own, Dialect allowed)
{
	Dialect joined = (Dialect)(dialect_of(prvb_gstr_of(form)) |
	                           dialect_of(aug1_gstr_of(form)) |
	                           dialect_of(stem_gstr_of(form)) |
	                           dialect_of(ends_gstr_of(form)) |
	                           own);

	if (allowed)
		joined = (Dialect)(joined & allowed);
	if (!joined)
		return 0;
	if (dialect_of(prvb_gstr_of(form)))
		set_dialect(prvb_gstr_of(form),joined);
	if (dialect_of(aug1_gstr_of(form)))
		set_dialect(aug1_gstr_of(form),joined);
	if (dialect_of(stem_gstr_of(form)))
		set_dialect(stem_gstr_of(form),joined);
	if (dialect_of(ends_gstr_of(form)))
		set_dialect(ends_gstr_of(form),joined);
	if (dialect_of(form))
		set_dialect(form,joined);
	return 1;
}

/*
 * Analysis reads a verb form that lacks the augment of the indicative
 * imperfect, aorist or pluperfect as Homeric or Ionic (checkstring.c,
 * checkgenwds.c): a)/gon, a)gorh/sato, a)po/balon. It requests Ionic and
 * epic for the form, so that an ending of other dialects only does not
 * match, and drops a reading that is not indicative. It labels the reading
 * with the dialects its parts name, or Homeric and Ionic when they name
 * none (checkgenwds.c); generation keeps, as for any form, those its parts
 * and the request all allow.
 */
#define UNAUGMENTED_KEYS "unaugmented"
#define UNAUGMENTED_DIALECTS ((Dialect)(IONIC|EPIC))

static const morpheus_preverb_variant unaugmented_variant = {
	UNAUGMENTED_KEYS, NULL
};

static int
unaugmented_form(gk_word *form)
{
	Dialect requested = dialect_of(form);
	Dialect named = (Dialect)(requested |
	                          dialect_of(prvb_gstr_of(form)) |
	                          dialect_of(aug1_gstr_of(form)) |
	                          dialect_of(stem_gstr_of(form)) |
	                          dialect_of(ends_gstr_of(form)));

	if (mood_of(forminfo_of(form)) != INDICATIVE)
		return 0;
	if (!named) {
		set_dialect(form,(Dialect)(HOMERIC|IONIC));
		return 1;
	}
	allow_dialects(form,UNAUGMENTED_DIALECTS);
	return 1;
}

/*
 * Beside an irregular form (:wd:, :vb:) that can take a movable nu, the
 * analysis index holds the same form with it (indexstems.c, takes_nu_movable):
 * a)ndra/sin beside a)ndra/si, while the data spell out only some of these
 * forms. A pass after the others adds the nu to the forms that take one.
 */
#define NU_MOVABLE_KEYS "nu_movable"

static const morpheus_preverb_variant nu_movable_variant = {
	NU_MOVABLE_KEYS, NULL
};

static int
nu_movable_form(gk_word *form)
{
	gk_string probe = { 0 };
	size_t length = strlen(workword_of(form));

	if (length + 2 > MAXWORDSIZE)
		return 0;
	set_gkstring(&probe,workword_of(form));
	forminfo_of(&probe) = forminfo_of(form);
	if (!takes_nu_movable(&probe))
		return 0;
	workword_of(form)[length] = 'n';
	workword_of(form)[length + 1] = 0;
	add_morphflag(morphflags_of(form),NU_MOVABLE);
	return 1;
}

/*
 * Analysis reads a clitic with any accent as it reads it without: the indexer
 * stores a proclitic with an acute on its penult, or on its ultima when it
 * has one syllable (indexstems.c, dumpaccstem), and the accent of an
 * enclitic does not decide its reading. That is a tolerance for the spelling
 * of a text, and no part of a paradigm: ti/na and tou=, which it also reads
 * under the indefinite tis, belong to the interrogative and to the article.
 * Generation returns, after the others, the accents that the clitic itself
 * takes:
 * - CLITIC_LAST: a proclitic as the indexer accents it (o(/, oi(/, ei)/s,
 *   ou)/k); an enclitic with the accent that its record writes and the
 *   engine strips (a)/ssa, a)/tta under tis), or else with the acute that
 *   it takes on its ultima from a following enclitic (e)sti/, tino/s,
 *   fhsi/, moi/; Smyth 185);
 * - CLITIC_CIRCUMFLEX: the circumflex that a genitive or dative of two
 *   syllables takes instead on a long ultima, where it keeps an accent of its
 *   own (tinw=n, tinoi=n; Smyth 183);
 * - CLITIC_PENULT: the words that also have an accent on their penult
 *   (penult_accented).
 * A verb takes that acute only in an indicative of two syllables or fewer:
 * Smyth (181) counts as enclitic the dissyllabic forms of the present
 * indicative of ei)mi/ and fhmi/, and the data add fhs. They also mark as
 * enclitic the infinitive e)men, the epic e)a_si and the imperative fa^qi,
 * which stay unaccented.
 */
#define CLITIC_LAST 1
#define CLITIC_CIRCUMFLEX 2
#define CLITIC_PENULT 3

/*
 * The enclitics with another accent of their own: e)/sti(n), at the head of a
 * sentence or meaning "exists" (Smyth 187), and the emphatic forms of the
 * personal pronoun that the data give as enclitic only, sfi/si(n) and e(/o
 * (Smyth 325).
 */
static const char *const penult_accented[] = {
	"e)sti", "e)stin", "sfisi", "sfisin", "e(o"
};

static const morpheus_preverb_variant clitic_variant = { "", NULL };

/* Whether text carries an accent. */
static int
has_accent(const char *text)
{
	for (; *text; text++)
		if (Is_accent(*text))
			return 1;
	return 0;
}

/* Whether a syllable is a diphthong, eta, omega, or a vowel marked long. */
static int
long_by_nature(char *syllable, char *word)
{
	const char *mark = syllable + 1;

	while (Is_breath(*mark))
		mark++;
	return is_diphth(syllable,word) || *syllable == 'h' ||
	       *syllable == 'w' || *mark == HARDLONG;
}

/*
 * Gives an enclitic form the accent that its record's stem writes, when the
 * form is that stem without its accent, or that stem with a movable nu.
 * Returns 0 when the form is neither.
 */
static int
written_clitic_accent(char *word, const char *stem)
{
	char bare[MAXWORDSIZE];
	size_t length = strlen(stem);
	size_t bare_length;

	if (length >= sizeof bare)
		return 0;
	memcpy(bare,stem,length + 1);
	stripacc(bare);
	bare_length = strlen(bare);
	if (strncmp(word,bare,bare_length))
		return 0;
	if (!word[bare_length]) {
		memcpy(word,stem,length + 1);
		return 1;
	}
	if (!strcmp(word + bare_length,"n") && length + 2 <= MAXWORDSIZE) {
		memcpy(word,stem,length);
		word[length] = 'n';
		word[length + 1] = 0;
		return 1;
	}
	return 0;
}

static int
clitic_accent_form(gk_word *form, int accent, const char *stem)
{
	char *word = workword_of(form);
	int enclitic = Is_enclitic(morphflags_of(form)) ||
	               Is_enclitic(morphflags_of(stem_gstr_of(form)));
	int proclitic = Is_proclitic(morphflags_of(form)) ||
	                Is_proclitic(morphflags_of(stem_gstr_of(form)));
	int mood = mood_of(forminfo_of(form));
	char *syllable;
	const char *cursor;
	size_t item;

	if (!enclitic && !proclitic)
		return 0;
	if (strlen(word) + 2 > MAXWORDSIZE)
		return 0;
	for (cursor = word; *cursor; cursor++)
		if (Is_accent(*cursor) || *cursor == '\'')
			return 0;
	if (enclitic && has_accent(stem))
		return accent == CLITIC_LAST && written_clitic_accent(word,stem);
	if (enclitic && mood && (mood != INDICATIVE || nsylls(word) > 2))
		return 0;
	if (accent == CLITIC_CIRCUMFLEX) {
		if (!enclitic || nsylls(word) != 2 ||
		    !(case_of(forminfo_of(form)) & (GENITIVE|DATIVE)))
			return 0;
		syllable = getsyll(word,ULTIMA);
		if (syllable == P_ERR || !long_by_nature(syllable,word))
			return 0;
		addaccent(word,CIRCUMFLEX,syllable);
		return 1;
	}
	if (accent == CLITIC_PENULT) {
		if (!enclitic)
			return 0;
		for (item = 0; item != sizeof penult_accented /
		                       sizeof *penult_accented; item++)
			if (!strcmp(word,penult_accented[item]))
				break;
		if (item == sizeof penult_accented / sizeof *penult_accented)
			return 0;
		syllable = getsyll(word,PENULT);
	} else if (proclitic) {
		syllable = getsyll(word,PENULT);
		if (syllable == P_ERR)
			syllable = getsyll(word,ULTIMA);
	} else {
		syllable = getsyll(word,ULTIMA);
	}
	if (syllable == P_ERR)
		return 0;
	addaccent(word,ACUTE,syllable);
	return 1;
}

/*
 * The dialects a variant pass allows its forms, or 0 for any: Ionic for an
 * unaspirated preverb, Ionic and epic for an unaugmented form.
 */
static Dialect
variant_dialects(const morpheus_preverb_variant *variant)
{
	Dialect allowed = 0;

	if (!variant)
		return 0;
	if (strstr(variant->keys,UNAUGMENTED_KEYS))
		allowed = UNAUGMENTED_DIALECTS;
	if (strstr(variant->keys,"unasp_preverb"))
		allowed = allowed ? (Dialect)(allowed & IONIC) : (Dialect)IONIC;
	return allowed;
}

/*
 * Whether a form doubles the consonant that begins its stem, as analysis reads
 * it after a preverb (doubled_cons() in prvb.c): one consonant, not an r, and
 * no augment before it.
 */
static int
doubled_form(gk_word *form)
{
	const char *stem = stem_of(form);
	const char *next = stem + 1;

	if (gkstring_of(aug1_gstr_of(form))[0] || *stem == 'r' || !Is_cons(*stem))
		return 0;
	/* The stem may keep the hyphen of its source (g-ra^f). */
	if (*next == '-')
		next++;
	if (Is_cons(*next))
		return 0;
	allow_dialects(form,EPIC);
	return 1;
}

/*
 * Whether a form has one of the table's spellings of a variant, its letters
 * compared without breathings, accents or quantities: at its beginning, or
 * further on when the compound has other preverbs.
 */
static int
spelled_as_variant(const char *prefixes, const char *surface, int anywhere)
{
	char letters[MAXWORDSIZE];
	const char *prefix;
	size_t length = 0;

	for (; *surface && length + 1 < sizeof letters; surface++)
		if (*surface >= 'a' && *surface <= 'z')
			letters[length++] = *surface;
	letters[length] = 0;
	for (prefix = prefixes; *prefix; prefix += strlen(prefix) + 1)
		if (anywhere ? strstr(letters,prefix) != NULL
		             : !strncmp(letters,prefix,strlen(prefix)))
			return 1;
	return 0;
}

/*
 * Whether analysis finds the preverbs of a form in its spelling: whether some
 * beginning of it is these preverbs, and no others (is_preverb()). The engine
 * spells a variant wherever the preverb stands, and the table of raw preverbs
 * has some at the beginning of a word only, with their breathing (e)par for
 * para/ with an augment, u(b for u(po/): sunepare/bainon, diu/bballe. It also
 * cuts the vowel of the next preverb after parai (sumparaina/liske).
 */
static int
preverbs_read(gk_word *form, const char *preverbs)
{
	char letters[MAXWORDSIZE];
	char raw[MAXWORDSIZE];
	char names[MAXWORDSIZE];
	const char *cursor;
	size_t length = 0;
	size_t cut;

	for (cursor = workword_of(form); *cursor && length + 1 < sizeof letters;
	     cursor++)
		if ((*cursor >= 'a' && *cursor <= 'z') || Is_breath(*cursor))
			letters[length++] = *cursor;
	for (cut = 1; cut < length; cut++) {
		gk_string found = { 0 };

		memcpy(raw,letters,cut);
		raw[cut] = 0;
		if (is_preverb(raw,names,&found) && !strcmp(names,preverbs))
			return 1;
	}
	return 0;
}

/*
 * Whether a form with an elided a)mfi/ is one that analysis reads: the engine
 * also cuts the vowel before a consonant (a)/mfballe).
 */
static int
elided_form(gk_word *form)
{
	const char *surface = workword_of(form);
	char letters[MAXWORDSIZE];
	const char *preverb;
	size_t length = 0;

	for (; *surface && length + 1 < sizeof letters; surface++)
		if (*surface >= 'a' && *surface <= 'z')
			letters[length++] = *surface;
	letters[length] = 0;
	preverb = strstr(letters,"amf");
	return preverb && Is_vowel(preverb[3]);
}

/*
 * Whether analysis reads the cut preverb of a form (CombPbStemG() in
 * preverb2.c): not kaf- before a consonant (kaffronw=, for katafronw=), nor
 * an- or ap- after a preverb in -s (prosaplu/w, for prosapolu/w).
 */
static int
read_when_cut(gk_word *form, const char *preverbs)
{
	static const char *const unread[] = { "s,a)na/", "s,a)po/" };
	size_t length = strlen(preverbs);
	size_t item;

	for (item = 0; item != sizeof unread / sizeof *unread; item++) {
		size_t ending = strlen(unread[item]);

		if (length >= ending &&
		    !strcmp(preverbs + length - ending,unread[item]))
			return 0;
	}
	return !spelled_as_variant("kaff\0",workword_of(form),
	                           strchr(preverbs,',') != NULL);
}

/*
 * Whether the poets cut a preverb so: an-, kat- and par- (Smyth 75 D), kat-
 * being assimilated to the consonant that follows but for a dental
 * (ka/bbale, ka/tqesan). Analysis also reads ap- before any consonant
 * (a)pdi/dwmi), which only an exhaustive request returns. The table names
 * u(b- for u(po/ (u(/bbale).
 */
static int
usual_when_cut(gk_word *form, const char *preverbs)
{
	const char *last = strrchr(preverbs,',');
	char letters[MAXWORDSIZE];
	const char *surface = workword_of(form);
	const char *cut;
	size_t length = 0;

	last = last ? last + 1 : preverbs;
	if (!strcmp(last,"a)po/"))
		return 0;
	if (strcmp(last,"kata/"))
		return 1;
	for (; *surface; surface++)
		if (*surface >= 'a' && *surface <= 'z')
			letters[length++] = *surface;
	letters[length] = 0;
	cut = last == preverbs ? letters : strstr(letters,"kat");
	if (!cut || strncmp(cut,"kat",3) || !Is_cons(cut[3]))
		return 1;
	return cut[3] == 't' || cut[3] == 'q';
}

/*
 * Whether a raw_preverb form is one that analysis reads: a vowel, or an r,
 * after a vowel, or a consonant that would change the n of e)n or su/n.
 */
static int
joined_whole(gk_word *form, const char *preverbs)
{
	const char *stem = *gkstring_of(aug1_gstr_of(form))
	                       ? gkstring_of(aug1_gstr_of(form))
	                       : stem_of(form);
	size_t length = strlen(preverbs);

	while (length && Is_accent(preverbs[length - 1]))
		length--;
	if (!length || !*stem)
		return 0;
	return preverbs[length - 1] == 'n' ? strchr("kgxcpbfylrm",*stem) != NULL
	                                   : Is_vowel(*stem) || *stem == 'r';
}

/*
 * Whether a form of a preverb variant is one analysis accepts. The form must
 * begin as one of the table's spellings of the variant does (the augment
 * before a)po/ is h)f-, before a rough breathing: not h)pw/llun), letters
 * compared without breathings, accents or quantities. Analysis accepts an
 * augment before the preverb (prevb_augment) only where the verb takes one:
 * the indicative imperfect, aorist and pluperfect, unless the form is
 * unaugmented or iterative (genwd.c checks this for regular stems, not for
 * irregular forms).
 */
static int
variant_form(const morpheus_preverb_variant *variant, const char *preverbs,
             int exhaustive, gk_word *form)
{
	int several_preverbs = preverbs && strchr(preverbs,',');
	word_form info = forminfo_of(form);
	gk_string *parts[3];
	size_t part;

	if (variant->prefixes &&
	    !spelled_as_variant(variant->prefixes,workword_of(form),
	                        several_preverbs))
		return 0;
	if (variant->prefixes && several_preverbs && !preverbs_read(form,preverbs))
		return 0;
	if (strstr(variant->keys,NU_MOVABLE_KEYS))
		return nu_movable_form(form);
	if (strstr(variant->keys,"elide_preverb") && !elided_form(form))
		return 0;
	if (strstr(variant->keys,"apocope") &&
	    (!read_when_cut(form,preverbs) ||
	     (!exhaustive && !usual_when_cut(form,preverbs))))
		return 0;
	if (strstr(variant->keys,"doubled_cons") && !doubled_form(form))
		return 0;
	if (!variant->prefixes && strstr(variant->keys,"raw_preverb") &&
	    !joined_whole(form,preverbs))
		return 0;
	if (strstr(variant->keys,UNAUGMENTED_KEYS) && !unaugmented_form(form))
		return 0;
	if (strstr(variant->keys,"unasp_preverb")) {
		if (several_preverbs && getbreath(stem_of(form)) != ROUGHBR)
			return 0;
		allow_dialects(form,IONIC);
		return 1;
	}
	if (strstr(variant->keys,UNAUGMENTED_KEYS))
		return 1;
	if (!strstr(variant->keys,"prevb_augment"))
		return 1;
	if (mood_of(info) != INDICATIVE ||
	    (tense_of(info) != IMPERF && tense_of(info) != AORIST &&
	     tense_of(info) != PLUPERF))
		return 0;
	parts[0] = stem_gstr_of(form);
	parts[1] = ends_gstr_of(form);
	parts[2] = prvb_gstr_of(form);
	if (has_morphflag(morphflags_of(form),ITERATIVE) ||
	    has_morphflag(morphflags_of(form),UNAUGMENTED))
		return 0;
	for (part = 0; part != 3; part++)
		if (has_morphflag(morphflags_of(parts[part]),ITERATIVE) ||
		    has_morphflag(morphflags_of(parts[part]),UNAUGMENTED))
			return 0;
	return 1;
}

/*
 * Two spellings that analysis tries on the whole word, and that belong to the
 * language as the variants of the table do:
 * - SPELLING_PROU: pro/ contracted with the e that follows, the augment or the
 *   stem's, as Attic does: prou)/ballon, prou)/xw (checkcrasis.c). Not before
 *   a diphthong (proei=pon). Analysis knows it at the beginning of the word,
 *   and after su/n and a)nti/;
 * - SPELLING_CU: cu- for su- in a nominal of su/n (cu/mmaxos), as the
 *   sig_to_ci of the table in a verb (cumba/llw). Analysis tries it in any
 *   word (checkstring.c); here the letters that follow must be those that su/n
 *   has before the stem, not those of su/kon.
 */
#define SPELLING_PROU 1
#define SPELLING_CU 2

static int
respelled_form(gk_word *form, int spelling)
{
	/* The engine marks the hiatus after pro, and a source the junction. */
	static const char *const starts[] = {
		"pro+e", "sumpro+e", "a)ntipro+e"
	};
	char *word = workword_of(form);
	size_t item;
	char *cursor;
	const char *after;

	if (spelling == SPELLING_CU) {
		const char *next = word + 2;

		if ((stemtype_of(form) & PPARTMASK) || strncmp(word,"su",2))
			return 0;
		while (Is_accent(*next) || Is_quant(*next) || *next == '-')
			next++;
		if (!*next)
			return 0;
		after = next + 1;
		if (*after == '-')
			after++;
		if (!(*next == 'n' || *next == 'z' ||
		      (*next == 'm' && *after && strchr("mbpfy",*after)) ||
		      (*next == 'g' && *after && strchr("gkxc",*after)) ||
		      ((*next == 'l' || *next == 'r') && *after == *next) ||
		      (*next == 's' && Is_cons(*after))))
			return 0;
		*word = 'c';
		add_morphflag(morphflags_of(form),SIG_TO_CI);
		return 1;
	}
	/* An imperfect without its augment contracts as one only if it has it. */
	if (has_morphflag(morphflags_of(ends_gstr_of(form)),UNAUGMENTED) ||
	    has_morphflag(morphflags_of(stem_gstr_of(form)),UNAUGMENTED) ||
	    has_morphflag(morphflags_of(form),UNAUGMENTED))
		return 0;
	for (item = 0; item != sizeof starts / sizeof *starts; item++) {
		size_t start = strlen(starts[item]);

		if (strncmp(word,starts[item],start))
			continue;
		cursor = word + start;
		after = cursor;
		if (*after == '/')
			after++;
		if (*after == '-')
			after++;
		if (!Is_cons(*after))
			return 0;
		/* The breathing shows at the beginning of the word alone. */
		cursor[-2] = 'u';
		if (!item)
			cursor[-1] = ')';
		else
			memmove(cursor - 1,cursor,strlen(cursor) + 1);
		return 1;
	}
	return 0;
}

/*
 * The two functions below write one reading for each form, tens of thousands
 * of them for a long paradigm: they do without snprintf().
 */
static size_t
append_text(char *text, size_t length, size_t size, const char *added)
{
	while (*added && length + 1 < size)
		text[length++] = *added++;
	text[length] = 0;
	return length;
}

/* A bar and a number, in hexadecimal. */
static size_t
append_field(char *text, size_t length, size_t size, unsigned long value)
{
	char digits[2 + 2 * sizeof value];
	size_t first = sizeof digits - 1;

	digits[first] = 0;
	do {
		digits[--first] = "0123456789abcdef"[value & 15];
		value >>= 4;
	} while (value);
	digits[--first] = '|';
	return append_text(text,length,size,digits + first);
}

/*
 * A raw form and its reading, as the passes compare them: a variant or an
 * unaugmented form that the flags leave unchanged repeats an earlier form
 * and its reading, while one that only shares its surface is another
 * reading (unaugmented lu=on, an imperfect, beside the participle lu=on).
 * A word without mood or case has its kind instead: w(/s is an adverb of its
 * own and the conjunction w(s with an accent.
 *
 * The hyphen that parts a stem in some sources (ne_-quam, ab-solv) does not
 * count in Latin, where a form already given is left out: the result does not
 * have it, so that ne_quam and ne_-quam are one form.
 */
static void
form_reading(const gk_word *form, char *reading, size_t size)
{
	word_form info = forminfo_of(form);
	const unsigned long fields[] = {
		(unsigned long)tense_of(info), (unsigned long)mood_of(info),
		(unsigned long)voice_of(info), (unsigned long)person_of(info),
		(unsigned long)number_of(info), (unsigned long)case_of(info),
		(unsigned long)gender_of(info), (unsigned long)degree_of(info),
		mood_of(info) || case_of(info) ? 0ul
		                               : (unsigned long)stemtype_of(form)
	};
	const char *letter;
	size_t length = 0;
	size_t field;

	for (letter = workword_of(form); *letter && length + 1 < size; letter++)
		if (*letter != '-' || cur_lang() != LATIN)
			reading[length++] = *letter;
	reading[length] = 0;
	for (field = 0; field != sizeof fields / sizeof *fields; field++)
		length = append_field(reading,length,size,fields[field]);
}

/*
 * A reading with the kind of word, the dialects and the flags of the form:
 * what two records of one lemma may say differently of the same form.
 */
static void
exact_reading(const gk_word *form, const char *reading, char *exact,
              size_t size)
{
	const gk_string *const parts[] = {
		stem_gstr_of(form), ends_gstr_of(form)
	};
	size_t length;
	size_t part;
	size_t byte;

	length = append_text(exact,0,size,"=");
	length = append_text(exact,length,size,reading);
	length = append_field(exact,length,size,(unsigned long)stemtype_of(form));
	length = append_field(exact,length,size,
	                      (unsigned long)(unsigned)dialect_of(form));
	for (byte = 0; byte != MORPHFLAG_STORAGE_BYTES; byte++) {
		unsigned flags = morphflags_of(form)[byte];

		for (part = 0; part != sizeof parts / sizeof parts[0]; part++)
			flags |= morphflags_of(parts[part])[byte];
		length = append_field(exact,length,size,(unsigned long)flags);
	}
}

/*
 * Whether a pass has given a form with this reading, as far as a request for
 * a dialect can tell: the forms given must have each dialect of this one, or
 * one of them no dialect. Unaugmented gra/ya, which one variant gives as epic,
 * comes again as Homeric and Ionic from another. A mixed form, which such a
 * request leaves out, stands for no other, and any other stands for it.
 */
static int
reading_given(const generation_pass *pass, const gk_word *form,
              const char *reading)
{
	const surface_slot *given = surface_set_find(pass->seen,reading);
	unsigned dialect;

	if (!given)
		return 0;
	if (!morpheus_generation_form_dialect(form,&dialect) ||
	    (given->dialects & ANY_DIALECT))
		return 1;
	return dialect && !(dialect & ~given->dialects);
}

/* Keeps the reading of a form for reading_given(). Returns 0 out of memory. */
static int
keep_reading(surface_set *set, const gk_word *form, const char *reading)
{
	unsigned dialect;

	if (!morpheus_generation_form_dialect(form,&dialect))
		dialect = 0;
	else if (!dialect)
		dialect = ANY_DIALECT;
	return surface_set_add(set,reading,dialect);
}

/* The letters of a stem, without its marks; 0 when they do not fit. */
static int
latin_letters(const char *text, char *letters, size_t size)
{
	size_t length = 0;

	for (; *text; text++) {
		if (*text == '_' || *text == '^' || *text == '+' || *text == '-')
			continue;
		if (length + 1 == size)
			return 0;
		letters[length++] = *text;
	}
	letters[length] = 0;
	return 1;
}

#define LATIN_SPELLINGS 16

/* How analysis joins a preverb, so written, to a stem; 0 when it does not. */
static int
latin_joins(const char *raw, const char *letters, latin_spelling *spelling)
{
	MorphFlags flags[MORPHFLAG_STORAGE_BYTES] = { 0 };
	char written[MAXWORDSIZE];
	char rest[MAXWORDSIZE];

	if (!*raw || strlen(raw) >= sizeof written ||
	    strlen(letters) >= sizeof rest)
		return 0;
	strcpy(written,raw);
	strcpy(rest,letters);
	if (!CombPbStem(written,rest,(Dialect)0,flags))
		return 0;
	*spelling = has_morphflag(flags,D_PREVB) ? LATIN_SPELLING_D
	          : has_morphflag(flags,RAW_PREVERB) ? LATIN_SPELLING_RAW
	                                             : LATIN_SPELLING_RULE;
	return 1;
}

/*
 * The spellings of a compound's preverb that analysis reads before a stem and
 * takes for one way of joining them: each line of the table of raw preverbs
 * for the preverb, as CombPbStem() flags it there. Each is followed by the
 * first letters of the stem, so that a form can be compared with it: the
 * engine also writes spellings that analysis does not read (susequor, for sub
 * and sequor). Returns how many there are, or -1 after an engine error.
 */
static int
latin_read_spellings(const generation_pass *pass, const char *stem,
                     char spellings[LATIN_SPELLINGS][MAXWORDSIZE])
{
	const char *raw[LATIN_SPELLINGS];
	char letters[MAXWORDSIZE];
	int count = preverb_spellings(pass->preverbs,raw,LATIN_SPELLINGS);
	int kept = 0;
	int index;

	if (count < 0)
		return -1;
	if (!latin_letters(stem,letters,sizeof letters) || !*letters)
		return 0;
	for (index = 0; index < count; index++) {
		latin_spelling spelling;

		if (!latin_joins(raw[index],letters,&spelling))
			continue;
		if (spelling == pass->spelling &&
		    (size_t)snprintf(spellings[kept],sizeof spellings[kept],
		                     "%s%.2s",raw[index],letters) <
		        sizeof spellings[kept])
			kept++;
	}
	return kept;
}

/* Whether a word begins with letters, its marks of quantity left out. */
static int
begins_with_letters(const char *word, const char *letters)
{
	for (; *letters; word++) {
		if (*word == '_' || *word == '^' || *word == '+' || *word == '-')
			continue;
		if (*word != *letters)
			return 0;
		letters++;
	}
	return 1;
}

static int
latin_spelled_as_asked(const generation_pass *pass, const gk_word *form,
                       char spellings[LATIN_SPELLINGS][MAXWORDSIZE], int count)
{
	int index;
	int named;

	if (pass->latin_compound) {
		for (index = 0; index < count; index++)
			if (begins_with_letters(workword_of(form),spellings[index]))
				break;
		if (index >= count)
			return 0;
	}
	if (pass->vocalic_trans && !pass->other_spelling &&
	    !begins_with_letters(workword_of(form),"trans"))
		return 0;
	if (!pass->spelled)
		return 1;
	/*
	 * The engine joins a preverb in one way for each spelling, and the name
	 * tells which is its own: affero, attuli, but adfero, adtuli. Only trans,
	 * which the stem may shorten, is compared as it is written: transfero,
	 * translatum, though the rule for trans before l is tralatum.
	 */
	named = !strcmp(pass->preverbs,"trans")
	            ? begins_with_letters(workword_of(form),"trans") ==
	                  !strcmp(pass->spelled,"trans")
	            : pass->spelling == pass->named_spelling;
	return named != pass->other_spelling;
}

/*
 * *unusable is set when the record failed before any of its forms reached the
 * visitor, so the caller may skip it without exposing a partial record.
 */
static morpheus_generation_status
generate_record(const generation_pass *pass,
                const morpheus_gener_record_view *record, int *unusable)
{
	morpheus_generation_service *service = pass->service;
	const char *preverbs = pass->preverbs;
	size_t *form_count = pass->form_count;
	gk_word input = { 0 };
	gk_word *forms;
	char *keys;
	size_t form;
	int irregular;
	int mode;
	/*
	 * A record that forces its ending states the form and its dialects
	 * itself: eu)-triain hs_ou,masc,aeolic end:a nom sg is the Aeolic and
	 * epic nominative eu)tri/aina, though the ending table names that ending
	 * epic only. Such a form keeps the dialects of all its parts.
	 */
	int stated = strstr(record->keys,"end:") != NULL;
	char spellings[LATIN_SPELLINGS][MAXWORDSIZE];
	int spelling_count = 0;

	set_lemma(&input,pass->lemma);
	set_stem(&input,record->stem);
	keys = record_keys(record->keys,preverbs,
	                   pass->variant ? pass->variant->keys : NULL);
	if (!keys)
		return MORPHEUS_GENERATION_NO_MEMORY;
	irregular = record->kind == MORPHEUS_GENER_RECORD_INDECLINABLE ||
	            record->kind == MORPHEUS_GENER_RECORD_IRREGULAR_VERB;
	if (pass->latin_compound) {
		spelling_count = latin_read_spellings(pass,record->stem,spellings);
		if (spelling_count <= 0) {
			free(keys);
			release_input(&input);
			return spelling_count ? runtime_status(service->context)
			                      : MORPHEUS_GENERATION_OK;
		}
	}
	if (pass->spelling != LATIN_SPELLING_RULE) {
		int flag = pass->spelling == LATIN_SPELLING_D ? D_PREVB : RAW_PREVERB;

		/* The engine reads them on the stem of a form without ending. */
		add_morphflag(morphflags_of(prvb_gstr_of(&input)),flag);
		if (irregular)
			add_morphflag(morphflags_of(stem_gstr_of(&input)),flag);
	}
	mode = record->kind == MORPHEUS_GENER_RECORD_INDECLINABLE ? INDECL : 0;
	forms = irregular
	            ? GenIrregForm(&input,keys,mode)
	            : GenStemForms(&input,keys,0);
	free(keys);
	if (!forms) {
		morpheus_generation_status status = runtime_status(service->context);
		release_input(&input);
		*unusable = status == MORPHEUS_GENERATION_ENGINE_ERROR;
		return status;
	}
	if (morpheus_runtime_context_error(service->context) !=
	    MORPHEUS_RUNTIME_ERROR_NONE) {
		morpheus_generation_status status = runtime_status(service->context);
		release_forms(forms);
		release_input(&input);
		*unusable = status == MORPHEUS_GENERATION_ENGINE_ERROR;
		return status;
	}
	for (form = 0; workword_of(forms + form)[0]; form++) {
		/*
		 * A compound takes verb forms only: some verb records decline
		 * an adjective (:vs:ton os_on comp_only under tei/nw), to which
		 * the engine attaches no preverb.
		 */
		Dialect own;

		if (preverbs && !(stemtype_of(forms + form) & PPARTMASK))
			continue;
		own = dialect_of(forms + form);
		if (pass->variant && !variant_form(pass->variant,preverbs,
		                                   pass->exhaustive,forms + form))
			continue;
		if (pass->respelling && !respelled_form(forms + form,pass->respelling))
			continue;
		if (pass->clitic_accent &&
		    !clitic_accent_form(forms + form,pass->clitic_accent,
		                        record->stem))
			continue;
		if (stated && !morpheus_generation_form_dialect(forms + form,NULL))
			join_dialects(forms + form,own,
			              variant_dialects(pass->variant));
		if (!pass->exhaustive &&
		    !morpheus_generation_form_dialect(forms + form,NULL))
			continue;
		if (!latin_spelled_as_asked(pass,forms + form,spellings,
		                            spelling_count))
			continue;
		if (pass->seen) {
			char reading[MAXWORDSIZE + 64];

			form_reading(forms + form,reading,sizeof reading);
			if (pass->distinct) {
				char exact[MAXWORDSIZE + 160];

				/*
				 * A record of the lemma itself repeats a form when all
				 * that it says of it is the same (primus, a noun and an
				 * adjective, is not); a compound, when the reading is.
				 */
				exact_reading(forms + form,reading,exact,sizeof exact);
				if (surface_set_find(pass->seen,pass->preverbs ? reading
				                                               : exact))
					continue;
				if (!surface_set_add(pass->seen,exact,0)) {
					release_forms(forms);
					release_input(&input);
					return MORPHEUS_GENERATION_NO_MEMORY;
				}
			}
			if (pass->variant && reading_given(pass,forms + form,reading))
				continue;
			if (!keep_reading(pass->variant ? pass->added : pass->seen,
			                  forms + form,reading)) {
				release_forms(forms);
				release_input(&input);
				return MORPHEUS_GENERATION_NO_MEMORY;
			}
		}
		if (*form_count == SIZE_MAX) {
			release_forms(forms);
			release_input(&input);
			return MORPHEUS_GENERATION_ENGINE_ERROR;
		}
		(*form_count)++;
		if (!pass->visitor(forms + form,pass->state)) {
			release_forms(forms);
			release_input(&input);
			return MORPHEUS_GENERATION_STOPPED;
		}
	}
	release_forms(forms);
	release_input(&input);
	return MORPHEUS_GENERATION_OK;
}

morpheus_generation_status
morpheus_generation_service_create(const morpheus_gener_index *index,
                                   morpheus_generation_service **service)
{
	return morpheus_generation_service_create_at_path(index,NULL,service);
}

morpheus_generation_status
morpheus_generation_service_create_at_path(
    const morpheus_gener_index *index, const char *stemlib_path,
    morpheus_generation_service **service)
{
	morpheus_generation_service *created;
	size_t path_length;

	if (!index || !service)
		return MORPHEUS_GENERATION_INVALID;
	*service = NULL;
	created = calloc(1,sizeof *created);
	if (!created)
		return MORPHEUS_GENERATION_NO_MEMORY;
	created->context = morpheus_runtime_context_create();
	if (!created->context) {
		free(created);
		return MORPHEUS_GENERATION_NO_MEMORY;
	}
	if (stemlib_path) {
		path_length = strlen(stemlib_path);
		created->context->stemlib_path = malloc(path_length + 1);
		if (!created->context->stemlib_path) {
			morpheus_runtime_context_destroy(created->context);
			free(created);
			return MORPHEUS_GENERATION_NO_MEMORY;
		}
		memcpy(created->context->stemlib_path,stemlib_path,path_length + 1);
	}
	/* Unusable records are counted by the caller, not reported on stderr. */
	morpheus_runtime_context_set_diagnostics(created->context,0);
	created->index = index;
	created->language = morpheus_gener_index_language(index) ==
	                            MORPHEUS_GENER_LANGUAGE_LATIN
	                        ? LATIN : GREEK;
	*service = created;
	return MORPHEUS_GENERATION_OK;
}

void
morpheus_generation_service_destroy(morpheus_generation_service *service)
{
	if (!service)
		return;
	morpheus_compound_table_destroy(service->compounds);
	morpheus_runtime_context_destroy(service->context);
	free(service);
}

/*
 * The preverb a record names: the value of its last pb: key, or of its last
 * rpb: key (a preverb that is part of the stem, which analysis ignores).
 * A comma joins it to the other keys as a space does (aor2,pb:e)pi/ under
 * au)re/w, which analysis gives to e)paure/w).
 */
typedef struct {
	char value[MAXWORDSIZE];
	int root;
} record_preverb;

static int
find_record_preverb(const char *keys, record_preverb *found)
{
	const char *cursor = keys;
	int seen = 0;

	found->value[0] = 0;
	found->root = 0;
	while (*cursor) {
		size_t length;
		size_t prefix = 0;

		cursor += strspn(cursor," \t,");
		length = strcspn(cursor," \t,");
		if (length > 3 && !strncmp(cursor,"pb:",3))
			prefix = 3;
		else if (length > 4 && !strncmp(cursor,"rpb:",4))
			prefix = 4;
		if (prefix && length - prefix < sizeof found->value) {
			memcpy(found->value,cursor + prefix,length - prefix);
			found->value[length - prefix] = 0;
			found->root = prefix == 4;
			seen = 1;
		}
		cursor += length;
	}
	return seen;
}

/*
 * Whether a record that names its own preverb belongs to the generated
 * lemma, as analysis decides (checkdict.c). A root preverb (rpb:) is part of
 * the lemma's stem: the record belongs to the lemma itself, never to a
 * compound of it. A pb: preverb belongs to the lemma analysis names after
 * it: to the lemma itself when that name is the lemma (a)mfisbhte/w), and
 * otherwise to a compound whose preverbs end with it (the pb:e)pi/ stems of
 * mele/omai to e)pimele/omai).
 */
static morpheus_generation_status
record_belongs(morpheus_generation_service *service, const char *lemma,
               const char *preverbs, const record_preverb *own, int *belongs)
{
	morpheus_compound_status status;

	*belongs = 0;
	if (own->root) {
		*belongs = !preverbs;
		return MORPHEUS_GENERATION_OK;
	}
	if (preverbs) {
		size_t length = strlen(preverbs);
		size_t own_length = strlen(own->value);

		*belongs = length >= own_length &&
		           !strcmp(preverbs + length - own_length,own->value);
		return MORPHEUS_GENERATION_OK;
	}
	status = morpheus_compound_names_lemma(&service->compounds,own->value,lemma,
	                                       belongs);
	return status == MORPHEUS_COMPOUND_OK ? MORPHEUS_GENERATION_OK
	                                      : compound_failure(status);
}

/* Whether keys hold the token: "os_on reg_conj" holds os_on. */
static int
has_key(const char *keys, const char *token)
{
	size_t length = strlen(token);
	const char *found = keys;

	while ((found = strstr(found,token)) != NULL) {
		if ((found == keys || isspace((unsigned char)found[-1]) ||
		     found[-1] == ',') &&
		    (!found[length] || isspace((unsigned char)found[length]) ||
		     found[length] == ','))
			return 1;
		found += length;
	}
	return 0;
}

/*
 * Whether keys name a derivation (a_stem, anw, izw...). In a noun or an
 * adjective, only the lines of a verb's derivation do. Returns 0 when out of
 * memory.
 */
static int
names_derivation(const char *keys, int *named)
{
	gk_string constraints = { 0 };
	gk_word *word;
	char *local = record_keys(keys,NULL,NULL);

	*named = 0;
	word = local ? CreatGkword(1) : NULL;
	if (!word) {
		free(local);
		return 0;
	}
	ScanAsciiKeys(local,word,&constraints,NULL);
	*named = derivtype_of(&constraints) != 0;
	FreeGkword(word);
	free(local);
	return 1;
}

/*
 * Whether a noun or adjective record of a verb is one that analysis never
 * gives to the verb (*apart). Its derivation lists some:
 * - the verbal adjective in -to/s (:aj:fert os_on reg_conj under fe/rw,
 *   :aj:krht os_on a_stem under kera/nnumi), and in the Alpheios data two
 *   others of its class (q-nhsim under qnh/skw, gna^f under kna/ptw). Analysis
 *   reads ferto/s as a lemma of its own, suffix-accented, which the index
 *   holds apart, and this record would only add a recessive fe/rtos;
 * - other nouns and adjectives (blh s_tos under ba/llw, dra^n hs_es under
 *   drai/nw, qhm wn_on under ti/qhmi, la^bht verb_adj1 under lamba/nw), which
 *   the analysis index has among the verbs, where only verb forms are looked
 *   for: analysis reads them under a lemma of their own, or not at all.
 * The verbal adjective in -te/os is a verb_adj2 record, the verb's as analysis
 * reads it, and stays. A suffix-accented record would stay too; the data have
 * no other under a verb. Returns 0 when out of memory.
 */
static int
nominal_of_verb(const morpheus_gener_record_view *record, int *apart)
{
	*apart = 0;
	if ((record->kind != MORPHEUS_GENER_RECORD_ADJECTIVE &&
	     record->kind != MORPHEUS_GENER_RECORD_NOUN) ||
	    has_key(record->keys,"suff_acc") || has_key(record->keys,"verb_adj2"))
		return 1;
	if (has_key(record->keys,"os_on") || has_key(record->keys,"os_h_on")) {
		*apart = record->kind == MORPHEUS_GENER_RECORD_ADJECTIVE;
		return 1;
	}
	return names_derivation(record->keys,apart);
}

/* Whether a record is a clitic, which the clitic pass accents. */
static int
clitic_record(const morpheus_gener_record_view *record)
{
	return has_key(record->keys,"enclitic") ||
	       has_key(record->keys,"proclitic");
}

/*
 * Whether a lemma's records include a verb stem or an irregular verb form
 * (*verbs), and a clitic (*clitics, when not NULL).
 */
static morpheus_generation_status
lemma_has_verbs(const morpheus_generation_service *service,
                const morpheus_gener_lemma_view *entry, int *verbs,
                int *clitics)
{
	uint64_t block_number;

	*verbs = 0;
	if (clitics)
		*clitics = 0;
	for (block_number = entry->first_block;
	     block_number != entry->first_block + entry->block_count;
	     block_number++) {
		morpheus_gener_block_view block;
		uint64_t record_number;

		if (morpheus_gener_index_block(service->index,block_number,&block) !=
		    MORPHEUS_GENER_INDEX_OK)
			return MORPHEUS_GENERATION_INVALID;
		for (record_number = block.first_record;
		     record_number != block.first_record + block.record_count;
		     record_number++) {
			morpheus_gener_record_view record;

			if (morpheus_gener_index_record(service->index,record_number,
			                                &record) !=
			    MORPHEUS_GENER_INDEX_OK)
				return MORPHEUS_GENERATION_INVALID;
			if (record.kind == MORPHEUS_GENER_RECORD_VERB_STEM ||
			    record.kind == MORPHEUS_GENER_RECORD_IRREGULAR_VERB)
				*verbs = 1;
			if (clitics && clitic_record(&record))
				*clitics = 1;
			if (*verbs && (!clitics || *clitics))
				return MORPHEUS_GENERATION_OK;
		}
	}
	return MORPHEUS_GENERATION_OK;
}

/*
 * Whether a Latin compound has a stem that the data mark no_comp in its first
 * forms. The mark is on the stems that compounds change, beside those that
 * they take (caedo, but incido; dedi, but abdidi). The engine reads the key as
 * "no comparison", so that analysis accepts abdedit and incaedit too, and
 * charters write tradedisse: they come with the other spellings of the
 * compound. The compounds that do not change the verb have them first:
 * - those of a preverb of two syllables (circumdedi, circumsteti);
 * - those whose name keeps the simple verb (percaedo, supergredior), except
 *   for a perfect, which they change all the same (credo, credidi).
 */
static int
latin_keeps_simple_stem(const generation_pass *pass, const char *keys)
{
	static const char *const whole[] = { "circum", "ante", "super" };
	size_t item;

	for (item = 0; item != sizeof whole / sizeof whole[0]; item++)
		if (!strcmp(pass->preverbs,whole[item]))
			return 1;
	return pass->spelled && !has_key(keys,"perfstem");
}

/*
 * Generates the records of one index key under the requested lemma. With
 * preverbs, only verb records are composed: analysis reads a preverb only
 * before a verb stem, and attributes adjectives such as a)po/dotos to
 * lemmas of their own. *found is set when the key is in the index.
 */
static morpheus_generation_status
generate_key(const generation_pass *pass, const char *key)
{
	morpheus_generation_service *service = pass->service;
	const char *preverbs = pass->preverbs;
	morpheus_gener_lemma_view entry;
	morpheus_generation_status result = MORPHEUS_GENERATION_OK;
	uint64_t block_number;
	/* The lemma the key holds stems of: -dhme/w holds stems of dhme/w. */
	const char *simple_lemma = key[0] == '-' ? key + 1 : key;
	int verbs = 0;

	switch (morpheus_gener_index_lookup(service->index,key,&entry)) {
	case MORPHEUS_GENER_INDEX_OK:
		break;
	case MORPHEUS_GENER_INDEX_NOT_FOUND:
		return MORPHEUS_GENERATION_OK;
	default:
		return MORPHEUS_GENERATION_INVALID;
	}
	*pass->found = 1;
	if (!preverbs) {
		result = lemma_has_verbs(service,&entry,&verbs,NULL);
		if (result != MORPHEUS_GENERATION_OK)
			return result;
	}
	for (block_number = entry.first_block;
	     block_number != entry.first_block + entry.block_count; block_number++) {
		morpheus_gener_block_view block;
		uint64_t record_number;

		if (morpheus_gener_index_block(service->index,block_number,&block) !=
		    MORPHEUS_GENER_INDEX_OK)
			return MORPHEUS_GENERATION_INVALID;
		for (record_number = block.first_record;
		     record_number != block.first_record + block.record_count;
		     record_number++) {
			morpheus_gener_record_view record;
			record_preverb own;
			int unusable = 0;

			if (morpheus_gener_index_record(service->index,record_number,
			                                &record) !=
			    MORPHEUS_GENER_INDEX_OK)
				return MORPHEUS_GENERATION_INVALID;
			if (preverbs &&
			    record.kind != MORPHEUS_GENER_RECORD_VERB_STEM &&
			    record.kind != MORPHEUS_GENER_RECORD_IRREGULAR_VERB)
				continue;
			if (pass->latin_compound &&
			    pass->changed_stems !=
			        (has_key(record.keys,"no_comp") &&
			         !latin_keeps_simple_stem(pass,record.keys)))
				continue;
			/*
			 * Only a stem takes or leaves the augment: an irregular
			 * form is spelled out with its own.
			 */
			if (pass->unaugmented &&
			    record.kind != MORPHEUS_GENER_RECORD_VERB_STEM)
				continue;
			if (pass->nu_movable &&
			    ((record.kind != MORPHEUS_GENER_RECORD_INDECLINABLE &&
			      record.kind != MORPHEUS_GENER_RECORD_IRREGULAR_VERB) ||
			     has_key(record.keys,NU_MOVABLE_KEYS)))
				continue;
			if (pass->clitic_accent && !clitic_record(&record))
				continue;
			if (!pass->exhaustive &&
			    has_key(record.keys,MORPHEUS_GENER_OTHER_RULE))
				continue;
			if (verbs) {
				int apart;

				if (!nominal_of_verb(&record,&apart))
					return MORPHEUS_GENERATION_NO_MEMORY;
				if (apart)
					continue;
			}
			if (find_record_preverb(record.keys,&own)) {
				int belongs;

				result = record_belongs(service,simple_lemma,preverbs,&own,
				                        &belongs);
				if (result != MORPHEUS_GENERATION_OK)
					return result;
				if (!belongs)
					continue;
			}
			result = generate_record(pass,&record,&unusable);
			if (service->context->data_file_unreadable)
				return MORPHEUS_GENERATION_UNREADABLE;
			if (unusable && pass->skipped_records) {
				/* A record the engine cannot generate leaves the others usable. */
				morpheus_runtime_context_clear_error(service->context);
				/* A variant pass reads records the plain pass counted. */
				if (!pass->variant && !pass->read_again)
					(*pass->skipped_records)++;
				result = MORPHEUS_GENERATION_OK;
				continue;
			}
			if (result != MORPHEUS_GENERATION_OK)
				return result;
		}
	}
	return result;
}

/*
 * A compound is generated from the records of its simple verb, under the
 * simple verb's key and, for stems that analysis accepts only after a
 * preverb, under the same key prefixed with '-' (-dhme/w), which the
 * preparer reserves for them and no request can name.
 */
static morpheus_generation_status
generate_decomposition(generation_pass *pass,
                       const morpheus_compound_decomposition *decomposition)
{
	char reserved[MAXWORDSIZE + 1];
	morpheus_generation_status result;

	pass->preverbs = decomposition->preverbs;
	result = generate_key(pass,decomposition->lemma);
	if (result != MORPHEUS_GENERATION_OK)
		return result;
	reserved[0] = '-';
	memcpy(reserved + 1,decomposition->lemma,strlen(decomposition->lemma) + 1);
	return generate_key(pass,reserved);
}

/*
 * A compound listed as its own decomposition (a)mfi/-a)mfisbhte/w) adds
 * nothing to the lemma's own records but duplicates.
 */
static int
composes(const morpheus_compound_decomposition *decomposition,
         const char *lemma)
{
	return strcmp(decomposition->lemma,lemma) != 0;
}

/*
 * Ends a pass: its forms join those returned before the next pass compares
 * with them.
 */
static morpheus_generation_status
end_pass(generation_pass *pass, morpheus_generation_status result)
{
	if (result == MORPHEUS_GENERATION_OK &&
	    !surface_set_merge(pass->seen,pass->added))
		result = MORPHEUS_GENERATION_NO_MEMORY;
	surface_set_free(pass->added);
	return result;
}

/*
 * Whether a variant is one that the table of preverbs does not name, and that
 * analysis finds by the sounds that meet whatever the verb: the preverb kept
 * whole (e)pih/ndane, but also sunba/llw), and the consonant doubled after it
 * (a)pollh/gw, but also sumbba/llw). Only an exhaustive request returns them.
 */
static int
sounds_make(const morpheus_preverb_variant *variant)
{
	return !variant->prefixes && (strstr(variant->keys,"raw_preverb") ||
	                              strstr(variant->keys,"doubled_cons"));
}

/* The variants of every preverb of a compound, each once. */
#define MAX_COMPOUND_VARIANTS 64

/*
 * The variants of a compound's preverbs that analysis accepts (apocope, ἐς for
 * εἰς, the augment before the preverb, psilosis...). In a compound of several
 * preverbs, the engine spells ἐς, ξυν-, ποτι-... wherever the preverb stands,
 * but applies the variants that depend on what follows to the last preverb
 * alone, so the others have only the former.
 */
static morpheus_generation_status
compound_variants(generation_pass *pass, const char *preverbs,
                  morpheus_preverb_variant *found, size_t *count)
{
	const char *cursor = preverbs;

	*count = 0;
	pass->several_preverbs = strchr(preverbs,',') != NULL;
	while (*cursor) {
		const morpheus_preverb_variant *variants = NULL;
		char preverb[MAXWORDSIZE];
		size_t length = strcspn(cursor,",");
		int last = !cursor[length];
		size_t variant_count = 0;
		size_t variant;
		morpheus_compound_status status;

		if (length >= sizeof preverb)
			return MORPHEUS_GENERATION_OK;
		memcpy(preverb,cursor,length);
		preverb[length] = 0;
		status = morpheus_compound_preverb_variants(
		    &pass->service->compounds,preverb,&variants,&variant_count);
		if (status != MORPHEUS_COMPOUND_OK)
			return compound_failure(status);
		for (variant = 0; variant != variant_count; variant++) {
			const char *keys = variants[variant].keys;
			size_t known;

			if (!last &&
			    (strstr(keys,"apocope") || strstr(keys,"doubled_cons") ||
			     strstr(keys,"prevb_augment") ||
			     strstr(keys,"elide_preverb") ||
			     strstr(keys,"unasp_preverb")))
				continue;
			if (pass->several_preverbs && strstr(keys,"raw_preverb"))
				continue;
			/*
			 * Analysis finds eni between two preverbs, and then reads
			 * nothing: proenikatoi/kize, of proegkatoiki/zw.
			 */
			if (!last && cursor != preverbs && strstr(keys,"en_to_eni"))
				continue;
			if (!pass->exhaustive && sounds_make(variants + variant))
				continue;
			for (known = 0; known != *count; known++)
				if (!strcmp(found[known].keys,keys))
					break;
			if (known == *count && known != MAX_COMPOUND_VARIANTS)
				found[(*count)++] = variants[variant];
		}
		cursor += length + (last ? 0 : 1);
	}
	return MORPHEUS_GENERATION_OK;
}

/*
 * The variants are generated after the plain forms, from the same records with
 * the variant's flags; a variant returns only the forms its flags change.
 */
static morpheus_generation_status
generate_variants(generation_pass *pass,
                  const morpheus_compound_decomposition *decomposition)
{
	morpheus_preverb_variant variants[MAX_COMPOUND_VARIANTS];
	size_t count;
	size_t variant;
	morpheus_generation_status result =
	    compound_variants(pass,decomposition->preverbs,variants,&count);

	for (variant = 0; variant != count && result == MORPHEUS_GENERATION_OK;
	     variant++) {
		surface_set added = { 0 };

		pass->variant = variants + variant;
		pass->added = &added;
		result = end_pass(pass,generate_decomposition(pass,decomposition));
		surface_set_free(&added);
	}
	pass->variant = NULL;
	pass->added = NULL;
	return result;
}

/*
 * The unaugmented forms of the lemma and of its compounds come last, from
 * their verb stems with the key unaugmented, then those of the preverb
 * variants other than the augment before the preverb (apocope, psilosis:
 * a)pi/kato). Like a variant, the pass returns only the forms and readings
 * that differ from those already returned.
 */
static morpheus_generation_status
generate_unaugmented(generation_pass *pass,
                     const morpheus_compound_decomposition *decompositions,
                     size_t count)
{
	morpheus_generation_status result;
	surface_set added = { 0 };
	size_t item;

	pass->unaugmented = 1;
	pass->variant = &unaugmented_variant;
	pass->added = &added;
	pass->preverbs = NULL;
	result = generate_key(pass,pass->lemma);
	for (item = 0; item != count && result == MORPHEUS_GENERATION_OK; item++)
		if (composes(decompositions + item,pass->lemma))
			result = generate_decomposition(pass,decompositions + item);
	result = end_pass(pass,result);
	for (item = 0; pass->preverb_variants && item != count &&
	               result == MORPHEUS_GENERATION_OK; item++) {
		morpheus_preverb_variant variants[MAX_COMPOUND_VARIANTS];
		size_t variant_count;
		size_t variant;

		if (!composes(decompositions + item,pass->lemma))
			continue;
		result = compound_variants(pass,decompositions[item].preverbs,variants,
		                           &variant_count);
		for (variant = 0; variant != variant_count &&
		                  result == MORPHEUS_GENERATION_OK; variant++) {
			char keys[256];
			morpheus_preverb_variant combined;

			if (strstr(variants[variant].keys,"prevb_augment"))
				continue;
			if ((size_t)snprintf(keys,sizeof keys,"%s %s",
			                     variants[variant].keys,UNAUGMENTED_KEYS) >=
			    sizeof keys)
				continue;
			combined.keys = keys;
			combined.prefixes = variants[variant].prefixes;
			pass->variant = &combined;
			result = end_pass(pass,
			                  generate_decomposition(pass,decompositions + item));
		}
	}
	surface_set_free(&added);
	pass->unaugmented = 0;
	pass->variant = NULL;
	pass->added = NULL;
	pass->preverbs = NULL;
	return result;
}

/*
 * The irregular forms of the lemma and of its compounds that take a movable
 * nu, with it, after every other form; like a variant, the pass returns only
 * the forms and readings not already returned, so a form the data spell out
 * with its nu comes once.
 */
static morpheus_generation_status
generate_nu_movable(generation_pass *pass,
                    const morpheus_compound_decomposition *decompositions,
                    size_t count)
{
	morpheus_generation_status result;
	surface_set added = { 0 };
	size_t item;

	pass->nu_movable = 1;
	pass->variant = &nu_movable_variant;
	pass->added = &added;
	pass->preverbs = NULL;
	result = generate_key(pass,pass->lemma);
	for (item = 0; item != count && result == MORPHEUS_GENERATION_OK; item++)
		if (composes(decompositions + item,pass->lemma))
			result = generate_decomposition(pass,decompositions + item);
	result = end_pass(pass,result);
	surface_set_free(&added);
	pass->nu_movable = 0;
	pass->variant = NULL;
	pass->added = NULL;
	pass->preverbs = NULL;
	return result;
}

/*
 * The forms of a compound of pro/ with the vowels contracted, and the nominals
 * of su/n with cu- (see respelled_form). Like a variant, the pass returns only
 * the forms not already returned.
 */
static morpheus_generation_status
generate_respelled(generation_pass *pass,
                   const morpheus_compound_decomposition *decompositions,
                   size_t count)
{
	static const char *const contracted[] = {
		"pro/", "su/n,pro/", "a)nti/,pro/"
	};
	static const morpheus_preverb_variant respelled = { "", NULL };
	morpheus_generation_status result = MORPHEUS_GENERATION_OK;
	surface_set added = { 0 };
	size_t item;
	size_t preverb;

	pass->variant = &respelled;
	pass->added = &added;
	pass->respelling = SPELLING_PROU;
	for (item = 0; item != count && result == MORPHEUS_GENERATION_OK; item++) {
		if (!composes(decompositions + item,pass->lemma))
			continue;
		for (preverb = 0; preverb != sizeof contracted / sizeof *contracted;
		     preverb++)
			if (!strcmp(decompositions[item].preverbs,contracted[preverb]))
				break;
		if (preverb != sizeof contracted / sizeof *contracted)
			result = generate_decomposition(pass,decompositions + item);
	}
	pass->preverbs = NULL;
	if (result == MORPHEUS_GENERATION_OK && !strncmp(pass->lemma,"su",2)) {
		pass->respelling = SPELLING_CU;
		result = generate_key(pass,pass->lemma);
	}
	result = end_pass(pass,result);
	surface_set_free(&added);
	pass->respelling = 0;
	pass->variant = NULL;
	pass->added = NULL;
	return result;
}

/*
 * The accented clitics of the lemma come last (see clitic_accent_form):
 * with their acute, then with their acute and a movable nu (ei)si/n), then with
 * the accents of some of them alone. Clitics are the lemma's own irregular forms: a compound accents
 * its preverb.
 */
static morpheus_generation_status
generate_clitic_accents(generation_pass *pass)
{
	static const struct {
		const morpheus_preverb_variant *variant;
		int accent;
	} steps[] = {
		{ &clitic_variant, CLITIC_LAST },
		{ &nu_movable_variant, CLITIC_LAST },
		{ &clitic_variant, CLITIC_CIRCUMFLEX },
		{ &clitic_variant, CLITIC_PENULT },
		{ &nu_movable_variant, CLITIC_PENULT }
	};
	morpheus_generation_status result = MORPHEUS_GENERATION_OK;
	morpheus_gener_lemma_view entry;
	size_t step;
	int verbs;
	int clitics;

	/* Most lemmas have no clitic: one look at their records spares the passes. */
	switch (morpheus_gener_index_lookup(pass->service->index,pass->lemma,
	                                    &entry)) {
	case MORPHEUS_GENER_INDEX_OK:
		break;
	case MORPHEUS_GENER_INDEX_NOT_FOUND:
		return MORPHEUS_GENERATION_OK;
	default:
		return MORPHEUS_GENERATION_INVALID;
	}
	result = lemma_has_verbs(pass->service,&entry,&verbs,&clitics);
	if (result != MORPHEUS_GENERATION_OK || !clitics)
		return result;
	pass->preverbs = NULL;
	for (step = 0; step != sizeof steps / sizeof steps[0] &&
	               result == MORPHEUS_GENERATION_OK; step++) {
		surface_set added = { 0 };

		pass->variant = steps[step].variant;
		pass->clitic_accent = steps[step].accent;
		pass->nu_movable = steps[step].variant == &nu_movable_variant;
		pass->added = &added;
		result = end_pass(pass,generate_key(pass,pass->lemma));
		surface_set_free(&added);
	}
	pass->clitic_accent = 0;
	pass->nu_movable = 0;
	pass->variant = NULL;
	pass->added = NULL;
	return result;
}

/*
 * The letters that begin the forms of a listed Latin compound, as its name
 * spells its preverb: trans in transeo, red in redeo, af in affero. Returns 0
 * when the name changes the simple verb too (conficio, from facio), so that
 * it does not tell.
 */
static int
named_spelling(const char *lemma,
               const morpheus_compound_decomposition *decomposition,
               char *letters, size_t size)
{
	size_t name = strcspn(lemma,"#");
	size_t simple = strcspn(decomposition->lemma,"#");

	if (!decomposition->listed || name <= simple || name - simple >= size ||
	    memcmp(lemma + name - simple,decomposition->lemma,simple))
		return 0;
	memcpy(letters,lemma,name - simple);
	letters[name - simple] = 0;
	return 1;
}

/*
 * The forms of a Latin compound: first those spelled as the name of the verb
 * spells its preverb, or, when the name does not tell, as the engine's rules
 * do; then, unless the preverb variants are left out, the other spellings that
 * analysis reads. A form comes once, with the first of its spellings.
 */
static morpheus_generation_status
generate_latin_compound(generation_pass *pass,
                        const morpheus_compound_decomposition *decomposition)
{
	static const latin_spelling spellings[] = {
		LATIN_SPELLING_RULE, LATIN_SPELLING_RAW, LATIN_SPELLING_D
	};
	morpheus_compound_decomposition listed = *decomposition;
	const char *preverb;
	char letters[MAXWORDSIZE];
	int named = named_spelling(pass->lemma,decomposition,letters,
	                           sizeof letters);
	morpheus_generation_status result = MORPHEUS_GENERATION_OK;
	int other;
	size_t item;

	/*
	 * The list of compounds may write a preverb as the verb does (red-eo,
	 * prod-eo), or without its quantity (de, which the table has as de_).
	 */
	preverb = preverb_read_as(decomposition->preverbs);
	if (preverb && *preverb && strlen(preverb) < sizeof listed.preverbs) {
		strcpy(listed.preverbs,preverb);
		decomposition = &listed;
	}

	/* Analysis reads one preverb before a Latin verb, never two. */
	if (strchr(decomposition->preverbs,','))
		return MORPHEUS_GENERATION_OK;
	pass->vocalic_trans = !strcmp(decomposition->preverbs,"trans") &&
	                      (decomposition->lemma[0] == 'e' ||
	                       decomposition->lemma[0] == 'i');
	pass->latin_compound = 1;
	pass->named_spelling = LATIN_SPELLING_RULE;
	if (named) {
		latin_joins(letters,decomposition->lemma,&pass->named_spelling);
		/* The list also reads absum as abs-sum, and offero as op-fero. */
		if ((!strcmp(decomposition->preverbs,"abs") ||
		     !strcmp(decomposition->preverbs,"op")) &&
		    strcmp(letters,decomposition->preverbs))
			pass->named_spelling = LATIN_SPELLING_NONE;
	}
	/*
	 * First what a request without preverb variants returns, so that the
	 * variants add to it and change nothing of it.
	 */
	for (other = 0; other <= pass->preverb_variants; other++) {
		for (pass->changed_stems = 0;
		     pass->changed_stems <= pass->preverb_variants;
		     pass->changed_stems++) {
			pass->read_again = other;
			for (item = 0; item != sizeof spellings / sizeof spellings[0] &&
			               result == MORPHEUS_GENERATION_OK; item++) {
				if (!named && other != (item != 0))
					continue;
				pass->spelling = spellings[item];
				pass->spelled = named ? letters : NULL;
				pass->other_spelling = other;
				result = generate_decomposition(pass,decomposition);
				pass->read_again = 1;
			}
		}
	}
	pass->latin_compound = 0;
	pass->changed_stems = 0;
	pass->read_again = 0;
	pass->spelling = LATIN_SPELLING_RULE;
	pass->spelled = NULL;
	pass->named_spelling = LATIN_SPELLING_RULE;
	pass->other_spelling = 0;
	pass->vocalic_trans = 0;
	pass->preverbs = NULL;
	return result;
}

/* Whether a name has an ending that dictionaries cite a Latin verb by. */
static int
cites_latin_verb(const char *lemma)
{
	static const char *const endings[] = {
		/* affero, absum, distaedet, depotitur, perodi */
		"o", "or", "m", "t", "tur", "i", "re"
	};
	size_t length = strcspn(lemma,"#");
	size_t item;

	for (item = 0; item != sizeof endings / sizeof endings[0]; item++) {
		size_t size = strlen(endings[item]);

		if (length > size &&
		    !memcmp(lemma + length - size,endings[item],size))
			return 1;
	}
	return 0;
}

/*
 * Whether the list of compound verbs names a verb here. 343 of its 960 Latin
 * entries name another word, which only happens to begin with the letters of a
 * preverb: senator as se-nato, auris as a-uro, avide as a-video. Analysis then
 * reads senatat as a form of senator; generation does not repeat it.
 */
static morpheus_generation_status
latin_compound_name(generation_pass *pass, const char *lemma, int *verb)
{
	morpheus_gener_lemma_view entry;

	switch (morpheus_gener_index_lookup(pass->service->index,lemma,&entry)) {
	case MORPHEUS_GENER_INDEX_OK:
		return lemma_has_verbs(pass->service,&entry,verb,NULL);
	case MORPHEUS_GENER_INDEX_NOT_FOUND:
		*verb = cites_latin_verb(lemma);
		return MORPHEUS_GENERATION_OK;
	default:
		return MORPHEUS_GENERATION_INVALID;
	}
}

static morpheus_generation_status
generate_latin_lemma(generation_pass *pass, const char *lemma)
{
	morpheus_compound_decomposition *decompositions = NULL;
	size_t count = 0;
	size_t item;
	int verb = 0;
	morpheus_generation_status result;
	morpheus_compound_status status;

	status = morpheus_compound_decompositions(&pass->service->compounds,lemma,
	                                          &decompositions,&count);
	if (status != MORPHEUS_COMPOUND_OK)
		return compound_failure(status);
	pass->lemma = lemma;
	pass->preverbs = NULL;
	result = generate_key(pass,lemma);
	if (count && result == MORPHEUS_GENERATION_OK)
		result = latin_compound_name(pass,lemma,&verb);
	for (item = 0; item != count && result == MORPHEUS_GENERATION_OK; item++)
		if (composes(decompositions + item,lemma) &&
		    (verb || !decompositions[item].listed))
			result = generate_latin_compound(pass,decompositions + item);
	free(decompositions);
	return result;
}

/*
 * The forms of one Greek lemma: its own and those of the compounds of its
 * name, then the passes that add to them.
 */
static morpheus_generation_status
generate_greek_lemma(generation_pass *pass, const char *lemma)
{
	const unsigned flags = pass->flags;
	morpheus_compound_decomposition *decompositions = NULL;
	morpheus_generation_status result = MORPHEUS_GENERATION_OK;
	morpheus_compound_status compounds;
	size_t count = 0;
	size_t item;

	compounds = morpheus_compound_decompositions(&pass->service->compounds,
	                                             lemma,&decompositions,&count);
	if (compounds != MORPHEUS_COMPOUND_OK)
		return compound_failure(compounds);
	pass->lemma = lemma;
	pass->preverbs = NULL;
	pass->preverb_variants = 0;
	for (item = 0; item != count; item++)
		if (composes(decompositions + item,lemma))
			pass->preverb_variants = 1;
	if (flags & MORPHEUS_GENERATION_SERVICE_NO_PREVERB_VARIANTS)
		pass->preverb_variants = 0;
	result = generate_key(pass,lemma);
	for (item = 0; item != count && result == MORPHEUS_GENERATION_OK; item++)
		if (composes(decompositions + item,lemma))
			result = generate_decomposition(pass,decompositions + item);
	for (item = 0; pass->preverb_variants && item != count &&
	               result == MORPHEUS_GENERATION_OK; item++)
		if (composes(decompositions + item,lemma))
			result = generate_variants(pass,decompositions + item);
	if (!(flags & MORPHEUS_GENERATION_SERVICE_NO_UNAUGMENTED) &&
	    result == MORPHEUS_GENERATION_OK)
		result = generate_unaugmented(pass,decompositions,count);
	if (!(flags & MORPHEUS_GENERATION_SERVICE_NO_NU_MOVABLE) &&
	    result == MORPHEUS_GENERATION_OK)
		result = generate_nu_movable(pass,decompositions,count);
	if (!(flags & MORPHEUS_GENERATION_SERVICE_NO_PREVERB_VARIANTS) &&
	    result == MORPHEUS_GENERATION_OK)
		result = generate_respelled(pass,decompositions,count);
	if (!(flags & MORPHEUS_GENERATION_SERVICE_NO_CLITIC_ACCENTS) &&
	    result == MORPHEUS_GENERATION_OK)
		result = generate_clitic_accents(pass);
	free(decompositions);
	return result;
}

/* Latin has no augment, movable nu or accent, so none of the Greek passes. */
static morpheus_generation_status
generate_lemma(generation_pass *pass, const char *lemma)
{
	return pass->service->language == LATIN ? generate_latin_lemma(pass,lemma)
	                                        : generate_greek_lemma(pass,lemma);
}

/*
 * The data number homographs, and a name without a number stands for them all:
 * the forms are those of the lemma and the compound of that name, if any, and
 * of each numbered homograph, each under its own lemma. The bare name is often
 * one homograph among the others, and not the commoner: w(/ra is an Ionic word
 * and w(/ra2 the season, o(do/s a stray proodou= beside o(do/s1 and o(do/s2,
 * os both os#1, the mouth, and os#2, the bone. Latin numbers with a mark
 * (dico#1, dicare; dico#2, dicere), but nine of its lemmas have their number
 * without it, as all Greek ones do: caro2, intercido1.
 */
#define MAX_HOMOGRAPHS 9

static morpheus_generation_status
generate_named(generation_pass *pass, const char *lemma)
{
	static const char *const marks[] = { "", "#" };
	char homograph[MAXWORDSIZE];
	morpheus_gener_lemma_view entry;
	morpheus_generation_status result;
	size_t mark;
	int number;

	result = generate_lemma(pass,lemma);
	if (result != MORPHEUS_GENERATION_OK || strchr(lemma,'#') ||
	    (lemma[strlen(lemma) - 1] >= '0' && lemma[strlen(lemma) - 1] <= '9'))
		return result;
	switch (morpheus_gener_index_lookup(pass->service->index,lemma,&entry)) {
	case MORPHEUS_GENER_INDEX_OK:
	case MORPHEUS_GENER_INDEX_NOT_FOUND:
		break;
	default:
		return MORPHEUS_GENERATION_INVALID;
	}
	for (mark = pass->service->language == LATIN ? 2 : 1; mark-- != 0;) {
		for (number = 1; number <= MAX_HOMOGRAPHS &&
		                 result == MORPHEUS_GENERATION_OK; number++) {
			int length = snprintf(homograph,sizeof homograph,"%s%s%d",
			                      lemma,marks[mark],number);

			if (length < 0 || (size_t)length >= sizeof homograph)
				break;
			surface_set_free(pass->seen);
			result = generate_lemma(pass,homograph);
		}
	}
	return result;
}

morpheus_generation_status
morpheus_generation_service_generate(morpheus_generation_service *service,
                                     const char *canonical_lemma,
                                     morpheus_generation_visitor visitor,
                                     void *state, size_t *form_count,
                                     size_t *skipped_records)
{
	return morpheus_generation_service_generate_flags(
	    service,canonical_lemma,0,visitor,state,form_count,skipped_records);
}

morpheus_generation_status
morpheus_generation_service_generate_flags(
    morpheus_generation_service *service, const char *canonical_lemma,
    unsigned flags, morpheus_generation_visitor visitor, void *state,
    size_t *form_count, size_t *skipped_records)
{
	morpheus_runtime_context *previous;
	morpheus_generation_status result = MORPHEUS_GENERATION_OK;
	surface_set seen = { 0 };
	generation_pass pass = { 0 };
	int found = 0;

	if (!service || !canonical_lemma || !*canonical_lemma || !visitor ||
	    !form_count ||
	    (flags & ~(MORPHEUS_GENERATION_SERVICE_NO_PREVERB_VARIANTS|
	               MORPHEUS_GENERATION_SERVICE_NO_UNAUGMENTED|
	               MORPHEUS_GENERATION_SERVICE_NO_NU_MOVABLE|
	               MORPHEUS_GENERATION_SERVICE_NO_CLITIC_ACCENTS|
	               MORPHEUS_GENERATION_SERVICE_EXHAUSTIVE)))
		return MORPHEUS_GENERATION_INVALID;
	*form_count = 0;
	if (skipped_records)
		*skipped_records = 0;
	/* Keys beginning with '-' hold compound-only stems, not lemmas. */
	if (canonical_lemma[0] == '-')
		return MORPHEUS_GENERATION_NOT_FOUND;
	previous = morpheus_runtime_context_activate(service->context);
	morpheus_runtime_context_set_language(service->context,service->language);
	morpheus_runtime_context_clear_error(service->context);
	service->context->data_file_unreadable = 0;
	pass.service = service;
	pass.flags = flags;
	pass.seen = &seen;
	pass.visitor = visitor;
	pass.state = state;
	pass.form_count = form_count;
	pass.skipped_records = skipped_records;
	pass.found = &found;
	pass.exhaustive = (flags & MORPHEUS_GENERATION_SERVICE_EXHAUSTIVE) != 0;
	if (service->language == LATIN) {
		pass.distinct = 1;
		pass.preverb_variants =
		    !(flags & MORPHEUS_GENERATION_SERVICE_NO_PREVERB_VARIANTS);
	}
	result = generate_named(&pass,canonical_lemma);
	/* A step may have gone on without a file it could not read: do not. */
	if (result == MORPHEUS_GENERATION_OK &&
	    service->context->data_file_unreadable)
		result = MORPHEUS_GENERATION_UNREADABLE;
	morpheus_runtime_context_activate(previous);
	surface_set_free(&seen);
	if (result == MORPHEUS_GENERATION_OK && !found)
		return MORPHEUS_GENERATION_NOT_FOUND;
	return result;
}
