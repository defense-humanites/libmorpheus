/* SPDX-License-Identifier: MPL-2.0 */

#ifndef MORPHEUS_RUNTIME_CONTEXT_INTERNAL_H
#define MORPHEUS_RUNTIME_CONTEXT_INTERNAL_H

#include <gkstring.h>
#include <endtags.h>
#include <endindex.h>
#include "morphargs.h"

#include "runtime_context.h"

#define MORPHEUS_END_CACHE_SIZE 45
/* What is_preverb() found of the beginning of a word. */
#define MORPHEUS_PREVERB_MEMO_SIZE 128
typedef struct {
	char raw[MAXWORDSIZE];		/* empty: none */
	char full[MAXWORDSIZE];
	MorphFlags flags[MORPHFLAG_STORAGE_BYTES];
	Dialect dialect;
	int found;
} morpheus_preverb_memo;

/* Stem index files kept open per context by ChckFullIndex(). */
#define MORPHEUS_INDEX_FILE_CACHE_SIZE 4
#define MORPHEUS_DERIVATION_BUFFER_COUNT 4
#define MORPHEUS_DERIVATION_CACHE_SIZE 12
/* What CompatKeys() made of the keys of a stem and those of a suffix. */
#define MORPHEUS_COMPAT_MEMO_SIZE 64
typedef struct {
	char *keys;			/* the two together; NULL: none */
	size_t first_length;
	gk_string result;
	int derived;
	int compatible;
} morpheus_compat_memo;

#define MORPHEUS_AUGMENT_STEM_COUNT 12
#define MORPHEUS_POSSIBLE_STEM_COUNT 10
#define MORPHEUS_IRREGULAR_FORM_COUNT 3
#define MORPHEUS_BYTE_TABLE_SIZE 256

/* What chckstem() found of a verb stem; */
#define MORPHEUS_STEM_MEMO_SIZE 128
typedef struct {
	char stem[MAXWORDSIZE];
	char *keys;		/* NULL: none */
	int found;
	int used;
} morpheus_stem_memo;

struct morpheus_runtime_context {
	int language;
	int heap_allocated;
	char *stemlib_path;
	void *public_generation_index;
	void *public_generation_service;
	void (*public_generation_cleanup)(struct morpheus_runtime_context *);
	unsigned char beta_table[MORPHEUS_BYTE_TABLE_SIZE];
	int beta_table_initialized;
	morpheus_preverb_memo *preverb_memo;
	int preverb_memo_language;
	char *hidden_morphflag_table;
	char *preverb_morphflag_table;
	gk_string *raw_preverb_table;
	int raw_preverb_count;
	int raw_preverb_language;
	/*
	 * The raw preverbs by first letter: 1 plus the place of the first one with
	 * it, then of the next one after each; 0 ends the chain.
	 */
	int raw_preverb_first[MORPHEUS_BYTE_TABLE_SIZE];
	int *raw_preverb_next;
	gk_string *vowel_contraction_table;
	int vowel_contraction_count;
	int vowel_contraction_language;
	gk_string *consonant_euphony_table;
	int consonant_euphony_count;
	int consonant_euphony_language;
	gk_string *ending_cache[MORPHEUS_END_CACHE_SIZE];
	int ending_cache_current;
	/* The number of endings in each cached table. */
	int ending_cache_counts[MORPHEUS_END_CACHE_SIZE];
	int ending_cache_language;
	int ending_cache_initialized;
	int ending_start_match;
	FILE *suffix_table_file;
	char *index_file_paths[MORPHEUS_INDEX_FILE_CACHE_SIZE];
	/* descriptors, each meaningful where its path is set */
	int index_files[MORPHEUS_INDEX_FILE_CACHE_SIZE];
	int suffix_table_unavailable;
	gk_string *ending_store;
	int ending_store_count;
	int ending_store_max_string;
	endind *dictionary_entry_index;
	endind *compound_verb_index;
	endind *verb_ending_index;
	endind *derivation_ending_index;
	endind *nominal_ending_index;
	endind *verb_stem_index;
	endtags *verb_dictionary_tags;
	endtags *nominal_dictionary_tags;
	endtags *lemma_dictionary_tags;
	int verb_dictionary_tag_count;
	int nominal_dictionary_tag_count;
	int lemma_dictionary_tag_count;
	int dictionary_tag_language;
	int dictionary_tag_hq_mode;
	int dictionary_tags_initialized;
	int dictionary_hq_mode;
	int dictionary_hq_availability_checked;
	int dictionary_hq_available;
	int dictionary_hq_availability_language;
	gk_string *derivation_stem_buffers[MORPHEUS_DERIVATION_BUFFER_COUNT];
	gk_string *derivation_quantity_buffers[MORPHEUS_DERIVATION_BUFFER_COUNT];
	int derivation_buffers_initialized;
	char derivation_cache_stems[MORPHEUS_DERIVATION_CACHE_SIZE]
		[MAXWORDSIZE+1];
	char *derivation_cache_keys[MORPHEUS_DERIVATION_CACHE_SIZE];
	int derivation_cache_index;
	morpheus_stem_memo *stem_memo;
	int stem_memo_language;
	int stem_memo_hq_mode;
	int derivation_cache_language;
	int derivation_cache_initialized;
	morpheus_compat_memo *compat_memo;
	int compat_memo_language;
	int derivation_checked_suffixes;
	int derivation_checked_stems;
	int derivation_real_stems;
	char **compound_head_table;
	int compound_head_count;
	int compound_head_capacity;
	int compound_head_table_initialized;
	char *analysis_print_buffer;
	size_t analysis_print_capacity;
	char analysis_previous_lemma[MAXWORDSIZE];
	char analysis_previous_word[MAXWORDSIZE];
	char analysis_previous_stem[MAXWORDSIZE];
	int analysis_current_number;
	gk_string *analysis_augmented_stems[MORPHEUS_AUGMENT_STEM_COUNT];
	gk_string *analysis_augmented_quantities[MORPHEUS_AUGMENT_STEM_COUNT];
	int analysis_augmented_stems_initialized;
	gk_string *analysis_possible_stems[MORPHEUS_POSSIBLE_STEM_COUNT];
	char *analysis_possible_keys[MORPHEUS_POSSIBLE_STEM_COUNT];
	int analysis_possible_stems_initialized;
	char *analysis_irregular_forms[MORPHEUS_IRREGULAR_FORM_COUNT];
	char *analysis_irregular_keys[MORPHEUS_IRREGULAR_FORM_COUNT];
	int analysis_irregular_buffers_initialized;
	int analysis_crasis_disabled;
	int analysis_quick_enabled;
	/* The spellings tried so far of the word being analyzed. */
	int analysis_spellings_tried;
	Dialect analysis_wanted_dialects;
	int analysis_wanted_dialects_initialized;
	int analysis_total_analyses;
	int analysis_total_lemmas;
	int analysis_storage_error;
	int smarta_greek_table[256];
	int smarta_accent_table[256];
	int smarta_tables_initialized;
	int smarta_current_font;
	int smarta_character_style;
	char *smk_beta_table[257];
	char *smarta_beta_table[257];
	char **active_inverse_conversion_table;
	char inverse_smarta_characters[257];
	int inverse_conversion_tables_initialized;
	int inverse_conversion_from_smk;
	int inverse_conversion_current_font;
	Morph_args *stem_type_arguments;
	Morph_args *derivation_type_arguments;
	Morph_args *domain_arguments;
	const Morph_args **morph_key_table;
	int morph_key_stem_count;
	int morph_key_derivation_count;
	int morph_key_domain_count;
	int morph_key_count;
	int morph_keys_initialized;
	int morph_key_language;
	int files_opened;
	/* Zero keeps the inherited diagnostics on standard error. */
	int diagnostics_silenced;
	morpheus_runtime_error runtime_error;
	/*
	 * Set when a data file that may exist could not be opened (no file
	 * descriptor left, no permission), or could not be read. Data may lack a
	 * file, and the callers go on without it; generation must not go on
	 * without one it could not read. Only generation looks at it, and clears
	 * it at each request.
	 */
	int data_file_unreadable;
	char volume_name[128];
};

int morpheus_runtime_string_append(char *destination, const char *source,
                                   size_t capacity);

morpheus_runtime_context *morpheus_runtime_context_current(void);

#endif
