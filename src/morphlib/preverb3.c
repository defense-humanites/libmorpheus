#include "morphlib_internal.h"
#include <contract.h>

#include "preverb3.proto.h"

/*
 * nextpreverb() finds its place in the table again by the raw preverb it
 * last returned, so each must come once: with a line given twice, it would
 * return the same preverb forever. A second line for a raw preverb is
 * ignored. The order of the table still counts: the first reading that
 * works is kept, so the longer of two preverbs should come first.
 */
static int drop_repeated_preverbs(gk_string *table, int count)
{
  int kept = 0;
  int i;
  int j;

  for (i = 0; i < count; i++) {
    for (j = 0; j < kept; j++)
      if (!strcmp(gkstring_of(table+i),gkstring_of(table+j))) break;
    if (j < kept) continue;
    if (kept != i) table[kept] = table[i];
    kept++;
  }
  return(kept);
}

/*
 * nextpreverb() tries the raw preverbs against every beginning of every word:
 * chain those with the same first letter, in table order. No raw preverb is
 * empty: load_euph_tab() refuses such a line.
 */
static int chain_preverbs(morpheus_runtime_context *context)
{
  int *next;
  int i;

  memset(context->raw_preverb_first,0,sizeof context->raw_preverb_first);
  next = calloc((size_t)context->raw_preverb_count + 1,sizeof *next);
  if (!next) {
    morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_NO_MEMORY);
    return(0);
  }
  for (i = context->raw_preverb_count - 1; i >= 0; i--) {
    unsigned char first =
      (unsigned char)gkstring_of(context->raw_preverb_table+i)[0];

    next[i] = context->raw_preverb_first[first];
    context->raw_preverb_first[first] = i + 1;
  }
  free(context->raw_preverb_next);
  context->raw_preverb_next = next;
  return(1);
}

static int find_raw_preverb(const morpheus_runtime_context *context,
                            const char *raw)
{
  int i = context->raw_preverb_first[(unsigned char)*raw];

  while (i && strcmp(raw,gkstring_of(context->raw_preverb_table+i-1)))
    i = context->raw_preverb_next[i-1];
  return(i);
}

static int ensure_preverb_table(void)
{
  morpheus_runtime_context *context = morpheus_runtime_context_current();

  if (context->raw_preverb_table &&
      context->raw_preverb_language == cur_lang())
    return(1);

  if (context->raw_preverb_table) {
    FreeGkString(context->raw_preverb_table);
    context->raw_preverb_table = NULL;
    context->raw_preverb_count = 0;
  }

  context->raw_preverb_table =
    load_euph_tab(RAWPBLIST,&context->raw_preverb_count,NO);
  if (!context->raw_preverb_table) {
    morpheus_runtime_diagnostic("Could not create preverb table!\n");
    return(0);
  }
  context->raw_preverb_count =
    drop_repeated_preverbs(context->raw_preverb_table,
                           context->raw_preverb_count);
  if (!chain_preverbs(context)) {
    FreeGkString(context->raw_preverb_table);
    context->raw_preverb_table = NULL;
    context->raw_preverb_count = 0;
    return(0);
  }
  context->raw_preverb_language = cur_lang();
  return(1);
}

static int valid_preverb_argument(const void *argument)
{
  if (argument) return(1);
  morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_INTERNAL);
  return(0);
}

int nextpreverb(char *word, char *oldprevb, char *pblemma, gk_string *gstr)
{
  morpheus_runtime_context *context = morpheus_runtime_context_current();
  gk_string *prevb_table;
  int previous;		/* 1 plus the place of oldprevb, or 0 */
  int next;

  if (!valid_preverb_argument(word) ||
      !valid_preverb_argument(oldprevb) ||
      !valid_preverb_argument(pblemma) ||
      !valid_preverb_argument(gstr))
    return(0);
  if (!ensure_preverb_table()) return(0);
  prevb_table = context->raw_preverb_table;

  /*
   * Go on after oldprevb itself: not after a shorter preverb that begins it,
   * or a table that gives "pro" before "prod" would return "prod" forever.
   */
  previous = *oldprevb ? find_raw_preverb(context,oldprevb) : 0;
  if (*oldprevb && !previous) return(0);

  for (next = context->raw_preverb_first[(unsigned char)*word]; next;
       next = context->raw_preverb_next[next-1]) {
    int i = next - 1;

    if (next <= previous) continue;
    /*
       if (! Xstrncmp(prevbtab[i].rawstring,word,Xstrlen(prevbtab[i].rawstring))) {
       */
    if( has_rawpreverb(word,prevb_table+i) ) {
      
      char tmp[MAXWORDSIZE];
      
      Xstrncpy(oldprevb,gkstring_of(prevb_table+i),MAXWORDSIZE);
      Xstrncpy(pblemma,gkstring_of(prevb_table+i)+MAXSUBSTRING,MAXWORDSIZE);
      Xstrncpy(tmp,word+Xstrlen(gkstring_of(prevb_table+i)) ,MAXWORDSIZE);
      Xstrncpy(word,tmp,MAXWORDSIZE);
      
      /*
       * if no *pbflags set, then accept anything. otherwise, make sure that
       * you have an overlap
       */
      /*
       * grc 6/27/89
       *
       * that will not work--if you have a)podi-, then a)po- with its flag "raw_preverb" will
       * not match "di" which is not a raw_preverb.
       */
      
      if( ! no_morphflag(morphflags_of(gstr)) &&  
	 overlap_morphflags(morphflags_of(gstr) ,morphflags_of(prevb_table+i))
	 &&  has_morphflag(morphflags_of(gstr),RAW_PREVERB) ) {
	/* The word has lost that preverb: go down the chain of its new letter. */
	return(nextpreverb(word,oldprevb,pblemma,gstr));
      }
      
      add_morphflags(gstr,morphflags_of(prevb_table+i));
      if( dialect_of(prevb_table+i) ) {
	dialect_of(gstr) = dialect_of(prevb_table+i);
      }
      
      /*
	 add_dialect(gstr,dialect_of(PrevbTable+i));
	 if( prevbtab[i].pbflags ) {
	 int j;
	 
	 for(j=0;j<3;j++)
	 add_morphflag(pbflags , (prevbtab[i].pbflags)[j] );
	 }
	 */
      return (1);
    }
  }
  
  return(0);
}

int has_rawpreverb(char *curpb, gk_string *pbentry)
{
  const char *raw;

  if (!valid_preverb_argument(curpb) ||
      !valid_preverb_argument(pbentry))
    return(0);
  raw = gkstring_of(pbentry);
  /*
   * nextpreverb() tries every raw preverb against the word: a non-empty
   * preverb whose first byte differs cannot match, so skip the comparison.
   */
  if (raw[0] && raw[0] != curpb[0])
    return(0);
  return(!Xstrncmp(curpb,raw,Xstrlen(raw)));
}

int is_rawpreverb(char *s)
{
	morpheus_runtime_context *context = morpheus_runtime_context_current();

	if (!valid_preverb_argument(s)) return(0);
	if (!ensure_preverb_table()) return(0);
	return(find_raw_preverb(context,s) != 0);
}

/*
 * The preverbs that analysis reports (the second column of the raw preverb
 * table: a)po/, su/n, e)k...), each once, in table order. Stores at most
 * capacity pointers into the table and returns how many there are, or -1
 * when the table cannot be loaded.
 */
int preverb_lemmas(const char **lemmas, int capacity)
{
	morpheus_runtime_context *context = morpheus_runtime_context_current();
	int count = 0;
	int i;
	int j;

	if (!valid_preverb_argument(lemmas)) return(-1);
	if (!ensure_preverb_table()) return(-1);
	for ( i = 0; i < context->raw_preverb_count; i++) {
		const char *lemma =
		    gkstring_of(context->raw_preverb_table+i)+MAXSUBSTRING;

		if (!*lemma) continue;
		for (j = 0; j < count; j++)
			if (!strcmp(lemmas[j],lemma)) break;
		if (j < count) continue;
		if (count == capacity) return(-1);
		lemmas[count++] = lemma;
	}
	return(count);
}

/*
 * The raw preverbs that the table reads as one preverb (con, com, col, cor
 * for con), in table order. Stores at most capacity pointers into the table
 * and returns how many there are, or -1 when the table cannot be loaded.
 */
int preverb_spellings(const char *lemma, const char **raw, int capacity)
{
	morpheus_runtime_context *context = morpheus_runtime_context_current();
	int count = 0;
	int i;

	if (!valid_preverb_argument(lemma) || !valid_preverb_argument(raw))
		return(-1);
	if (!ensure_preverb_table()) return(-1);
	for ( i = 0; i < context->raw_preverb_count; i++) {
		const gk_string *entry = context->raw_preverb_table+i;

		if (strcmp(gkstring_of(entry)+MAXSUBSTRING,lemma)) continue;
		if (count == capacity) return(-1);
		raw[count++] = gkstring_of(entry);
	}
	return(count);
}

/*
 * The preverb as which the table reads a raw one (re for red, de_ for de), or
 * NULL when it has no such line or cannot be loaded. The pointer is into the
 * table.
 */
const char *preverb_read_as(const char *raw)
{
	morpheus_runtime_context *context = morpheus_runtime_context_current();
	int i;

	if (!valid_preverb_argument(raw) || !ensure_preverb_table()) return(NULL);
	for ( i = 0; i < context->raw_preverb_count; i++)
		if (!strcmp(gkstring_of(context->raw_preverb_table+i),raw))
			return(gkstring_of(context->raw_preverb_table+i)+MAXSUBSTRING);
	return(NULL);
}
