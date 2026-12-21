#define _POSIX_C_SOURCE 200809L

// SPDX-License-Identifier: MPL-2.0

#include <ctype.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <gkstring.h>

#include "../src/gener/derivation.h"
#include "../src/includes/prntflags.h"
#include "../src/morphlib/setlang.proto.h"

#define LINE_CAPACITY 8192u

typedef enum {
	BASE_NONE,
	BASE_DIRECT,
	BASE_DERIVATION
} base_kind;

typedef enum {
	EXCEPTION_INVALID_DERIVATION,
	EXCEPTION_INVALID_RECORD,
	EXCEPTION_ORPHAN_CONTINUATION,
	EXCEPTION_ORPHAN_REQUEST,
	EXCEPTION_ZERO_CONTINUATION,
	EXCEPTION_ZERO_REQUEST
} exception_kind;

typedef struct {
	char *path;
	unsigned long long line_number;
	exception_kind kind;
	char sha256[65];
	int seen;
} source_exception;

typedef struct {
	source_exception *items;
	size_t count;
} exception_set;

/*
 * A reviewed correction of one source line (docs/gener-data-patches.md): the
 * line at path:line_number, whose trimmed text has the given SHA-256, is read
 * as replacement instead. A patch supersedes an exception at the same place.
 */
typedef struct {
	char *path;
	unsigned long long line_number;
	char sha256[65];
	char *replacement;
	int seen;
} source_patch;

typedef struct {
	source_patch *items;
	size_t count;
} patch_set;

typedef struct {
	char *data;
	size_t size;
	size_t capacity;
} prepared_buffer;

/* A :de: group that may receive default principal parts at lemma end. */
typedef struct {
	char stem[MAXWORDSIZE];
	char type[MAXWORDSIZE];
	char keys[LONGSTRING];
	int voice;
} default_group;

typedef struct {
	prepared_buffer *output;
	char *base_prefix;
	char derivation_stem[MAXWORDSIZE];
	char derivation_type[MAXWORDSIZE];
	char derivation_keys[LONGSTRING];
	char saved_request[LONGSTRING];
	base_kind base;
	int have_lemma;
	int have_derivation;
	int have_explicit_request;
	int skip_invalid_derivation;
	/* Output offset of the current lemma's first record. */
	size_t lemma_start;
	default_group *groups;
	size_t group_count;
	size_t group_capacity;
	/*
	 * --historical: the do_conj "full" preparation of data 0.1.0, with no
	 * default principal parts, the expansion's inherited stem alterations,
	 * and no data patches.
	 */
	int historical;
} prepare_state;

/* The historical expansion keeps its stem alterations; the default one
 * corrects them (docs/gener-derivations.md). */
static unsigned int
expansion_flags(const prepare_state *state)
{
	return state->historical ? 0 : MORPHEUS_GENER_EXPAND_CORRECTED;
}

static int append_bytes(prepared_buffer *output, const char *data,
                        size_t size);
static int is_generation_record(const char *line);
static void report_errno(const char *operation, const char *path);

static void
free_exceptions(exception_set *exceptions)
{
	size_t index;

	for (index = 0; index != exceptions->count; index++)
		free(exceptions->items[index].path);
	free(exceptions->items);
	exceptions->items = NULL;
	exceptions->count = 0;
}

static int
parse_exception_kind(const char *name, exception_kind *kind)
{
	static const struct {
		const char *name;
		exception_kind kind;
	} values[] = {
		{ "invalid_derivation", EXCEPTION_INVALID_DERIVATION },
		{ "invalid_record", EXCEPTION_INVALID_RECORD },
		{ "orphan_continuation", EXCEPTION_ORPHAN_CONTINUATION },
		{ "orphan_request", EXCEPTION_ORPHAN_REQUEST },
		{ "zero_continuation", EXCEPTION_ZERO_CONTINUATION },
		{ "zero_request", EXCEPTION_ZERO_REQUEST }
	};
	size_t index;

	for (index = 0; index != sizeof values / sizeof values[0]; index++) {
		if (!strcmp(name,values[index].name)) {
			*kind = values[index].kind;
			return 1;
		}
	}
	return 0;
}

static int
valid_sha256(const char *value)
{
	size_t index;

	if (strlen(value) != 64)
		return 0;
	for (index = 0; index != 64; index++) {
		if (!((value[index] >= '0' && value[index] <= '9') ||
		      (value[index] >= 'a' && value[index] <= 'f')))
			return 0;
	}
	return 1;
}

typedef struct {
	uint32_t state[8];
	uint64_t bit_count;
	unsigned char block[64];
	size_t block_size;
} sha256_context;

static uint32_t
rotate_right(uint32_t value, unsigned int count)
{
	return (value >> count) | (value << (32 - count));
}

static void
sha256_transform(sha256_context *context, const unsigned char block[64])
{
	static const uint32_t constants[64] = {
		UINT32_C(0x428a2f98), UINT32_C(0x71374491), UINT32_C(0xb5c0fbcf), UINT32_C(0xe9b5dba5),
		UINT32_C(0x3956c25b), UINT32_C(0x59f111f1), UINT32_C(0x923f82a4), UINT32_C(0xab1c5ed5),
		UINT32_C(0xd807aa98), UINT32_C(0x12835b01), UINT32_C(0x243185be), UINT32_C(0x550c7dc3),
		UINT32_C(0x72be5d74), UINT32_C(0x80deb1fe), UINT32_C(0x9bdc06a7), UINT32_C(0xc19bf174),
		UINT32_C(0xe49b69c1), UINT32_C(0xefbe4786), UINT32_C(0x0fc19dc6), UINT32_C(0x240ca1cc),
		UINT32_C(0x2de92c6f), UINT32_C(0x4a7484aa), UINT32_C(0x5cb0a9dc), UINT32_C(0x76f988da),
		UINT32_C(0x983e5152), UINT32_C(0xa831c66d), UINT32_C(0xb00327c8), UINT32_C(0xbf597fc7),
		UINT32_C(0xc6e00bf3), UINT32_C(0xd5a79147), UINT32_C(0x06ca6351), UINT32_C(0x14292967),
		UINT32_C(0x27b70a85), UINT32_C(0x2e1b2138), UINT32_C(0x4d2c6dfc), UINT32_C(0x53380d13),
		UINT32_C(0x650a7354), UINT32_C(0x766a0abb), UINT32_C(0x81c2c92e), UINT32_C(0x92722c85),
		UINT32_C(0xa2bfe8a1), UINT32_C(0xa81a664b), UINT32_C(0xc24b8b70), UINT32_C(0xc76c51a3),
		UINT32_C(0xd192e819), UINT32_C(0xd6990624), UINT32_C(0xf40e3585), UINT32_C(0x106aa070),
		UINT32_C(0x19a4c116), UINT32_C(0x1e376c08), UINT32_C(0x2748774c), UINT32_C(0x34b0bcb5),
		UINT32_C(0x391c0cb3), UINT32_C(0x4ed8aa4a), UINT32_C(0x5b9cca4f), UINT32_C(0x682e6ff3),
		UINT32_C(0x748f82ee), UINT32_C(0x78a5636f), UINT32_C(0x84c87814), UINT32_C(0x8cc70208),
		UINT32_C(0x90befffa), UINT32_C(0xa4506ceb), UINT32_C(0xbef9a3f7), UINT32_C(0xc67178f2)
	};
	uint32_t words[64];
	uint32_t a, b, c, d, e, f, g, h;
	size_t index;

	for (index = 0; index != 16; index++) {
		size_t at = index * 4;
		words[index] = ((uint32_t)block[at] << 24) |
		               ((uint32_t)block[at + 1] << 16) |
		               ((uint32_t)block[at + 2] << 8) |
		               (uint32_t)block[at + 3];
	}
	for (index = 16; index != 64; index++) {
		uint32_t first = rotate_right(words[index - 15],7) ^
		                 rotate_right(words[index - 15],18) ^
		                 (words[index - 15] >> 3);
		uint32_t second = rotate_right(words[index - 2],17) ^
		                  rotate_right(words[index - 2],19) ^
		                  (words[index - 2] >> 10);
		words[index] = words[index - 16] + first + words[index - 7] + second;
	}
	a = context->state[0]; b = context->state[1];
	c = context->state[2]; d = context->state[3];
	e = context->state[4]; f = context->state[5];
	g = context->state[6]; h = context->state[7];
	for (index = 0; index != 64; index++) {
		uint32_t choose = (e & f) ^ (~e & g);
		uint32_t majority = (a & b) ^ (a & c) ^ (b & c);
		uint32_t upper_e = rotate_right(e,6) ^ rotate_right(e,11) ^ rotate_right(e,25);
		uint32_t upper_a = rotate_right(a,2) ^ rotate_right(a,13) ^ rotate_right(a,22);
		uint32_t first = h + upper_e + choose + constants[index] + words[index];
		uint32_t second = upper_a + majority;
		h = g; g = f; f = e; e = d + first;
		d = c; c = b; b = a; a = first + second;
	}
	context->state[0] += a; context->state[1] += b;
	context->state[2] += c; context->state[3] += d;
	context->state[4] += e; context->state[5] += f;
	context->state[6] += g; context->state[7] += h;
}

static void
sha256_init(sha256_context *context)
{
	static const uint32_t initial[8] = {
		UINT32_C(0x6a09e667), UINT32_C(0xbb67ae85), UINT32_C(0x3c6ef372), UINT32_C(0xa54ff53a),
		UINT32_C(0x510e527f), UINT32_C(0x9b05688c), UINT32_C(0x1f83d9ab), UINT32_C(0x5be0cd19)
	};
	memcpy(context->state,initial,sizeof initial);
	context->bit_count = 0;
	context->block_size = 0;
}

static void
sha256_update(sha256_context *context, const unsigned char *data, size_t size)
{
	context->bit_count += (uint64_t)size * 8;
	while (size) {
		size_t available = sizeof context->block - context->block_size;
		size_t amount = size < available ? size : available;
		memcpy(context->block + context->block_size,data,amount);
		context->block_size += amount;
		data += amount;
		size -= amount;
		if (context->block_size == sizeof context->block) {
			sha256_transform(context,context->block);
			context->block_size = 0;
		}
	}
}

static void
sha256_hex(const char *text, char output[65])
{
	static const char digits[] = "0123456789abcdef";
	sha256_context context;
	uint64_t bit_count;
	unsigned char digest[32];
	size_t index;

	sha256_init(&context);
	sha256_update(&context,(const unsigned char *)text,strlen(text));
	bit_count = context.bit_count;
	context.block[context.block_size++] = 0x80;
	if (context.block_size > 56) {
		memset(context.block + context.block_size,0,64 - context.block_size);
		sha256_transform(&context,context.block);
		context.block_size = 0;
	}
	memset(context.block + context.block_size,0,56 - context.block_size);
	for (index = 0; index != 8; index++)
		context.block[63 - index] = (unsigned char)(bit_count >> (index * 8));
	sha256_transform(&context,context.block);
	for (index = 0; index != 8; index++) {
		digest[index * 4] = (unsigned char)(context.state[index] >> 24);
		digest[index * 4 + 1] = (unsigned char)(context.state[index] >> 16);
		digest[index * 4 + 2] = (unsigned char)(context.state[index] >> 8);
		digest[index * 4 + 3] = (unsigned char)context.state[index];
	}
	for (index = 0; index != sizeof digest; index++) {
		output[index * 2] = digits[digest[index] >> 4];
		output[index * 2 + 1] = digits[digest[index] & 15];
	}
	output[64] = 0;
}

static int
load_exceptions(exception_set *exceptions, const char *path)
{
	FILE *input = fopen(path,"r");
	char line[LINE_CAPACITY];
	unsigned long long manifest_line = 0;
	int result = 0;

	if (!input) {
		report_errno("cannot open",path);
		return 0;
	}
	while (fgets(line,sizeof line,input)) {
		char *fields[4];
		char *cursor;
		char *end;
		unsigned long long source_line;
		source_exception *grown;
		size_t field;

		manifest_line++;
		cursor = line;
		while (*cursor == ' ' || *cursor == '\t')
			cursor++;
		if (!*cursor || *cursor == '\n' || *cursor == '\r' ||
		    *cursor == '#')
			continue;
		fields[0] = cursor;
		for (field = 1; field != 4; field++) {
			cursor = strchr(cursor,'\t');
			if (!cursor)
				break;
			*cursor++ = 0;
			fields[field] = cursor;
		}
		if (field != 4 || strchr(fields[3],'\t'))
			goto invalid;
		end = fields[3] + strlen(fields[3]);
		while (end != fields[3] &&
		       (end[-1] == '\n' || end[-1] == '\r'))
			*--end = 0;
		errno = 0;
		source_line = strtoull(fields[2],&end,10);
		if (errno || !source_line || *end || !*fields[1] ||
		    !valid_sha256(fields[3]))
			goto invalid;
		grown = realloc(exceptions->items,
		                (exceptions->count + 1) * sizeof *grown);
		if (!grown) {
			fprintf(stderr,"morpheus-gener-prepare: out of memory\n");
			goto finish;
		}
		exceptions->items = grown;
		grown += exceptions->count;
		grown->path = strdup(fields[1]);
		if (!grown->path) {
			fprintf(stderr,"morpheus-gener-prepare: out of memory\n");
			goto finish;
		}
		if (!parse_exception_kind(fields[0],&grown->kind)) {
			free(grown->path);
			goto invalid;
		}
		grown->line_number = source_line;
		memcpy(grown->sha256,fields[3],sizeof grown->sha256);
		grown->seen = 0;
		exceptions->count++;
		continue;

invalid:
		fprintf(stderr,
		        "morpheus-gener-prepare: %s:%llu: invalid exception record\n",
		        path,manifest_line);
		goto finish;
	}
	if (ferror(input)) {
		report_errno("cannot read",path);
		goto finish;
	}
	result = 1;

finish:
	if (fclose(input) && result) {
		report_errno("cannot close",path);
		result = 0;
	}
	if (!result)
		free_exceptions(exceptions);
	return result;
}

static int
copy_text(char *destination, size_t capacity, const char *source)
{
	int length = snprintf(destination,capacity,"%s",source);

	return length >= 0 && (size_t)length < capacity;
}

static int
take_token(const char **cursor, char *token, size_t capacity)
{
	const char *start = *cursor;
	size_t length;

	while (*start == ' ' || *start == '\t')
		start++;
	length = 0;
	while (start[length] && start[length] != ' ' && start[length] != '\t')
		length++;
	if (!length || length >= capacity)
		return 0;
	memcpy(token,start,length);
	token[length] = 0;
	*cursor = start + length;
	return 1;
}

static int
valid_derivation_name(const char *name)
{
	const unsigned char *cursor = (const unsigned char *)name;

	while (*cursor) {
		if (!((*cursor >= 'a' && *cursor <= 'z') ||
		      (*cursor >= 'A' && *cursor <= 'Z') ||
		      (*cursor >= '0' && *cursor <= '9') || *cursor == '_'))
			return 0;
		cursor++;
	}
	return cursor != (const unsigned char *)name;
}

static int
expand_request(prepare_state *state, const char *request, const char *path,
               unsigned long long line_number)
{
	FILE *stream;
	char *record = NULL;
	size_t size = 0;
	int expanded;

	stream = open_memstream(&record,&size);
	if (!stream) {
		fprintf(stderr,"morpheus-gener-prepare: out of memory\n");
		return 0;
	}
	expanded = morpheus_gener_expand_derivation(
	    stream,state->derivation_stem,state->derivation_type,
	    state->derivation_keys,request,expansion_flags(state));
	if (fclose(stream)) {
		free(record);
		report_errno("cannot finalize derivation",path);
		return 0;
	}
	if (expanded < 1) {
		fprintf(stderr,
		        "morpheus-gener-prepare: %s:%llu: derivation %s produced no record\n",
		        path,line_number,state->derivation_type);
		free(record);
		return 0;
	}
	if (!append_bytes(state->output,record,size)) {
		fprintf(stderr,"morpheus-gener-prepare: out of memory\n");
		free(record);
		return 0;
	}
	free(record);
	return 1;
}

/*
 * The verbal principal parts, in the order their defaults are added. The
 * future perfect exists in the middle-passive only; analysis accepts it for
 * every regular derivation (poie/w: pepoih/somai).
 */
static const char *const principal_parts[] = {
	"pr", "fu", "ao", "pf", "pp", "ap", "fp mp"
};
#define PRINCIPAL_PART_COUNT \
	(sizeof principal_parts / sizeof principal_parts[0])

/*
 * Remember a :de: group that may receive default principal parts. Only
 * regular derivations do (`reg_deriv` in derivtypes.table: ew_denom,
 * ow_denom, izw, ellw...). A primary conjugation (reg_conj) or a verb stem
 * class (e_suppl, skw, o_stem...) describes a stem whose parts its requests
 * enumerate: completing them would build e)/xw's future stem e(k and aorist
 * stem sx into presents, or give pa/sxw an aorist passive.
 */
static int
remember_group(prepare_state *state, const char *keys, const char *path,
               unsigned long long line_number)
{
	default_group *group;
	int regular;
	int confined;
	int voice;

	if (!morpheus_gener_derivation_is_regular(state->derivation_type,
	                                         &regular) ||
	    !morpheus_gener_keys_confine(keys,&confined) ||
	    !morpheus_gener_keys_voice(keys,&voice)) {
		fprintf(stderr,
		        "morpheus-gener-prepare: %s:%llu: cannot read the derivation keys\n",
		        path,line_number);
		return 0;
	}
	/*
	 * Keys on the :de: line that fix a tense or mood restrict the whole
	 * group (a)rxeu/w: `:de:a)rx euw pres`, a verb attested in the present
	 * only), and a present formation (`pres_redupl`, `n_infix`) would reach
	 * every part the group builds: such a group keeps its requested parts.
	 */
	if (!regular || confined)
		return 1;
	if (state->group_count == state->group_capacity) {
		size_t capacity = state->group_capacity ? state->group_capacity * 2 : 4;
		default_group *grown = realloc(state->groups,capacity * sizeof *grown);

		if (!grown) {
			fprintf(stderr,"morpheus-gener-prepare: out of memory\n");
			return 0;
		}
		state->groups = grown;
		state->group_capacity = capacity;
	}
	group = state->groups + state->group_count;
	if (!copy_text(group->stem,sizeof group->stem,state->derivation_stem) ||
	    !copy_text(group->type,sizeof group->type,state->derivation_type) ||
	    !copy_text(group->keys,sizeof group->keys,keys)) {
		fprintf(stderr,
		        "morpheus-gener-prepare: %s:%llu: derivation too long\n",
		        path,line_number);
		return 0;
	}
	group->voice = voice;
	state->group_count++;
	return 1;
}

/*
 * Whether the current lemma's records already contain this record line, with or
 * without the key of another rule.
 */
static int
lemma_has_record(const prepare_state *state, const char *record, size_t size)
{
	static const char other[] = " " MORPHEUS_GENER_OTHER_RULE "\n";
	const size_t mark = sizeof other - 1;
	const char *cursor = state->output->data + state->lemma_start;
	const char *end = state->output->data + state->output->size;
	size_t plain = size > mark && !memcmp(record + size - mark,other,mark)
	                   ? size - mark : 0;

	while (cursor != end) {
		size_t left = (size_t)(end - cursor);

		if (left >= size && !memcmp(cursor,record,size))
			return 1;
		if (plain && left > plain && !memcmp(cursor,record,plain) &&
		    cursor[plain] == '\n')
			return 1;
		cursor = memchr(cursor,'\n',(size_t)(end - cursor));
		if (!cursor)
			break;
		cursor++;
	}
	return 0;
}

/* Append the lines of records that the lemma does not have yet. */
static int
append_new_records(prepare_state *state, const char *records, size_t size)
{
	const char *end = records + size;

	while (records != end) {
		const char *line_end = memchr(records,'\n',(size_t)(end - records));
		size_t length = line_end ? (size_t)(line_end - records) + 1
		                         : (size_t)(end - records);

		if (!lemma_has_record(state,records,length) &&
		    !append_bytes(state->output,records,length))
			return 0;
		records += length;
	}
	return 1;
}

/*
 * Whether a part can carry the voice that the :de: keys fix for the whole
 * group. An active group has no perfect middle-passive, aorist passive or
 * future perfect, a middle one no aorist passive, and a passive one no
 * future or aorist built on the active stems; their records could not be
 * generated.
 */
static int
part_takes_voice(size_t part, int voice)
{
	const char *name = principal_parts[part];

	if (voice == ACTIVE)
		return strcmp(name,"pp") && strcmp(name,"ap") &&
		       strcmp(name,"fp mp");
	if (voice == MIDDLE)
		return strcmp(name,"ap");
	if (voice == PASSIVE)
		return strcmp(name,"fu") && strcmp(name,"ao");
	return 1;
}

/*
 * End a lemma block. Analysis keeps a regular derivation as a whole: its
 * index stores the :de: itself (a "3" entry of steminds/vbind, present for
 * 9,518 of the corpus's 9,522 regular groups), so it accepts every principal
 * part the derivation type defines, whatever the `;` requests and whatever
 * other records the lemma has (a)gge/llw: h)/ggeila beside the explicit
 * second aorist h)/ggelon). The historical do_conj "full" generation only
 * emitted the requested parts, or the present alone. Each regular :de:
 * group of the block now also receives the record a bare `;pr`, `;fu`...
 * request produces, after the block's other records, so that generation
 * returns what analysis accepts (docs/gener-derivations.md). A part the table
 * does not define for the group's keys yields nothing, and a record
 * identical to one of the block's is not repeated.
 */
static int
finish_lemma(prepare_state *state, const char *path)
{
	size_t group;
	size_t part;

	if (state->historical || !state->have_lemma || !state->group_count) {
		state->group_count = 0;
		return 1;
	}
	for (group = 0; group != state->group_count; group++) {
		const default_group *current = state->groups + group;

		for (part = 0; part != PRINCIPAL_PART_COUNT; part++) {
			FILE *stream;
			char *record = NULL;
			size_t size = 0;
			int expanded;

			if (!part_takes_voice(part,current->voice))
				continue;
			stream = open_memstream(&record,&size);
			if (!stream) {
				fprintf(stderr,"morpheus-gener-prepare: out of memory\n");
				return 0;
			}
			expanded = morpheus_gener_expand_derivation(
			    stream,current->stem,current->type,current->keys,
			    principal_parts[part],
			    expansion_flags(state)|MORPHEUS_GENER_EXPAND_EVERY_RULE);
			if (fclose(stream)) {
				free(record);
				report_errno("cannot finalize derivation",path);
				return 0;
			}
			if (expanded < 0) {
				fprintf(stderr,
				        "morpheus-gener-prepare: %s: derivation %s failed for part %s\n",
				        path,current->type,principal_parts[part]);
				free(record);
				return 0;
			}
			if (!append_new_records(state,record,size)) {
				fprintf(stderr,"morpheus-gener-prepare: out of memory\n");
				free(record);
				return 0;
			}
			free(record);
		}
	}
	state->group_count = 0;
	return 1;
}

static int
flush_derivation(prepare_state *state, const char *path,
                 unsigned long long line_number)
{
	if (!state->have_derivation || state->have_explicit_request)
		return 1;
	state->have_explicit_request = 1;
	return expand_request(state,"pr",path,line_number);
}

static void
report_errno(const char *operation, const char *path)
{
	fprintf(stderr,"morpheus-gener-prepare: %s %s: %s\n",
	        operation,path,strerror(errno));
}

static char *
trim(char *value)
{
	char *end;

	while (*value == ' ' || *value == '\t')
		value++;
	end = value + strlen(value);
	while (end != value && (end[-1] == ' ' || end[-1] == '\t' ||
	                        end[-1] == '\r' || end[-1] == '\n'))
		*--end = 0;
	return value;
}

static int
path_has_suffix(const char *path, const char *suffix)
{
	size_t path_length = strlen(path);
	size_t suffix_length = strlen(suffix);

	if (suffix_length > path_length ||
	    strcmp(path + path_length - suffix_length,suffix))
		return 0;
	return suffix_length == path_length ||
	       path[path_length - suffix_length - 1] == '/';
}

static source_exception *
find_exception(exception_set *exceptions, const char *path,
               unsigned long long line_number)
{
	size_t index;

	if (!exceptions)
		return NULL;
	for (index = 0; index != exceptions->count; index++) {
		source_exception *exception = exceptions->items + index;

		if (exception->line_number == line_number &&
		    path_has_suffix(path,exception->path))
			return exception;
	}
	return NULL;
}

static int
apply_exception(prepare_state *state, source_exception *exception,
                const char *content, const char *path,
                unsigned long long line_number)
{
	const char *cursor;
	char actual_sha256[65];

	if (exception->seen) {
		fprintf(stderr,
		        "morpheus-gener-prepare: %s:%llu: exception matched twice\n",
		        path,line_number);
		return 0;
	}
	sha256_hex(content,actual_sha256);
	if (strcmp(actual_sha256,exception->sha256)) {
		fprintf(stderr,
		        "morpheus-gener-prepare: %s:%llu: exception source fingerprint mismatch\n",
		        path,line_number);
		return 0;
	}
	switch (exception->kind) {
	case EXCEPTION_INVALID_DERIVATION:
		if (strncmp(content,":de:",4) ||
		    !flush_derivation(state,path,line_number))
			return 0;
		state->base = BASE_NONE;
		state->have_derivation = 0;
		state->have_explicit_request = 0;
		state->saved_request[0] = 0;
		state->skip_invalid_derivation = 1;
		break;
	case EXCEPTION_INVALID_RECORD:
		if (!is_generation_record(content) ||
		    (content[4] && content[4] != ' ' && content[4] != '\t'))
			return 0;
		break;
	case EXCEPTION_ORPHAN_CONTINUATION:
		if (*content != '@')
			return 0;
		break;
	case EXCEPTION_ORPHAN_REQUEST:
		if (*content != ';' || state->have_derivation)
			return 0;
		break;
	case EXCEPTION_ZERO_CONTINUATION:
		if (*content != '@' || state->base != BASE_DERIVATION)
			return 0;
		break;
	case EXCEPTION_ZERO_REQUEST:
		cursor = content + 1;
		if (*content != ';' || !state->have_derivation ||
		    !take_token(&cursor,state->saved_request,
		                sizeof state->saved_request))
			return 0;
		state->have_explicit_request = 1;
		state->base = BASE_DERIVATION;
		break;
	}
	exception->seen = 1;
	return 1;
}

static void
free_patches(patch_set *patches)
{
	size_t index;

	for (index = 0; index != patches->count; index++) {
		free(patches->items[index].path);
		free(patches->items[index].replacement);
	}
	free(patches->items);
	patches->items = NULL;
	patches->count = 0;
}

/*
 * path<TAB>line<TAB>SHA-256 of the trimmed source line<TAB>replacement, whose
 * lines, when it has several, are separated by " || ".
 */
static int
load_patches(patch_set *patches, const char *path)
{
	FILE *input = fopen(path,"r");
	char line[LINE_CAPACITY];
	unsigned long long manifest_line = 0;
	int result = 0;

	if (!input) {
		report_errno("cannot open",path);
		return 0;
	}
	while (fgets(line,sizeof line,input)) {
		char *fields[4];
		char *cursor;
		char *end;
		size_t replacement_length;
		unsigned long long source_line;
		source_patch *grown;
		size_t field;

		manifest_line++;
		cursor = line;
		if (!*cursor || *cursor == '\n' || *cursor == '\r' || *cursor == '#')
			continue;
		fields[0] = cursor;
		for (field = 1; field != 4; field++) {
			cursor = strchr(cursor,'\t');
			if (!cursor)
				break;
			*cursor++ = 0;
			fields[field] = cursor;
		}
		if (field != 4 || strchr(fields[3],'\t'))
			goto invalid;
		end = fields[3] + strlen(fields[3]);
		while (end != fields[3] && (end[-1] == '\n' || end[-1] == '\r'))
			*--end = 0;
		replacement_length = (size_t)(end - fields[3]);
		errno = 0;
		source_line = strtoull(fields[1],&end,10);
		/* The replacement is a trimmed line, as the preparer reads them. */
		if (errno || !source_line || *end || !*fields[0] ||
		    !valid_sha256(fields[2]) || !replacement_length ||
		    isspace((unsigned char)fields[3][0]) ||
		    isspace((unsigned char)fields[3][replacement_length - 1]))
			goto invalid;
		/* Entries follow the sources: by path, then by line, once each. */
		if (patches->count) {
			const source_patch *previous = patches->items + patches->count - 1;
			int order = strcmp(fields[0],previous->path);

			if (order < 0 || (!order && source_line <= previous->line_number)) {
				fprintf(stderr,
				        "morpheus-gener-prepare: %s:%llu: patches are not in source order\n",
				        path,manifest_line);
				goto finish;
			}
		}
		grown = realloc(patches->items,(patches->count + 1) * sizeof *grown);
		if (!grown) {
			fprintf(stderr,"morpheus-gener-prepare: out of memory\n");
			goto finish;
		}
		patches->items = grown;
		grown += patches->count;
		grown->path = strdup(fields[0]);
		grown->replacement = strdup(fields[3]);
		if (!grown->path || !grown->replacement) {
			free(grown->path);
			free(grown->replacement);
			fprintf(stderr,"morpheus-gener-prepare: out of memory\n");
			goto finish;
		}
		grown->line_number = source_line;
		memcpy(grown->sha256,fields[2],sizeof grown->sha256);
		grown->seen = 0;
		patches->count++;
		continue;

invalid:
		fprintf(stderr,
		        "morpheus-gener-prepare: %s:%llu: invalid patch record\n",
		        path,manifest_line);
		goto finish;
	}
	if (ferror(input)) {
		report_errno("cannot read",path);
		goto finish;
	}
	result = 1;

finish:
	fclose(input);
	return result;
}

static source_patch *
find_patch(patch_set *patches, const char *path,
           unsigned long long line_number)
{
	size_t index;

	if (!patches)
		return NULL;
	for (index = 0; index != patches->count; index++) {
		source_patch *patch = patches->items + index;

		if (patch->line_number == line_number &&
		    path_has_suffix(path,patch->path))
			return patch;
	}
	return NULL;
}

static int
all_patches_seen(const patch_set *patches)
{
	size_t index;

	for (index = 0; index != patches->count; index++) {
		if (!patches->items[index].seen) {
			fprintf(stderr,
			        "morpheus-gener-prepare: unmatched patch: %s:%llu\n",
			        patches->items[index].path,
			        patches->items[index].line_number);
			return 0;
		}
	}
	return 1;
}

static int
all_exceptions_seen(const exception_set *exceptions)
{
	size_t index;

	for (index = 0; index != exceptions->count; index++) {
		if (!exceptions->items[index].seen) {
			fprintf(stderr,
			        "morpheus-gener-prepare: unmatched exception: %s:%llu\n",
			        exceptions->items[index].path,
			        exceptions->items[index].line_number);
			return 0;
		}
	}
	return 1;
}

static int
is_generation_record(const char *line)
{
	static const char *const prefixes[] = {
		":no:", ":aj:", ":vs:", ":wd:", ":vb:"
	};
	size_t prefix;

	for (prefix = 0; prefix != sizeof prefixes / sizeof prefixes[0];
	     prefix++) {
		if (!strncmp(line,prefixes[prefix],4))
			return 1;
	}
	return 0;
}

static char *
base_prefix(const char *line, int *complete)
{
	const char *cursor = line;
	const char *second;
	size_t length;
	char *result;

	*complete = 0;
	while (*cursor && *cursor != ' ' && *cursor != '\t')
		cursor++;
	if (!*cursor)
		return NULL;
	while (*cursor == ' ' || *cursor == '\t')
		cursor++;
	second = cursor;
	while (*cursor && *cursor != ' ' && *cursor != '\t')
		cursor++;
	if (cursor == second)
		return NULL;
	*complete = 1;
	length = (size_t)(cursor - line);
	result = malloc(length + 1);
	if (!result)
		return NULL;
	memcpy(result,line,length);
	result[length] = 0;
	return result;
}

static int
append_bytes(prepared_buffer *output, const char *data, size_t size)
{
	if (size > SIZE_MAX - output->size)
		return 0;
	if (output->size + size > output->capacity) {
		size_t required = output->size + size;
		size_t capacity = output->capacity ? output->capacity : 16384;
		char *grown;

		while (capacity < required) {
			if (capacity > SIZE_MAX / 2)
				capacity = required;
			else
				capacity *= 2;
		}
		grown = realloc(output->data,capacity);
		if (!grown)
			return 0;
		output->data = grown;
		output->capacity = capacity;
	}
	memcpy(output->data + output->size,data,size);
	output->size += size;
	return 1;
}

static int
write_line(prepared_buffer *output, const char *line)
{
	return append_bytes(output,line,strlen(line)) &&
	       append_bytes(output,"\n",1);
}

/*
 * The Latin sources write the perfect of amo, peto or fleo with its v:
 * `:vs:peti_v perfstem`. The makefile of the Latin stemlib rewrites such a
 * record before it expands and indexes it,
 *
 *     perl -pe 's/([a-z])([aei])_v[ \t]+perfstem/$1\t$2vperf/g;'
 *
 * to `:vs:pet ivperf`, whose endings also have the contracted forms (petisti,
 * petisse). This does the same, so that generation has the stems of analysis.
 */
static void
rewrite_latin_perfect(char *content)
{
	static const char type[] = "perfstem";
	char *cursor = content;

	while ((cursor = strstr(cursor,"_v")) != NULL) {
		char *keys = cursor + 2 + strspn(cursor + 2," \t");

		if (cursor - content >= 2 && keys != cursor + 2 &&
		    strchr("aei",cursor[-1]) &&
		    cursor[-2] >= 'a' && cursor[-2] <= 'z' &&
		    !strncmp(keys,type,sizeof type - 1)) {
			char vowel = cursor[-1];
			char *rest = keys + sizeof type - 1;

			/* "a_v perfstem" is longer than "\tavperf". */
			cursor[-1] = '\t';
			cursor[0] = vowel;
			memcpy(cursor + 1,"vperf",5);
			memmove(cursor + 6,rest,strlen(rest) + 1);
			cursor += 6;
		} else {
			cursor += 2;
		}
	}
}

/* Between the lines of a replacement; no source has it. */
static const char line_separator[] = " || ";

/*
 * Copy the next line of a replacement, and leave in *rest those that follow,
 * or NULL.
 */
static int
next_replacement(const char **rest, char *line, size_t size)
{
	const char *separator = strstr(*rest,line_separator);
	size_t length = separator ? (size_t)(separator - *rest) : strlen(*rest);

	if (length >= size)
		return 0;
	memcpy(line,*rest,length);
	line[length] = 0;
	*rest = separator ? separator + sizeof line_separator - 1 : NULL;
	return 1;
}

static int
prepare_file(prepare_state *state, exception_set *exceptions,
             patch_set *patches, const char *path)
{
	FILE *input = fopen(path,"r");
	char line[LINE_CAPACITY];
	unsigned long long line_number = 0;
	/* What is left of a replacement of several lines. */
	const char *rest = NULL;
	int result = 0;

	if (!input) {
		report_errno("cannot open",path);
		return 0;
	}
	free(state->base_prefix);
	state->base_prefix = NULL;
	state->base = BASE_NONE;
	state->have_lemma = 0;
	state->have_derivation = 0;
	state->have_explicit_request = 0;
	state->skip_invalid_derivation = 0;
	state->group_count = 0;

	while (rest || fgets(line,sizeof line,input)) {
		char *content;
		size_t length;
		int patched;

		if (rest) {
			if (!next_replacement(&rest,line,sizeof line))
				goto write_error;
			content = trim(line);
			patched = 1;
			goto parse;
		}
		line_number++;
		length = strlen(line);
		if (length == sizeof line - 1 && line[length - 1] != '\n') {
			fprintf(stderr,
			        "morpheus-gener-prepare: %s:%llu: line too long\n",
			        path,line_number);
			goto finish;
		}
		content = trim(line);
		patched = 0;
		{
			source_patch *patch = find_patch(patches,path,line_number);

			if (patch) {
				char actual_sha256[65];
				source_exception *superseded;

				sha256_hex(content,actual_sha256);
				if (strcmp(actual_sha256,patch->sha256) || patch->seen) {
					fprintf(stderr,
					        "morpheus-gener-prepare: %s:%llu: patch source fingerprint mismatch\n",
					        path,line_number);
					goto finish;
				}
				patch->seen = 1;
				/* The patch replaces the observation of the defect. */
				superseded = find_exception(exceptions,path,line_number);
				if (superseded) {
					if (superseded->seen ||
					    strcmp(superseded->sha256,patch->sha256)) {
						fprintf(stderr,
						        "morpheus-gener-prepare: %s:%llu: patch and exception disagree\n",
						        path,line_number);
						goto finish;
					}
					superseded->seen = 1;
				}
				rest = patch->replacement;
				if (!next_replacement(&rest,line,sizeof line))
					goto write_error;
				content = trim(line);
				patched = 1;
			}
		}
parse:
		if (!*content || *content == '#' || *content == '?')
			continue;
		if (state->skip_invalid_derivation &&
		    (*content == ';' || *content == '@'))
			continue;
		state->skip_invalid_derivation = 0;
		if (!patched) {
			source_exception *exception =
			    find_exception(exceptions,path,line_number);

			if (exception) {
				if (!apply_exception(state,exception,content,path,
				                     line_number)) {
					fprintf(stderr,
					        "morpheus-gener-prepare: %s:%llu: exception does not match parser state\n",
					        path,line_number);
					goto finish;
				}
				continue;
			}
		}

		if (cur_lang() == LATIN)
			rewrite_latin_perfect(content);

		if (!strncmp(content,":le:",4)) {
			char *lemma = trim(content + 4);

			if (!flush_derivation(state,path,line_number) ||
			    !finish_lemma(state,path))
				goto finish;
			if (!*lemma) {
				fprintf(stderr,
				        "morpheus-gener-prepare: %s:%llu: invalid lemma\n",
				        path,line_number);
				goto finish;
			}
			free(state->base_prefix);
			state->base_prefix = NULL;
			state->base = BASE_NONE;
			state->have_lemma = 1;
			state->have_derivation = 0;
			state->have_explicit_request = 0;
			if (!write_line(state->output,content))
				goto write_error;
			state->lemma_start = state->output->size;
			continue;
		}

		if (is_generation_record(content)) {
			char *prefix;
			int complete;
			int clears_derivation =
			    !strncmp(content,":no:",4) ||
			    !strncmp(content,":aj:",4) ||
			    !strncmp(content,":vs:",4);

			if (!state->have_lemma) {
				fprintf(stderr,
				        "morpheus-gener-prepare: %s:%llu: record before lemma\n",
				        path,line_number);
				goto finish;
			}
			prefix = base_prefix(content,&complete);
			if (!prefix) {
				if (complete)
					fprintf(stderr,"morpheus-gener-prepare: out of memory\n");
				else
					fprintf(stderr,
					        "morpheus-gener-prepare: %s:%llu: incomplete record\n",
					        path,line_number);
				goto finish;
			}
			free(state->base_prefix);
			state->base_prefix = prefix;
			state->base = BASE_DIRECT;
			if (clears_derivation) {
				state->have_derivation = 0;
				state->have_explicit_request = 0;
				state->saved_request[0] = 0;
			}
			if (!write_line(state->output,content))
				goto write_error;
			continue;
		}

		if (*content == '@') {
			if (!state->have_lemma || state->base == BASE_NONE) {
				fprintf(stderr,
				        "morpheus-gener-prepare: %s:%llu: continuation without active record\n",
				        path,line_number);
				goto finish;
			}
			if (state->base == BASE_DIRECT) {
				if (!append_bytes(state->output,state->base_prefix,
				                  strlen(state->base_prefix)) ||
				    !write_line(state->output,content + 1))
					goto write_error;
			} else {
				char request[LONGSTRING * 2];
				char *continuation = trim(content + 1);
				int length;

				if (!*state->saved_request) {
					fprintf(stderr,
					        "morpheus-gener-prepare: %s:%llu: derivation continuation without principal part\n",
					        path,line_number);
					goto finish;
				}
				length = snprintf(request,sizeof request,"%s%s%s",
				                  state->saved_request,
				                  *continuation ? " " : "",continuation);
				if (length < 0 || (size_t)length >= sizeof request ||
				    !expand_request(state,request,path,line_number))
					goto finish;
			}
			continue;
		}

		if (!strncmp(content,":de:",4)) {
			const char *cursor = content + 4;
			char *global;

			if (!state->have_lemma || *cursor == ' ' || *cursor == '\t' ||
			    !flush_derivation(state,path,line_number) ||
			    !take_token(&cursor,state->derivation_stem,
			                sizeof state->derivation_stem) ||
			    !take_token(&cursor,state->derivation_type,
			                sizeof state->derivation_type) ||
			    !valid_derivation_name(state->derivation_type)) {
				fprintf(stderr,
				        "morpheus-gener-prepare: %s:%llu: invalid derivation record\n",
				        path,line_number);
				goto finish;
			}
			global = trim((char *)cursor);
			if (!copy_text(state->derivation_keys,
			               sizeof state->derivation_keys,global))
				goto write_error;
			state->saved_request[0] = 0;
			state->have_explicit_request = 0;
			state->base = BASE_DERIVATION;
			state->have_derivation = 1;
			if (!state->historical &&
			    !remember_group(state,global,path,line_number))
				goto finish;
			continue;
		}

		if (*content == ';') {
			const char *cursor = content + 1;
			char request[LONGSTRING];

			if (!state->have_derivation ||
			    !take_token(&cursor,state->saved_request,
			                sizeof state->saved_request) ||
			    !copy_text(request,sizeof request,trim(content + 1))) {
				fprintf(stderr,
				        "morpheus-gener-prepare: %s:%llu: invalid principal-part request\n",
				        path,line_number);
				goto finish;
			}
			state->have_explicit_request = 1;
			state->base = BASE_DERIVATION;
			if (!expand_request(state,request,path,line_number))
				goto finish;
			continue;
		}
	}
	if (ferror(input)) {
		report_errno("cannot read",path);
		goto finish;
	}
	if (!flush_derivation(state,path,line_number + 1) ||
	    !finish_lemma(state,path))
		goto finish;
	result = 1;
	goto finish;

write_error:
	fprintf(stderr,"morpheus-gener-prepare: out of memory\n");

finish:
	if (fclose(input) && result) {
		report_errno("cannot close",path);
		result = 0;
	}
	return result;
}

/*
 * Move the records whose stem only occurs in compounds (`comp_only`) to a
 * block of their own, under the lemma prefixed with '-' (-dhme/w): analysis
 * accepts their forms only after a preverb (checkgenwds.c), so the simple
 * lemma must not generate them (dhme/w, only in a)podhme/w, e)pidhme/w...;
 * the compound adjective stem a)ndr under a)nh/r), while its compounds do.
 * The generation index keeps that key, which no canonical request can name;
 * the runtime reads it only to compose a compound. A lemma left without
 * records produces no block in the index.
 */
static int
move_compound_only_records(prepared_buffer *prepared)
{
	prepared_buffer moved = { 0 };
	size_t read = 0;
	size_t write = 0;
	const char *lemma = NULL;
	size_t lemma_length = 0;
	int lemma_moved = 0;
	int result = 0;

	while (read < prepared->size) {
		const char *line = prepared->data + read;
		const char *end = memchr(line,'\n',prepared->size - read);
		size_t length = end ? (size_t)(end - line) + 1 : prepared->size - read;
		int keep = 1;

		if (length > 4 && !strncmp(line,":le:",4)) {
			lemma = line + 4;
			lemma_length = length - 4;
			while (lemma_length &&
			       strchr(" \t\r\n",lemma[lemma_length - 1]))
				lemma_length--;
			while (lemma_length && strchr(" \t",*lemma))
				lemma++, lemma_length--;
			lemma_moved = 0;
		} else if (length > 4 && line[0] == ':') {
			const char *cursor = line + 4;
			const char *limit = line + length;

			/*
			 * The keys follow the stem; compare whole keys only. A type
			 * token may join several keys with commas (aor2,comp_only).
			 */
			while (cursor < limit && !strchr(" \t\r\n",*cursor))
				cursor++;
			while (cursor < limit) {
				const char *token;

				while (cursor < limit && strchr(" \t\r\n,",*cursor))
					cursor++;
				token = cursor;
				while (cursor < limit && !strchr(" \t\r\n,",*cursor))
					cursor++;
				if (cursor - token == 9 && !memcmp(token,"comp_only",9)) {
					keep = 0;
					break;
				}
			}
		}
		if (!keep && lemma && lemma_length) {
			if (!lemma_moved &&
			    (!append_bytes(&moved,":le:-",5) ||
			     !append_bytes(&moved,lemma,lemma_length) ||
			     !append_bytes(&moved,"\n",1)))
				goto finish;
			lemma_moved = 1;
			if (!append_bytes(&moved,line,length) ||
			    (line[length - 1] != '\n' && !append_bytes(&moved,"\n",1)))
				goto finish;
		}
		if (keep) {
			if (write != read) {
				memmove(prepared->data + write,line,length);
				/* The lines that follow may be moved over the old one. */
				if (lemma && lemma >= line && lemma < line + length)
					lemma = prepared->data + write + (lemma - line);
			}
			write += length;
		}
		read += length;
	}
	prepared->size = write;
	if (moved.size && prepared->size &&
	    prepared->data[prepared->size - 1] != '\n' &&
	    !append_bytes(prepared,"\n",1))
		goto finish;
	if (moved.size && !append_bytes(prepared,moved.data,moved.size))
		goto finish;
	result = 1;

finish:
	free(moved.data);
	if (!result)
		fprintf(stderr,"morpheus-gener-prepare: out of memory\n");
	return result;
}

static int
write_output(const prepared_buffer *prepared, const char *path)
{
	FILE *output;
	int result = 0;

	output = fopen(path,"wb");
	if (!output) {
		report_errno("cannot create",path);
		return 0;
	}
	if (prepared->size &&
	    fwrite(prepared->data,1,prepared->size,output) != prepared->size) {
		report_errno("cannot write",path);
		goto finish;
	}
	result = 1;

finish:
	if (fclose(output) && result) {
		report_errno("cannot close",path);
		result = 0;
	}
	if (!result)
		remove(path);
	return result;
}

int
main(int argc, char **argv)
{
	prepared_buffer prepared = { 0 };
	prepare_state state = { 0 };
	exception_set exceptions = { 0 };
	exception_set *active_exceptions = NULL;
	patch_set patches = { 0 };
	patch_set *active_patches = NULL;
	const char *output_path;
	const char *language = NULL;
	int input;
	int result = EXIT_FAILURE;

#ifdef __EMSCRIPTEN__
	/* The packaged module serves the stemlib from MEMFS at /morphlib. An
	 * explicit MORPHLIB (the Emscripten test build under NODERAWFS) wins. */
	if (setenv("MORPHLIB","/morphlib",0)) {
		report_errno("cannot configure","MORPHLIB");
		return EXIT_FAILURE;
	}
#endif

	/* Options precede the output path, in any order, each at most once. */
	for (input = 1; input < argc && !strncmp(argv[input],"--",2); input++) {
		if (!strcmp(argv[input],"--historical") &&
		    !state.historical) {
			state.historical = 1;
		} else if (!strcmp(argv[input],"--exceptions") && input + 1 < argc &&
		           !active_exceptions) {
			if (!load_exceptions(&exceptions,argv[++input]))
				goto finish;
			active_exceptions = &exceptions;
		} else if (!strcmp(argv[input],"--patches") && input + 1 < argc &&
		           !active_patches) {
			if (!load_patches(&patches,argv[++input]))
				goto finish;
			active_patches = &patches;
		} else if (!strcmp(argv[input],"--language") && input + 1 < argc &&
		           !language) {
			language = argv[++input];
			if (!strcmp(language,"latin"))
				set_lang(LATIN);
			else if (strcmp(language,"greek"))
				goto usage;
		} else {
			goto usage;
		}
	}
	/*
	 * --historical reproduces the historical preparation, whose index is
	 * pinned (5aa76d8c...): it reads the sources unpatched.
	 */
	if (state.historical && active_patches) {
		fprintf(stderr,
		        "morpheus-gener-prepare: --historical reads the sources unpatched; it cannot be combined with --patches\n");
		goto finish;
	}
	/* No Latin index was ever built that way: do_conj had no "full" mode. */
	if (state.historical && cur_lang() == LATIN) {
		fprintf(stderr,
		        "morpheus-gener-prepare: --historical is the preparation of the Greek sources\n");
		goto finish;
	}
	if (argc - input < 2) {
usage:
		fprintf(stderr,
		        "usage: morpheus_gener_source_preparer [--language greek|latin] [--historical] [--exceptions MANIFEST] [--patches MANIFEST] OUTPUT INPUT...\n");
		goto finish;
	}
	output_path = argv[input++];
	state.output = &prepared;
	for (; input != argc; input++) {
		if (!prepare_file(&state,active_exceptions,active_patches,
		                  argv[input]))
			goto finish;
	}
	if ((active_exceptions && !all_exceptions_seen(active_exceptions)) ||
	    (active_patches && !all_patches_seen(active_patches)))
		goto finish;
	if (!state.historical && !move_compound_only_records(&prepared))
		goto finish;
	if (!write_output(&prepared,output_path))
		goto finish;
	result = EXIT_SUCCESS;

finish:
	free_exceptions(&exceptions);
	free_patches(&patches);
	free(state.groups);
	free(state.base_prefix);
	free(prepared.data);
	return result;
}
