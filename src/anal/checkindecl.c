#include "anal_internal.h"
#include <modes.h>
#include "../morphlib/runtime_context.h"
#define MAXSTEMS 10

#include "checkindecl.proto.h"
static int IndeclWorks(gk_word *, char *);


int checkindecl(gk_word *Gkword)
{
	int rval;
	int hits = 0;
	int nstems = 0;
	int i;
	int sawstems = 0;
	char *keys;
	char keybuf[LONGSTRING];
	char workword[MAXWORDSIZE];
	char stemkeys[LONGSTRING];
	char tmpword[MAXWORDSIZE];
	register char * sp;

	if (!Gkword) {
		morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_INTERNAL);
		return(0);
	}
	
/*
	keybuf = (char *)malloc((size_t)LONGSTRING);
	workword = (char *)malloc((size_t)MAXWORDSIZE);
*/
	if( (prntflags_of(Gkword) & VERBS_ONLY ) ) return(0);
	Xstrncpy(tmpword,workword_of(Gkword),MAXWORDSIZE);

	keys = keybuf;
	rval = chckindecl(tmpword,keys);
/*
printf("rval %d workword [%s] keys [%s]\n", rval, workword, keys );
*/
	if( ! rval ) {
		goto finish;
	}
	while(*keys) {	
	sp = keys;
		
/*
		sp = parsefield(sp,tmpword,':');
*/
		sp = parsefield(sp,workword,':',MAXWORDSIZE);
		if( ! workword[0] ) Xstrncpy(workword,tmpword,MAXWORDSIZE);

/*
		if( tmpword[0] ) set_workword(Gkword,tmpword);
*/
		sp = parsefield(sp,lemma_of(Gkword),':',MAXWORDSIZE);
		sp = parsefield(sp,stemkeys,' ',LONGSTRING);
		subchar(stemkeys,':',' ');

/*	
		Xstrncpy(workword,workword_of(Gkword),MAXWORDSIZE);
*/
		set_stem(Gkword,workword );
		hits += IndeclWorks(Gkword,stemkeys);
		while(*keys && ! isspace((unsigned char)*keys) ) keys++;
		while(isspace((unsigned char)*keys)) keys++;

	}
	finish:

/*
		xFree(keybuf,"keybuf");
		xFree(workword,"workword");
		keybuf = workword = NULL;
*/

	return(hits);
}

static int IndeclWorks(gk_word *Gkword, char *keys)
{
	int i;
	int rval = 0;
	gk_word * Forms;
	/*
	 * GenIrregForm() marks the word that it is given, and leaves marks on
	 * it: the next entry, and the regular forms looked up after, are not
	 * to inherit them.
	 */
	gk_string word_flags = {0};
	gk_string stem_flags = {0};
	gk_string preverb_flags = {0};
	char *odd_keys = oddkeys_of(Gkword);

	set_morphflags(&word_flags,morphflags_of(Gkword));
	set_morphflags(&stem_flags,morphflags_of(stem_gstr_of(Gkword)));
	set_morphflags(&preverb_flags,morphflags_of(prvb_gstr_of(Gkword)));

/*
printf("keys [%s] workword [%s]\n", keys, workword ); getchar();
*/
	Forms = GenIrregForm(Gkword,keys,INDECL);

	if( Forms ) {
		rval += CheckGenWords(Gkword,Forms);
		FreeGkString((gk_string *)Forms);
	} /* else
		ErrorMess("Forms was null!"); 
	*/
	/* The keys that no table knows, which GenIrregForm() leaves to us. */
	if( oddkeys_of(Gkword) != odd_keys ) {
		free(oddkeys_of(Gkword));
		oddkeys_of(Gkword) = odd_keys;
	}
	set_gwmorphflags(Gkword,morphflags_of(&word_flags));
	set_morphflags(stem_gstr_of(Gkword),morphflags_of(&stem_flags));
	set_morphflags(prvb_gstr_of(Gkword),morphflags_of(&preverb_flags));
	return(rval);
}
