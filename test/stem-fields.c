// SPDX-License-Identifier: AGPL-3.0-or-later

/* The fields and the entries of a stem index, those too long for their buffer. */

#include <assert.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>

#include <gkstring.h>
#include <endtags.h>
#include <endindex.h>

#include "../src/anal/checkirreg.proto.h"
#include "../src/anal/checkstem.proto.h"
#include "../src/anal/checkstring.proto.h"
#include "../src/gkends/endindex.proto.h"
#include "../src/morphlib/retrentry.proto.h"
#include "../src/morphlib/runtime_context.h"
#include "../src/morphlib/runtime_context_internal.h"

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

/* As src/anal/checkstem.c declares it. */
int comstemtypes(char *, char *, char *);

/* The entries that no longer fit are not left out without an error. */
static void
check_joined_entries(size_t entries, int fit)
{
	char keys[LONGSTRING] = { 0 };
	size_t i;

	for (i = 0; i < entries; i++)
		strcat(keys,i ? " :lemma:os_ou" : ":lemma:os_ou");
	assert(strlen(keys) < sizeof keys);
	assert(comstemtypes("stem",keys,"os_ou") == fit);
	assert(morpheus_runtime_context_error(morpheus_runtime_context_current()) ==
	       (fit ? MORPHEUS_RUNTIME_ERROR_NONE : MORPHEUS_RUNTIME_ERROR_INTERNAL));
	morpheus_runtime_context_clear_error(morpheus_runtime_context_current());
}

/* Nor is a line of an index longer than the text that receives it. */
static void
check_long_line(size_t length, morpheus_runtime_error expected)
{
	char line[2 * LONGSTRING] = "a ";
	char *lines[] = { line };
	char ending[] = "a";
	char keys[LONGSTRING];
	endind index = { 0 };

	memset(line + 2,'k',length);
	endeptr_of(&index) = lines;
	endlen_of(&index) = 1;
	assert(checkendind(&index,ending,keys,strncmp));
	assert(morpheus_runtime_context_error(morpheus_runtime_context_current()) ==
	       expected);
	morpheus_runtime_context_clear_error(morpheus_runtime_context_current());
}

/* The same in a stem index, which is read from its file. */
static void
check_long_index_line(size_t length, morpheus_runtime_error expected)
{
	/* A context keeps an index open: each length has its own. */
	char name[40];
	char path[60];
	char stem[] = "a";
	char keys[LONGSTRING];
	FILE *file;
	size_t i;

	snprintf(name,sizeof name,"stem-fields-%zu",length);
	snprintf(path,sizeof path,"Greek/%s",name);
	assert(mkdir("Greek",0777) == 0 || errno == EEXIST);
	file = fopen(path,"w");
	assert(file);
	fputs("a ",file);
	for (i = 0; i < length; i++) fputc('k',file);
	fputc('\n',file);
	assert(fclose(file) == 0);
	morpheus_runtime_context_current()->language = GREEK;
	assert(ChckFullIndex(stem,keys,name,0,strncmp));
	assert(morpheus_runtime_context_error(morpheus_runtime_context_current()) ==
	       expected);
	morpheus_runtime_context_clear_error(morpheus_runtime_context_current());
	assert(remove(path) == 0);
}

/* A word of which the normalization leaves nothing is not read past its end. */
static void
check_empty_word(void)
{
	char word[] = "\0uua";

	assert(u2v(word) == 0);
	assert(!memcmp(word,"\0uua",sizeof word));
	strcpy(word,"uua");
	assert(u2v(word) == 1);
}

int
main(void)
{
	morpheus_runtime_context *context = morpheus_runtime_context_create();
	morpheus_runtime_context *previous;
	char root[] = ".";
	size_t length;

	assert(context);
	previous = morpheus_runtime_context_activate(context);
	morpheus_runtime_context_set_diagnostics(context,0);
	for (length = 0; length <= 2 * MAXWORDSIZE; length++) check_field(length);
	check_irregular_form(20);
	check_irregular_form(MAXWORDSIZE);
	check_irregular_form(300);
	/* A form that was cut is recorded too. */
	morpheus_runtime_context_clear_error(context);
	check_joined_entries(20,1);
	check_joined_entries(70,0);
	check_long_line(LONGSTRING - 1,MORPHEUS_RUNTIME_ERROR_NONE);
	check_long_line(LONGSTRING,MORPHEUS_RUNTIME_ERROR_INTERNAL);
	context->stemlib_path = root;
	check_long_index_line(LONGSTRING - 1,MORPHEUS_RUNTIME_ERROR_NONE);
	check_long_index_line(LONGSTRING,MORPHEUS_RUNTIME_ERROR_INTERNAL);
	context->stemlib_path = NULL;
	check_empty_word();
	morpheus_runtime_context_activate(previous);
	morpheus_runtime_context_destroy(context);
	return 0;
}
