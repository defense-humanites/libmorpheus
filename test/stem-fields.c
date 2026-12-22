// SPDX-License-Identifier: AGPL-3.0-or-later

/* The fields of an entry of a stem index, those too long for their buffer. */

#include <assert.h>
#include <string.h>

#include <gkstring.h>

#include "../src/anal/checkirreg.proto.h"
#include "../src/anal/checkstem.proto.h"
#include "../src/morphlib/runtime_context.h"

static void
check_field(size_t length)
{
	char entry[2 * MAXWORDSIZE + 16];
	char field[MAXWORDSIZE + 8];
	size_t kept = length < MAXWORDSIZE ? length : MAXWORDSIZE - 1;
	size_t i;
	char *rest;

	memset(entry,'q',length);
	strcpy(entry + length,":next word");
	memset(field,'#',sizeof field);
	rest = parsefield(entry,field,':',MAXWORDSIZE);

	assert(strlen(field) == kept);
	for (i = 0; i < kept; i++) assert(field[i] == 'q');
	for (i = MAXWORDSIZE; i < sizeof field; i++) assert(field[i] == '#');
	/* What follows a field that was cut is left out. */
	assert(!strcmp(rest,length < MAXWORDSIZE ? "next word" : ""));
}

/* An irregular form is copied to a buffer of MAXWORDSIZE, as its lemma is. */
static void
check_irregular_form(size_t length)
{
	gk_word word = { 0 };
	char form[LONGSTRING];
	char entry[LONGSTRING] = { 0 };
	size_t i;

	memset(entry,'q',length);
	strcpy(entry + length,":qqq:aor2_act");
	memset(form,'#',sizeof form);
	ChckIrrLemms(&word,form,entry);
	assert(strlen(form) == (length < MAXWORDSIZE ? length : MAXWORDSIZE - 1));
	for (i = MAXWORDSIZE; i < sizeof form; i++) assert(form[i] == '#');
}

int
main(void)
{
	morpheus_runtime_context *context = morpheus_runtime_context_create();
	morpheus_runtime_context *previous;
	size_t length;

	assert(context);
	previous = morpheus_runtime_context_activate(context);
	morpheus_runtime_context_set_diagnostics(context,0);
	for (length = 0; length <= 2 * MAXWORDSIZE; length++) check_field(length);
	check_irregular_form(20);
	check_irregular_form(MAXWORDSIZE);
	check_irregular_form(300);
	morpheus_runtime_context_activate(previous);
	morpheus_runtime_context_destroy(context);
	return 0;
}
