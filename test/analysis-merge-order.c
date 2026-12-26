// SPDX-License-Identifier: AGPL-3.0-or-later

/*
 * The readings of one form do not depend on the order in which its records
 * are read (issue #187): every sequence of four records, drawn from four sets
 * of marks and four of dialects, gives what the same records give in order,
 * and what they say, dialect by dialect.
 */

#include <assert.h>
#include <stdlib.h>
#include <string.h>

#include <gkstring.h>
#include <morphflags.h>

#include "../src/anal/checkgenwds.proto.h"
#include "../src/morphlib/gkstring.proto.h"
#include "../src/morphlib/morphflags.proto.h"
#include "../src/morphlib/runtime_context.h"

int quickflag = 0;

enum { MARK_SETS = 4, DIALECT_SETS = 4, KINDS = MARK_SETS*DIALECT_SETS,
       RECORDS = 4 };

static const Dialect dialects[DIALECT_SETS] = { 0, IONIC, EPIC, IONIC|EPIC };

static int add_record(gk_word *word, int kind)
{
	gk_word record = { 0 };
	MorphFlags *flags = morphflags_of(stem_gstr_of(&record));

	set_rawword(&record,"alpha");
	set_workword(&record,"alpha");
	set_lemma(&record,"alpha");
	if ((kind/DIALECT_SETS) & 1) add_morphflag(flags,LATE);
	if ((kind/DIALECT_SETS) & 2) add_morphflag(flags,POETIC);
	set_dialect(stem_gstr_of(&record),dialects[kind%DIALECT_SETS]);
	return AddAnalysis(word,&record);
}

/*
 * One bit for each reading: its marks, and a dialect or none. No reading may
 * come twice, nor two with the same marks.
 */
static unsigned readings(const int *kinds, int count)
{
	gk_word word = { 0 };
	unsigned found = 0;
	unsigned marks_seen = 0;
	int i;

	set_rawword(&word,"alpha");
	/* Only the first one is a form that was not found yet. */
	for (i = 0; i < count; i++)
		assert(add_record(&word,kinds[i]) == !i);
	for (i = 0; i < totanal_of(&word); i++) {
		gk_analysis *anal = analysis_of(&word)+i;
		const int marks = !!has_morphflag(morphflags_of(anal),LATE) +
		                  2*!!has_morphflag(morphflags_of(anal),POETIC);

		assert(!(marks_seen & (1u << marks)));
		marks_seen |= 1u << marks;
		if (!dialect_of(anal)) found |= 1u << (3*marks);
		if (dialect_of(anal) & IONIC) found |= 1u << (3*marks+1);
		if (dialect_of(anal) & EPIC) found |= 1u << (3*marks+2);
		assert(!(dialect_of(anal) & ~(IONIC|EPIC)));
	}
	ReleaseGkAnalStorage(&word);
	return found;
}

/* What the records say: the fewest marks under which each dialect is given. */
static unsigned expected_readings(const int *kinds, int count)
{
	unsigned expected = 0;
	int marks;
	int slot;

	for (marks = 0; marks < MARK_SETS; marks++)
		for (slot = 0; slot < 3; slot++) {
			int given = 0;
			int any = 0;
			int covered = 0;
			int i;

			for (i = 0; i < count; i++) {
				const int other = kinds[i]/DIALECT_SETS;
				const Dialect dialect = dialects[kinds[i]%DIALECT_SETS];
				const int says = !slot ? !dialect
				    : !!(dialect & (slot == 1 ? IONIC : EPIC));

				if (other == marks) {
					given |= says;
					any |= !dialect;
				} else if (!(other & ~marks) && (says || !dialect))
					covered = 1;
			}
			/* without a dialect, a reading is of all of them */
			if (given && !covered && (!slot || !any))
				expected |= 1u << (3*marks+slot);
		}
	return expected;
}

/*
 * Records with the same marks are one reading, of a region when all of them
 * are of one, whatever their order (issue #301).
 */
typedef struct {
	Dialect dialect;
	GeogRegion region;
} joined_record;

static gk_analysis joined(const joined_record *records, const int *order, int count)
{
	gk_word word = { 0 };
	gk_analysis reading;
	int i;

	set_rawword(&word,"alpha");
	for (i = 0; i < count; i++) {
		const joined_record *from = records+order[i];
		gk_word record = { 0 };

		set_rawword(&record,"alpha");
		set_workword(&record,"alpha");
		set_lemma(&record,"alpha");
		set_dialect(stem_gstr_of(&record),from->dialect);
		set_geogregion(stem_gstr_of(&record),from->region);
		assert(AddAnalysis(&word,&record) == !i);
	}
	assert(totanal_of(&word) == 1);
	reading = analysis_of(&word)[0];
	ReleaseGkAnalStorage(&word);
	return reading;
}

static void check_joined_records(void)
{
	static const joined_record records[] = {
		{ IONIC, 1 }, { EPIC, 2 }, { DORIC, 1 }, { 0, 0 }, { ATTIC, 2 }
	};
	static const int orders[6][3] = {
		{ 0, 1, 2 }, { 0, 2, 1 }, { 1, 0, 2 }, { 1, 2, 0 }, { 2, 0, 1 }, { 2, 1, 0 }
	};
	int set[3];

	for (set[0] = 0; set[0] < 5; set[0]++)
		for (set[1] = set[0]+1; set[1] < 5; set[1]++)
			for (set[2] = set[1]+1; set[2] < 5; set[2]++) {
				gk_analysis first = { 0 };
				int i;

				for (i = 0; i < 6; i++) {
					const int order[3] = { set[orders[i][0]],
					    set[orders[i][1]], set[orders[i][2]] };
					gk_analysis one = joined(records,order,3);

					if (!i) first = one;
					assert(dialect_of(&one) == dialect_of(&first));
					assert(geogregion_of(&one) == geogregion_of(&first));
				}
			}
	{
		const int pair[2] = { 0, 1 };
		gk_analysis one = joined(records,pair,2);

		assert(dialect_of(&one) == (IONIC|EPIC));
		assert(geogregion_of(&one) == 3);
	}
	{
		const int pair[2] = { 1, 3 };
		gk_analysis one = joined(records,pair,2);

		assert(!dialect_of(&one) && !geogregion_of(&one));
	}
}

/* The crasis of a reading that is joined to another does not stay behind. */
static void check_joined_crasis(void)
{
	gk_word word = { 0 };
	int i;

	set_rawword(&word,"alpha");
	for (i = 0; i < 3; i++) {
		gk_word record = { 0 };

		set_rawword(&record,"alpha");
		set_workword(&record,"alpha");
		set_lemma(&record,i < 2 ? "alpha" : "beta");
		if (i < 2) set_crasis(&record,"w)=");
		AddAnalysis(&word,&record);
	}
	assert(totanal_of(&word) == 2);
	assert(!strcmp(crasis_of(analysis_of(&word)),"w)="));
	assert(!crasis_of(analysis_of(&word)+1)[0]);
	ReleaseGkAnalStorage(&word);
}

int main(void)
{
	morpheus_runtime_context *context = morpheus_runtime_context_create();
	int kinds[RECORDS];
	int count;

	assert(context);
	morpheus_runtime_context_activate(context);
	check_joined_records();
	check_joined_crasis();
	for (count = 1; count <= RECORDS; count++) {
		long total = 1;
		long sequence;
		int i;

		for (i = 0; i < count; i++) total *= KINDS;
		for (sequence = 0; sequence < total; sequence++) {
			long rest = sequence;

			for (i = 0; i < count; i++, rest /= KINDS)
				kinds[i] = (int)(rest%KINDS);
			assert(readings(kinds,count) == expected_readings(kinds,count));
		}
	}
	morpheus_runtime_context_activate(NULL);
	morpheus_runtime_context_destroy(context);
	return 0;
}
