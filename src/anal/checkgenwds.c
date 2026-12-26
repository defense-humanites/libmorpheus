#include "anal_internal.h"
#include "../morphlib/runtime_context_internal.h"

#include "checkgenwds.proto.h"
#include <limits.h>

static int
valid_analysis_argument(const void *argument)
{
	if (argument) return(1);
	morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_INTERNAL);
	return(0);
}

/*
 * ok, check an array of gk_string's against a single printword to figure
 * out which ones really do match. this is where we distinguish between
 * "pisteu=sai" "pi/steusai" and "pisteu/sai"
 */

int CheckGenWords(gk_word *Gkword, gk_word *gkforms)
{
	int i = 0;
	int hits = 0;
	char accword[MAXWORDSIZE+1];
	char wordnoacute[MAXWORDSIZE+1];
	char wordnoacc[MAXWORDSIZE+1];
	char curform[MAXWORDSIZE+1];
	char * checks;
	char * preverb;
	char * lemma;
/* grc 6/8/89
	char * origword = rawword_of(gkforms);
*/
	char * origword;

	if (!valid_analysis_argument(Gkword) ||
	    !valid_analysis_argument(gkforms))
		return(0);
	preverb = preverb_of(gkforms);
	lemma = lemma_of(gkforms);
	origword = workword_of(Gkword);

	Xstrncpy(accword,origword,(int)sizeof accword);
	/*
	 * grc 10/24/87
	 *
	 * if you have a form such as "h(/bwsa", just leave it 
	 * but if you have something like "e)nh(/bwsa", where the
	 * rough breathing is marked, even after the preverb, try
	 * standardizing the orthography here.
	 *
	 * we leave this to such a late stage in the process, so that
	 * Morpheus will be able to take advantage of the fact that the
	 * rough breathing was marked.
	 */

	 zap_extra_breath(accword);
/*
 * note that diaeresis is so intermittently included that
 * you had best just ignore it at this stage.
 */
	stripdiaer(accword);

	stripquant(accword);
	Xstrncpy(wordnoacute,accword,(int)sizeof  wordnoacute);
	
/*
 *	no-- don't strip all accents. the only reason you do this is so that you can
 *	match words such as enclitics in which the accent is variable, but enclitics never
 *	take circumflexes! you don't want to interpret "ei)=si" as being from ei)mi/.
	stripacc(wordnoacute);
 *
 * grc 12/30/89
 * ho! ho! ho! not so fast--tinw=n does in fact take a circumflex. nevertheless, best to
 * leave this as is and put "tinw=n" accented into the dictionary.  otherwise, it will
 * be messy distinguishing between ei)si/ and ei)=si.
 */
 	stripacute(wordnoacute);
	
/*
printf("\nin checkgenword accword [%s]\n", accword );
*/

	hits = 0;

	for(i=0;workword_of((gkforms+i))[0];i++) {

		Xstrncpy(curform,workword_of(gkforms+i),(int)sizeof  curform);
/*
 * if we are looking at an enclitic that does not have
 * a preverb, we will not have generated it with an accent
 * (that would only come from interacting with possible words
 * around it). thus we ignore the accent on the original word.
 * 
 * this allows us to match "e)/sti" or "e)sti/" with "e)sti"
 *
 * NOTE THOUGH, that if you use this algorithim, 
 * "ti/" would match "ti"! 
 */
	if( (prntflags_of(Gkword) & IGNORE_ACCENTS) ) {
		Xstrcpy(wordnoacc,wordnoacute);
		stripacc(wordnoacc);
		checks = wordnoacc;
	
		stripacc(curform);
	} else 
		if( Is_enclitic(morphflags_of(stem_gstr_of(gkforms+i))) && ! * preverb ) {
			checks = wordnoacute;
		} /* else if( Is_proclitic(morphflags_of(gkforms+i)) ) {
			checks = wordnoacute;
	    } */else {
			checks = accword;
		}
/*
 *	grc 7/22/89
 *
 * added this routine because we were failing on tou)/neka.  the breathing was punted
 * from checks but not from curform.
 */
 	 zap_extra_breath(curform);
/*
 * grc 8/26/93
 *
 * added this routine because we were failing on qa/lamo/nde etc.
 */
 	 zap2acc(curform);

if( *(lastn(curform,1)) == HARDLONG && *(lastn(origword,1)) == HARDSHORT )  {
/*
printf("failed with curform [%s] and origword [%s]\n", curform , origword );
*/
	continue;
}
		stripdiaer(curform);
		stripmetachars(curform);
/*
printf("workword is [%s]\n", workword_of(gkforms+i));
fprintf(stdout,"comparing [%s] and [%s]\n", curform , checks );
fputc('\n',stdout);
morpheus_runtime_diagnostic("onwards\n");
*/
		if( !morphstrcmp( curform , checks )) {
/*
			if(*preverb && !Check_preverb(Gkword,gkforms+i) ) {
					near_miss(gkforms+i,checks,0);
					continue;
			}
*/
			if( Comp_only(morphflags_of(stem_gstr_of(gkforms+i))) && ! * preverb ) {
				near_miss((gk_string *)(gkforms+i),checks,COMP_ONLY);
/*
				printf("could be--[%s]",workword_of(gkforms+i));
				PrntAVerb(gkforms+i,lemma,stdout);
			printf("but this only shows up in composition\n");
*/

				continue;
			} 
			if( Not_in_compos(morphflags_of(stem_gstr_of(gkforms+i))) && *preverb ) {
				near_miss((gk_string *)(gkforms+i),checks,NOT_IN_COMPOSITION);
/*
				printf("could be--[%s]",workword_of(gkforms+i));
				PrntAVerb(gkforms+i,lemma,stdout);
			printf("but this does not show up in composition\n");
*/
				continue;

			}


			if( AddAnalysis(Gkword,gkforms+i) )
				hits++;
/*
printf("liked [%s] hits [%d]\n", checks , hits);
*/

			continue;
		} 
		near_miss((gk_string *)(gkforms+i),checks,0);
/*
		printf("wanted [%s] and got ", checks );
		PrntAVerb(gkforms+i,lemma,stdout);
*/
		
	}
	return(hits);
}

/*
 * The marks of restricted usage that an analysis carries, as bits.
 */
static unsigned usage_marks(gk_analysis *anal)
{
	static const int marks[] = { EARLY, LATE, LATER, POETIC, RARE };
	unsigned found = 0;
	size_t i;

	for(i=0;i<sizeof marks / sizeof marks[0];i++)
		if( has_morphflag(morphflags_of(anal),marks[i]) )
			found |= 1u << i;
	return(found);
}

static void drop_anal(gk_word *Gkword, int dropped)
{
	gk_analysis *anals = analysis_of(Gkword);

	totanal_of(Gkword)--;
	morpheus_runtime_context_current()->analysis_total_analyses--;
	memmove(anals+dropped,anals+dropped+1,
	        (size_t)(totanal_of(Gkword)-dropped) * sizeof *anals);
	memset(anals+totanal_of(Gkword),0,sizeof *anals);
}

/* No dialect named, which is all of them: a bit that no dialect has. */
#define ANY_DIALECT UINT32_C(0x10000)

static uint32_t flag_dialects(gk_analysis *anal)
{
	return(dialect_of(anal) ? (uint16_t)dialect_of(anal) : ANY_DIALECT);
}

/*
 * Note where each flag of an analysis that comes from one record is true: in
 * all its dialects. Of UNAUGMENTED, note where it is false. The search gives
 * it to all that it finds once it no longer asks for an augment, the forms
 * that have one included (e)/eipen), so that it only holds where no record is
 * found without it.
 */
void note_flags(gk_analysis *anal)
{
	int flag;

	for(flag=1;flag<=MORPHFLAG_MAX;flag++) {
		const int has = has_morphflag(morphflags_of(anal),flag) != 0;

		anal->gs_flag_dialects[flag-1] =
		    has != (flag == UNAUGMENTED) ? flag_dialects(anal) : 0;
	}
}

/* Give an analysis the flags that are true in every dialect that it has. */
static void settle_flags(gk_analysis *anal)
{
	const uint32_t dialects = flag_dialects(anal);
	int flag;

	for(flag=1;flag<=MORPHFLAG_MAX;flag++) {
		const uint32_t noted = anal->gs_flag_dialects[flag-1] & dialects;

		if( flag == UNAUGMENTED ? !noted : noted == dialects )
			add_morphflag(morphflags_of(anal),flag);
		else
			zap_morphflag(morphflags_of(anal),flag);
	}
}

/*
 * Take from an analysis what another one of the same form says with fewer
 * marks: a form that is Ionic without a mark need not be Ionic and late too.
 * An analysis without a dialect is of every dialect, and covers them all; it
 * is itself covered only by another such. Returns 0 when nothing is left.
 */
static int keep_uncovered(gk_analysis *anal, gk_analysis *other)
{
	const unsigned marks = usage_marks(anal);
	const unsigned fewer = usage_marks(other);

	if( fewer == marks || (fewer & ~marks) ) return(1);
	if( ! dialect_of(other) ) return(0);
	if( ! dialect_of(anal) ) return(1);
	if( ! (dialect_of(anal) & ~dialect_of(other)) ) return(0);
	dialect_of(anal) &= ~dialect_of(other);
	settle_flags(anal);
	return(1);
}

/*
 * A fixed order of the analyses that are joined, by what else they may differ
 * in: the longest stem, which has the most accents and marks of quantity, then
 * the last in the order of the letters, which puts a smooth breathing before a
 * rough one; then the crasis.
 */
static int text_order(gk_analysis *one, gk_analysis *other)
{
	const size_t length = strlen(stem_of(one));
	const size_t other_length = strlen(stem_of(other));
	const int stems = strcmp(stem_of(other),stem_of(one));

	if( length != other_length ) return(length > other_length ? -1 : 1);
	return(stems ? stems : strcmp(crasis_of(one),crasis_of(other)));
}

/*
 * Join two analyses that have the same marks of usage in the first one.
 *
 * grc 3/10/91:  if an analysis has no dialects set, then this form
 * can appear in any dialect.  don't add false constraints here.
 *
 * It is the ordinary form then, and the other one that a dialect makes alike:
 * it stands alone. Of two others, the reading has the dialects of both, and
 * the flags that are true in each of these dialects, whichever record says so
 * (issue #201). The same goes for regions: it has some when both have.
 */
static void unite(gk_analysis *anal, gk_analysis *other)
{
	const GeogRegion regions = geogregion_of(anal) && geogregion_of(other) ?
	    geogregion_of(anal) | geogregion_of(other) : 0;

	if( ! dialect_of(anal) != ! dialect_of(other) ) {
		if( dialect_of(anal) ) *anal = *other;
	} else {
		const Dialect dialects = dialect_of(anal) | dialect_of(other);
		uint32_t flags[MORPHFLAG_MAX];
		int i;

		for(i=0;i<MORPHFLAG_MAX;i++)
			flags[i] = anal->gs_flag_dialects[i] | other->gs_flag_dialects[i];
		if( text_order(anal,other) > 0 ) *anal = *other;
		memcpy(anal->gs_flag_dialects,flags,sizeof flags);
		dialect_of(anal) = dialects;
		settle_flags(anal);
	}
	geogregion_of(anal) = regions;
}

/*
 * Add an analysis to those of the same form, of which there is one at least.
 * There is one analysis for each set of marks, with the dialects that only
 * it gives the form. Its marks, dialects, and flags do not depend on the order
 * in which the records are read, nor do its stem, its crasis, and its regions
 * when all the records have the same marks. added is the first free place,
 * where the analysis is.
 */
static void join_equiv_anals(gk_word *Gkword, int added)
{
	gk_analysis *anals = analysis_of(Gkword);
	int place = added;
	int i;

	for(i=0;i<added;i++)
		if( equiv_anal(anals+added,anals+i) &&
		    usage_marks(anals+added) == usage_marks(anals+i) ) break;
	if( i < added ) {
		place = i;
		unite(anals+place,anals+added);
	} else {
		totanal_of(Gkword)++;
		morpheus_runtime_context_current()->analysis_total_analyses++;
	}

	for(i=0;i<totanal_of(Gkword);i++) {
		if( i == place || ! equiv_anal(anals+place,anals+i) ||
		    keep_uncovered(anals+place,anals+i) ) continue;
		drop_anal(Gkword,place);
		return;
	}
	for(i=totanal_of(Gkword)-1;i>=0;i--)
		if( i != place && equiv_anal(anals+place,anals+i) &&
		    ! keep_uncovered(anals+i,anals+place) ) {
			drop_anal(Gkword,i);
			if( i < place ) place--;
		}
}

int AddAnalysis(gk_word *Gkword, gk_word *gkform)
{
	gk_analysis * curanal;
	int i;
	int newlem = 1;
	char cmplem[LONGSTRING];
	morpheus_runtime_context *context = morpheus_runtime_context_current();

	if (!valid_analysis_argument(Gkword) ||
	    !valid_analysis_argument(gkform))
		return(0);

	if (context->analysis_storage_error) {
		morpheus_runtime_diagnostic("something wrong with the analysis storage!\n");
		morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_INTERNAL);
		return(0);
	}
	if (!analysis_of(Gkword) && totanal_of(Gkword) != 0) {
		morpheus_runtime_diagnostic("hey! anal pointer NULL but totanal is %d\n",
		        totanal_of(Gkword));
		context->analysis_storage_error++;
		morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_INTERNAL);
		return(0);
	}
	if (!EnsureGkAnalStorage(Gkword)) return(0);

	if( analysis_of(Gkword) == NULL ) {
		if( ! ( analysis_of(Gkword) = CreatGkAnal(4) )) {
			morpheus_runtime_diagnostic("not enough memory for greek analysis\n");
			context->analysis_storage_error++;
			morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_NO_MEMORY);
			return(0);
		}
		anal_capacity_of(Gkword) = 4;
	}


/*
	GenDictEntry(gkform,tmplem);
	if(strcmp(tmplem,lemma_of(gkform)) set_dictform(gkform,tmplem);
*/

	if( totanal_of(Gkword) >= anal_capacity_of(Gkword) ) {
		int capacity = anal_capacity_of(Gkword);
		gk_analysis *grown;
		if (capacity <= 0 || capacity > INT_MAX / 2 ||
		    (size_t)(capacity * 2) > SIZE_MAX / sizeof *grown) {
			morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_NO_MEMORY);
			return(0);
		}
		grown = realloc(analysis_of(Gkword),
		                (size_t)(capacity * 2) * sizeof *grown);
		if (!grown) {
			morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_NO_MEMORY);
			return(0);
		}
		memset(grown + capacity,0,(size_t)capacity * sizeof *grown);
		analysis_of(Gkword) = grown;
		anal_capacity_of(Gkword) = capacity * 2;
	}
	curanal = analysis_of(Gkword) + totanal_of(Gkword);
	/* A reading that was joined to another one has left itself here. */
	memset(curanal,0,sizeof *curanal);
	
	if( crasis_of(gkform)[0] ) {
		set_crasis(curanal,crasis_of(gkform));
		if( ! do_crasis((gk_string *)gkform,crasis_of(curanal)))
			return(0);
	}

	if( preverb_of(gkform)[0] ) {
		if( ! compound_verb_lemma(preverb_of(gkform),lemma_of(gkform),
		                          cmplem,sizeof lemma_of(curanal)) )
			return(0);
		set_lemma(curanal,cmplem);
	}  else
		set_lemma(curanal,lemma_of(gkform));

/*
printf("lemam now [%s]\n", lemma_of(curanal) );
*/
	set_preverb(curanal,preverb_of(gkform));

	* (prvb_gstr_of(curanal)) = * (prvb_gstr_of(gkform));
	* (aug1_gstr_of(curanal)) = * (aug1_gstr_of(gkform));
	* (stem_gstr_of(curanal)) = * (stem_gstr_of(gkform));
	* (ends_gstr_of(curanal)) = * (ends_gstr_of(gkform));

	set_rawword(curanal,rawword_of(gkform));
	set_workword(curanal,workword_of(gkform));
	
	forminfo_of(curanal) = forminfo_of(gkform);

	set_geogregion(curanal,geogregion_of(gkform)|
	                       geogregion_of(stem_gstr_of(gkform))|
	                       geogregion_of(ends_gstr_of(gkform)));
/*
	add_geogregion(curanal,geogregion_of(Gkword));
*/

	set_dialect(curanal,(dialect_of(prvb_gstr_of(curanal))|
					     dialect_of(aug1_gstr_of(curanal))|
					     dialect_of(stem_gstr_of(curanal))|
					     dialect_of(ends_gstr_of(curanal))));

	if( Has_apocope(morphflags_of(prvb_gstr_of(gkform))) ) {
 		if((dialect_of(Gkword) & HOMERIC ) )
			add_dialect(curanal,(Dialect)HOMERIC);
	}
	
	/*
	 * An unaspirated preverb is Ionic, whatever the other parts name: the
	 * infinitive katelei=n has an ending that the tables call Attic.
	 */
	if( Has_unasp_preverb(morphflags_of(prvb_gstr_of(gkform)))&& 
		getbreath(stem_of(gkform)) == ROUGHBR ) {
			 if (AndDialect(dialect_of(prvb_gstr_of(gkform)),(Dialect)IONIC) < 0)
			 	return(0);
			 set_dialect(curanal,(Dialect)IONIC);
	}
/*
	if( ((has_morphflag(morphflags_of(prvb_gstr_of(gkform)),POETIC) ) 
	          || Has_apocope(morphflags_of(prvb_gstr_of(gkform)))) 
	          && (dialect_of(Gkword) & PROSE)) {
		return(0);
	}
*/
	if( cur_lang() != LATIN && has_morphflag(morphflags_of(stem_gstr_of(gkform)) , UNAUGMENTED ) ) {
		if( dialect_of(curanal)) 
			add_dialect(curanal,(dialect_of(curanal) & (HOMERIC|IONIC)) );
		else
			add_dialect(curanal,(HOMERIC|IONIC) );
/*
 grc 6/27/95
 * i don't think so -- lack of augment ain't poetic in hdt!
   in a tragic RHESIS, its poetic because its epic/ionic.
		add_morphflag(morphflags_of(prvb_gstr_of(gkform)),POETIC) ;
 */
	/*
	 * grc 3/20/91
	 *
	 * don't accept any unaugmented forms unless you are working with the indicative
	 * -- otherwise its not a meaningful form!
	 *
	 * e)lastrh/seis is not a 2nd sg short subj aor that is unaugmented!
	 */
	 	if( mood_of(forminfo_of(curanal)) != INDICATIVE ) return(0);
	}
	set_stemtype(curanal,stemtype_of(gkform));
	set_derivtype(curanal,derivtype_of(gkform));
	set_morphflags((gk_string *)curanal,morphflags_of(gkform));
	add_morphflags((gk_string *)curanal,morphflags_of(prvb_gstr_of(gkform)));
	add_morphflags((gk_string *)curanal,morphflags_of(stem_gstr_of(gkform)));
	add_morphflags((gk_string *)curanal,morphflags_of(ends_gstr_of(gkform)));
	/*
	 * A preverb in apocope is poetic, unless Homer alone is asked for: the
	 * dialect of the word itself changes during the search. An entry that has
	 * the flag without a preverb, a)/mpwtis, says itself whether it is.
	 */
	if( Has_apocope(morphflags_of(prvb_gstr_of(gkform))) &&
	    preverb_of(gkform)[0] && GetWantDialect() != HOMERIC )
		add_morphflag(morphflags_of(curanal),POETIC);
/*
printf("analysis [%s] [%o]", rawword_of(curanal), dialect_of(curanal) );
PrntAWord(curanal,Gkword,lemma_of(curanal),stdout);
printf("prvb: "); PrntAGstr(prvb_gstr_of(curanal),stdout);
printf("aug1: "); PrntAGstr(aug1_gstr_of(curanal),stdout);
printf("stem: "); PrntAGstr(stem_gstr_of(curanal),stdout);
printf("ends: "); PrntAGstr(ends_gstr_of(curanal),stdout);

printf("\n");
*/
	note_flags(curanal);
	/*
	 * if this is just a duplicate of some other analysis, do not
	 * increment totanal_of(Gkword) -- thus leaving this redundant
	 * analysis out. Nor is another reading of a form that has one counted as
	 * found: checkstring2() goes on to search for other verbs (kera/sate).
	 */
	for(i=0;i<totanal_of(Gkword);i++) {
		if( equiv_anal(curanal,analysis_of(Gkword)+i) ) {
			join_equiv_anals(Gkword,totanal_of(Gkword));
			return(0);
		}
		if( !strcmp(lemma_of(curanal),lemma_of(analysis_of(Gkword)+i))) {
			newlem = 0;
		}
	}
	totanal_of(Gkword)++;
	context->analysis_total_analyses++;
	context->analysis_total_lemmas += newlem;
	return(1);
}

int show_totanals(void)
{
	return(morpheus_runtime_context_current()->analysis_total_analyses);
}

int show_totlems(void)
{
	return(morpheus_runtime_context_current()->analysis_total_lemmas);
}

/*
 * Whether two analyses are of the same form, whatever their dialects and
 * their marks of restricted usage.
 */
int equiv_anal(gk_analysis *anal1, gk_analysis *anal2)
{
	if (!valid_analysis_argument(anal1) ||
	    !valid_analysis_argument(anal2))
		return(0);
	if( strcmp(lemma_of(anal1),lemma_of(anal2))) 
		return(0);
	/*
	 * grc 2/16/88
	 *
	 * we were getting extraneous analyses from the form a)=gon:
	 *
	 * first, Morpheus would find the stem "a)_g" in the dictionary
	 * as the augmented doric imperfect, and would come up with the
	 * analyses.
	 * 
	 * then, Morpheus would come up with the same forms by augmenting
	 * the normal stem "a)g" to Doric "a)_g".
	 *
	 * this routine was not seeing the fact that it had redundant analsyses
	 * because the stems ("a)_g" vs. "a)g") were different.
	 * 
	 * i have therefore removed the stem comparison: heaven knows what 
	 * awful side effects this may have...
	 */
	/*if( strcmp(stem_of(anal1),stem_of(anal2))) return(0);*/
	if( strcmp(aug1_of(anal1),aug1_of(anal2))) return(0);
	if( strcmp(preverb_of(anal1),preverb_of(anal2))) return(0);
	if( strcmp(workword_of(anal1),workword_of(anal2))) return(0);
	if( strcmp(endstring_of(anal1),endstring_of(anal2))) return(0);
		
	if( ! eq_forminfo(forminfo_of(anal1),forminfo_of(anal2))) return(0);
	
	/*
	 * don't check for simple equivalence.
	 * thus, if anal2 has homeric and ionic, but anal1 has simply ionic, then anal1
	 * makes no contribution to the overall analysis (at least as far as dialects are
	 * concerned
	 */
/* grc 2/16/88 -- ignore dialects for now
 * grc 8/24/88 -- put the dialects back in */
/* grc 9/1/88 -- put them back in: don't need analysis a stating that the word
 * is ionic while analysis b says that it could be ionic and epic -- analysis a 
 * is a subset of analysis b and should be ignored 
	if( (dialect_of(anal2) | dialect_of(anal1)) != dialect_of(anal2)) return(0);
	if( dialect_of(anal2) && ! dialect_of(anal1)) return(0);
*/
/* grc 3/10/91
 * ugh -- we need the damn dialects.  somehow we are getting forms such as
 * a)dikei=te listed as doric imperatives rather than just as standard greek.
 *
 * this case states that if the existing form is not marked for any dialects, but the new
 * one is, ignore the new one, since this form can appear anywhere in greek.
 */
/*
 * grc 3/20/91
 * we are getting the analyses of a)kolouqh/sei as a doric futperf (with a)_kol--) and
 * an ionic-epic form in which the redup/augment simply does notshow up.
 * 
 * if dial2 and dial1 aren't the same and if dial2 is not a subset of dial1, then
 * keep them separate
 *
 	if( dialect_of(anal2) && 
 		((dialect_of(anal2) & (dialect_of(anal1))) == 0) ) return(0);
 * grc 3/20/91
 * gave up again trying to get this to work
 */
/*
 *  grc -- zap it for now -- does not seem to have solved the problem
 	if(  dialect_of(anal1) && dialect_of(anal2)) return(0);
 */


/* 
 * grc 8/2/95
 *  
 * if you have qhra/sw that could be aeolic/doric (all alphas)
 * or have the alpha in Attic because of the rho, then keep them
 * separate...
 */
	if( has_morphflag(morphflags_of(stem_gstr_of(anal1)),R_E_I_ALPHA) != 
	    has_morphflag(morphflags_of(stem_gstr_of(anal2)),R_E_I_ALPHA))
			return(0);

	if(stemtype_of(anal1) != stemtype_of(anal2)) return(0);

	return(1);
}
