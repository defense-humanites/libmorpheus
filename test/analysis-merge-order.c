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
 * Records with the same marks are one reading, whatever their order. It has
 * the flags that are true in each of its dialects, whichever record says so
 * (issue #201), and a region when all of them have one (issue #301).
 */
typedef struct {
	const char *stem;
	Dialect dialect;
	GeogRegion region;
	int flags;		/* 1: contracted, 2: syncope, 4: unaugmented */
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
		MorphFlags *flags = morphflags_of(stem_gstr_of(&record));

		set_rawword(&record,"alpha");
		set_workword(&record,"alpha");
		set_lemma(&record,"alpha");
		set_stem(&record,from->stem);
		set_dialect(stem_gstr_of(&record),from->dialect);
		set_geogregion(stem_gstr_of(&record),from->region);
		if (from->flags & 1) add_morphflag(flags,CONTRACTED);
		if (from->flags & 2) add_morphflag(flags,SYNCOPE);
		/* On a stem, it asks for an indicative. */
		if (from->flags & 4)
			add_morphflag(morphflags_of(ends_gstr_of(&record)),UNAUGMENTED);
		assert(AddAnalysis(&word,&record) == !i);
	}
	assert(totanal_of(&word) == 1);
	reading = analysis_of(&word)[0];
	ReleaseGkAnalStorage(&word);
	return reading;
}

static int joined_flags(gk_analysis *reading)
{
	return !!has_morphflag(morphflags_of(reading),CONTRACTED) +
	       2*!!has_morphflag(morphflags_of(reading),SYNCOPE) +
	       4*!!has_morphflag(morphflags_of(reading),UNAUGMENTED);
}

static void check_joined_records(void)
{
	enum { STEMS = 2, SETS = 8, RECORDS_JOINED = STEMS*DIALECT_SETS*SETS };
	static const int orders[6][3] = {
		{ 0, 1, 2 }, { 0, 2, 1 }, { 1, 0, 2 }, { 1, 2, 0 }, { 2, 0, 1 }, { 2, 1, 0 }
	};
	joined_record records[RECORDS_JOINED];
	int set[3];
	int i;

	for (i = 0; i < RECORDS_JOINED; i++) {
		records[i].stem = i%STEMS ? "a_l" : "al";
		records[i].dialect = dialects[i/STEMS%DIALECT_SETS];
		records[i].flags = i/STEMS/DIALECT_SETS;
		records[i].region = (GeogRegion)(i%3);
	}
	for (set[0] = 0; set[0] < RECORDS_JOINED; set[0]++)
		for (set[1] = set[0]; set[1] < RECORDS_JOINED; set[1]++)
			for (set[2] = set[1]; set[2] < RECORDS_JOINED; set[2]++) {
				gk_analysis first = { 0 };

				for (i = 0; i < 6; i++) {
					const int order[3] = { set[orders[i][0]],
					    set[orders[i][1]], set[orders[i][2]] };
					gk_analysis one = joined(records,order,3);

					if (!i) first = one;
					assert(!strcmp(stem_of(&one),stem_of(&first)));
					assert(dialect_of(&one) == dialect_of(&first));
					assert(geogregion_of(&one) == geogregion_of(&first));
					assert(joined_flags(&one) == joined_flags(&first));
				}
			}
}

static void check_joined_flags(void)
{
	static const struct { joined_record records[3]; int count; int flags; } cases[] = {
		/* In every dialect, two records add up. */
		{ { { "al", 0, 0, 1 }, { "al", 0, 0, 2 } }, 2, 3 },
		/* What is true of one dialect only is not said of both. */
		{ { { "al", IONIC, 0, 1 }, { "al", EPIC, 0, 2 } }, 2, 0 },
		{ { { "al", IONIC, 0, 1 }, { "al", EPIC, 0, 3 } }, 2, 1 },
		{ { { "al", IONIC, 0, 1 }, { "al", EPIC, 0, 0 },
		    { "al", IONIC|EPIC, 0, 1 } }, 3, 1 },
		/* A form found with its augment is not without one. */
		{ { { "al", IONIC, 0, 4 }, { "al", IONIC, 0, 1 } }, 2, 1 },
		{ { { "al", IONIC, 0, 4 }, { "al", EPIC, 0, 4 } }, 2, 4 },
		/* The ordinary form speaks alone. */
		{ { { "al", IONIC, 0, 3 }, { "al", 0, 0, 1 } }, 2, 1 }
	};
	static const int order[3] = { 0, 1, 2 };
	size_t i;

	for (i = 0; i < sizeof cases/sizeof cases[0]; i++) {
		gk_analysis one = joined(cases[i].records,order,cases[i].count);

		assert(joined_flags(&one) == cases[i].flags);
	}
	{
		static const joined_record breathings[] = {
			{ "a(lu", IONIC, 1, 0 }, { "a)lu", EPIC, 2, 0 }
		};
		gk_analysis one = joined(breathings,order,2);

		assert(!strcmp(stem_of(&one),"a)lu"));
		assert(geogregion_of(&one) == 3);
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
	check_joined_flags();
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
