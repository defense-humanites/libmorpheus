#include "anal_internal.h"
#include "../morphlib/runtime_context_internal.h"
#include "checkstring.proto.h"
#include "checkgenwds.proto.h"
#include "latin_spelling_internal.h"
static int check_spellings(gk_word *, int, int, int);
static int checkstring4(gk_word *);
static int quick_search_is_over(gk_word *);
static void add_apostrvowel(char *, char *, char *);
static int set_prefixed_workword(gk_word *, const char *, const char *);
/*
 * a lot of dirty work goes on here. this is where we look for things like apostrophes,
 * crasis, odd preverb forms (e.g. "cun" for "sun"), dialectical things like "tt" vs "ss" etc.
 */
gk_word * CreatGkword(int n);
void 	checkstring1(gk_word * Gkword);
void 	stand_phonetics(gk_word * Gkword);
void 	standword(char * s);
void 	stripmarks(char * word);
int 	is_blank(char * s);
int
teststring(char *string)
{
	return(checkstring(string,(PrntFlags)0,stdout));
}

static gk_word *
check_word_once(char *string, PrntFlags prntflags)
{
  gk_word *Gkword;
  if(is_blank(string) || strlen(string) >= MAXWORDSIZE) return(NULL);
  morpheus_runtime_context_current()->analysis_spellings_tried=0;
  Gkword=CreatGkword(1);
  if(!Gkword) return(NULL);
  if(!EnsureGkAnalStorage(Gkword)) {
    FreeGkword(Gkword);
    return(NULL);
  }
  set_dialect(Gkword,GetWantDialect());
  set_workword(Gkword,string);
  set_prntflags(Gkword,prntflags);
  set_rawword(Gkword,workword_of(Gkword));
  if(cur_lang() != ITALIAN) standword(workword_of(Gkword));
  stand_phonetics(Gkword);
  checkstring1(Gkword);
  return(Gkword);
}

/* The first breathing of a word, or 0. */
static int
first_breath(const char *word)
{
  for(;*word;word++)
    if(Is_breath(*word)) return(*word);
  return(0);
}

/*
 * How many letters come before the breathing of a word in a vowel: two when it
 * begins with a diphthong.
 */
static size_t
breath_place(const char *word)
{
  const char *first;

  if(!word[0]) return(1);
  first=word[1] == 'i' ? "aeou" : word[1] == 'u' ? "aeohw" : "";
  return(strchr(first,word[0]) && word[2] != DIAERESIS ? 2 : 1);
}

#define MAX_BREATH_TRIES 4

/*
 * The spellings to try for a Greek word without its breathing, which is
 * shorter than MAXWORDSIZE-1. A capital has it after the asterisk
 * (*)aqh=nai) or, in a diphthong, after the second vowel (*ai)/as): the data
 * write names in both ways, as *(/aidhs. ui- may be a diphthong, as in ui(o/s,
 * or two vowels, as in u(i+ko/s; the data have hu)/te for h)u/+te.
 */
static int
breath_tries(const char *word, char tries[MAX_BREATH_TRIES][MAXWORDSIZE])
{
  static const char breaths[]={ ')', '(' };
  const int capital=word[0] == '*';
  const size_t place=breath_place(word+capital);
  size_t places[2]={ 0, 0 };
  int count=0;
  int i;
  int j;

  if(capital || word[0] == 'r') places[0]=1;
  else if(Is_vowel(word[0])) places[0]=place;
  if(capital && place == 2) places[1]=3;
  else if(!strncmp(word,"ui",2) && place == 2) places[1]=1;
  else if(!strncmp(word,"hu+",3)) places[1]=2;
  for(i=0;i<2;i++)
    for(j=0;j<2 && (!j || places[j]);j++) {
      strcpy(tries[count],word);
      cinsert(breaths[i],tries[count++]+places[j]);
    }
  return(count);
}

static int
same_but_breath(const char *one, const char *other)
{
  for(;;one++,other++) {
    while(Is_breath(*one)) one++;
    while(Is_breath(*other)) other++;
    if(*one != *other) return(0);
    if(!*one) return(1);
  }
}

/* Whether two searches found the same reading, whatever breathing they had. */
static int
same_reading(gk_analysis *one, gk_analysis *other)
{
  return(!strcmp(lemma_of(one),lemma_of(other)) &&
         eq_forminfo(forminfo_of(one),forminfo_of(other)) &&
         dialect_of(one) == dialect_of(other) &&
         geogregion_of(one) == geogregion_of(other) &&
         stemtype_of(one) == stemtype_of(other) &&
         !memcmp(morphflags_of(one),morphflags_of(other),
                 MORPHFLAG_STORAGE_BYTES) &&
         same_but_breath(workword_of(one),workword_of(other)) &&
         same_but_breath(preverb_of(one),preverb_of(other)) &&
         same_but_breath(aug1_of(one),aug1_of(other)) &&
         same_but_breath(stem_of(one),stem_of(other)) &&
         same_but_breath(suffix_of(one),suffix_of(other)) &&
         same_but_breath(endstring_of(one),endstring_of(other)) &&
         same_but_breath(crasis_of(one),crasis_of(other)));
}

/*
 * Add the readings of one word that another does not have after those of the
 * latter. A reading that both have is that of the search with a breathing,
 * and with that of the lemma: h(gei=to, under h(ge/omai, and not h)gei=to.
 * Returns 0, with an error recorded, when there is no memory for them.
 */
static int
take_analyses(gk_word *word, gk_word *other)
{
  const int kept=totanal_of(word);
  const int added=totanal_of(other);
  int count=kept;
  int i;
  int j;
  gk_analysis *all;

  if(!added) return(1);
  all=realloc(analysis_of(word),(size_t)(kept+added)*sizeof *all);
  if(!all) {
    morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_NO_MEMORY);
    return(0);
  }
  analysis_of(word)=all;
  anal_capacity_of(word)=kept+added;
  for(i=0;i<added;i++) {
    for(j=0;j<kept && !same_reading(all+j,analysis_of(other)+i);j++) ;
    if(j == kept) all[count++]=analysis_of(other)[i];
    else {
      const int found=first_breath(rawword_of(all+j));

      if(!found || (found != first_breath(lemma_of(all+j)) &&
                    first_breath(rawword_of(analysis_of(other)+i)) ==
                    first_breath(lemma_of(all+j))))
        all[j]=analysis_of(other)[i];
    }
  }
  set_totanal(word,count);
  return(1);
}

/*
 * With IGNORE_ACCENTS, a Greek word that is not found is searched again with
 * each breathing. One in a vowel that has no breathing is so even when it is
 * found, and has the readings of all these searches: en is a form of ei)mi/
 * before it is e)n, and *ellas a form of e)llo/s before it is *(ella/s.
 */
gk_word *
morpheus_check_word(char *string, PrntFlags prntflags)
{
  if(!string) {
    morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_INTERNAL);
    return(NULL);
  }
  gk_word *word=check_word_once(string,prntflags);
  gk_word *next;
  char bare[MAXWORDSIZE];
  char tries[MAX_BREATH_TRIES][MAXWORDSIZE];
  int count;
  int all;
  int i;

  if(!word || cur_lang() == LATIN || !(prntflags & IGNORE_ACCENTS) ||
     (totanal_of(word) && first_breath(string)))
    return(word);

  Xstrncpy(bare,string,sizeof bare);
  /* The place of the breathing is looked for in the first letters. */
  stripmarks(bare);
  stripbreath(bare);
  if(is_blank(bare) || strlen(bare)+1 >= sizeof bare) return(word);
  all=cur_lang() == GREEK && Is_vowel(bare[bare[0] == '*']);
  count=breath_tries(bare,tries);
  for(i=0;i<count && (all || !totanal_of(word));i++) {
    next=check_word_once(tries[i],prntflags);
    if(!next || !totanal_of(word) || !take_analyses(word,next)) {
      FreeGkword(word);
      word=next;
      if(!word) return(NULL);
    } else
      FreeGkword(next);
  }
  if(all) SortAnals(analysis_of(word),totanal_of(word));
  return(word);
}

int checkstring(char *string, PrntFlags prntflags, FILE *fout)
{
  if(!string) {
    morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_INTERNAL);
    return(0);
  }
  gk_word *Gkword=morpheus_check_word(string,prntflags);
  int nanals;
  if(!Gkword) return(0);
  if(prntflags & LEMCOUNT) {
    int nlems=cntlems(Gkword);
    FreeGkword(Gkword);
    return(nlems);
  }
  nanals=totanal_of(Gkword);
  if(prntflags && nanals > 0) PrntAnalyses(Gkword,prntflags,fout);
  FreeGkword(Gkword);
  return(nanals);
}

int cntlems(gk_word *Gkword )
{
	int i;
	int cnt = 0;
	gk_analysis * Anal;
	char prevlem[BUFSIZ];

	if (!Gkword) {
		morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_INTERNAL);
		return(0);
	}

	prevlem[0] = 0;
	
	for(i=0;i<totanal_of(Gkword);i++) {
		Anal = analysis_of(Gkword)+i;
		if( strchr(lemma_of(Anal),'-') ) continue;
		if( strcmp(prevlem,lemma_of(Anal))) {
			cnt++;
		}
		Xstrcpy(prevlem,lemma_of(Anal));
	}
	return(cnt);
}

int is_article(gk_word * Gkword)
{
	int i;
	gk_analysis * curanal;

	if (!Gkword) {
		morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_INTERNAL);
		return(0);
	}
	curanal = analysis_of(Gkword);

	for(i=0;i<totanal_of(Gkword);i++) {
		if( !strcmp("article", NameOfStemtype(stemtype_of(curanal+i))))
			return(1);
	}
	return(0);
}

void end_phrase(gk_word * checkw,gk_word * Gkword)
{
}
void checkstring1(gk_word *Gkword)
{

	if( workword_of(Gkword)[0] == '\'' && cur_lang() == LATIN ) {
		/* An opening quotation mark: Greek aphaeresis put e) here. */
		char unquoted[MAXWORDSIZE];

		Xstrncpy(unquoted,workword_of(Gkword)+1,MAXWORDSIZE);
		set_workword(Gkword,unquoted);
		checkstring2(Gkword);
	} else if( workword_of(Gkword)[0] == '\'' ) { /* check for prodelision */
		char savework[MAXWORDSIZE];
		int n = 0;
		
		Xstrncpy(savework,workword_of(Gkword),MAXWORDSIZE);
		if (!set_prefixed_workword(Gkword,"e)",savework+1)) return;
		n = checkstring2(Gkword);

/*
 * grc 12/16/89
 * kludged so that it would get "e)/qanon" from "'qa/non"
 */
		if( ! n /* && ! hasaccent(savework) */) {
			char tmp[MAXWORDSIZE];
			
			Xstrcpy(tmp,savework);
			if( hasaccent(tmp) ) stripacc(tmp);
			if (!set_prefixed_workword(Gkword,"e)/",tmp+1)) return;
			n = checkstring2(Gkword);
			
		}
		
		if (!set_prefixed_workword(Gkword,"a)",savework+1)) return;
		n = checkstring2(Gkword);

		if( ! n && ! hasaccent(savework) ) {
			if (!set_prefixed_workword(Gkword,"a)/",savework+1)) return;
			n = checkstring2(Gkword);
			
		}
		
		
	} else
		checkstring2(Gkword);
}

/*
 * Look for a crasis, then, for a capitalized word, for the same in lowercase
 * (*ka)gw/, at the head of a sentence).
 */
static int check_crasis_in_any_case(gk_word *Gkword)
{
	char saveword[MAXWORDSIZE];
	int rval = checkcrasis(Gkword);

	if( rval || totanal_of(Gkword) || cur_lang() != GREEK ||
	    *workword_of(Gkword) != BETA_UCASE_MARKER ||
	    (prntflags_of(Gkword)&STRICT_CASE) ) return(rval);

	Xstrncpy(saveword,workword_of(Gkword),MAXWORDSIZE);
	beta_tolower(workword_of(Gkword));
	rval = checkcrasis(Gkword);
	set_workword(Gkword,saveword);
	return(rval);
}

/*
 * Whether a quick search has its answer, a noun or another word that is no
 * verb, and leaves out the verbs of the same spelling. A capitalized word is
 * also a lowercase one: a name, *lu=sos, does not hide the verb, lu=se.
 */
static int quick_search_is_over(gk_word *Gkword)
{
	const int both_cases = rawword_of(Gkword)[0] == BETA_UCASE_MARKER &&
		! (prntflags_of(Gkword) & STRICT_CASE);
	int over = 0;
	int i;

	if( ! get_quickflag() ) return(0);
	for(i=0;i<totanal_of(Gkword);i++) {
		gk_analysis *found = analysis_of(Gkword)+i;

		if( stemtype_of(found) & PPARTMASK ) return(0);
		if( ! both_cases || workword_of(found)[0] != BETA_UCASE_MARKER )
			over = 1;
	}
	return(over);
}

int checkstring2(gk_word *Gkword)
{
	int rval;
	Dialect d;
/*
printf("raw [%s] work [%s]\n", rawword_of(Gkword) , workword_of(Gkword) );
*/
	rval = checkstring3(Gkword);

	if( ! rval && ! totanal_of(Gkword) ) {
		rval=check_crasis_in_any_case(Gkword);
	}

/*
printf("rval %d raw [%s] work [%s]\n", rval , rawword_of(Gkword) , workword_of(Gkword) );
*/

	if( cur_lang() == LATIN )  return(totanal_of(Gkword));

	/*
	 * What follows looks for verbs without augment. A quick search leaves
	 * the verbs out once it has found another word, see checkword().
	 */
	if( quick_search_is_over(Gkword) )
		return(totanal_of(Gkword));

	if( (d=AndDialect(dialect_of(Gkword),(Dialect)(HOMERIC|IONIC))) >= 0 ||
		! (dialect_of(Gkword) & PROSE) ) {
		Dialect olddial = dialect_of(Gkword);
		gk_string m, m2;

		/*d = dialect_of(Gkword);*/
		set_morphflags(&m, morphflags_of(Gkword));
		set_morphflags(&m2, morphflags_of(Gkword));

		add_morphflag(morphflags_of(Gkword),UNAUGMENTED);
		add_morphflag(morphflags_of(stem_gstr_of(Gkword)),UNAUGMENTED);
		if( ! (dialect_of(Gkword) & (IONIC| PROSE ) )) 
			add_dialect(Gkword,(IONIC|EPIC));
/* grc 7/27/95
 * a)mei/beto in Hdt gets labelled as poetic (!).
			add_morphflag(morphflags_of(Gkword),POETIC);
*/
/*
		if( d >= 0 ) {
			set_dialect(stem_gstr_of(Gkword),d);
			set_dialect(Gkword,d);
		}
*/
		set_dialect(Gkword,(dialect_of(Gkword)|IONIC|EPIC));
		rval = checkstring3(Gkword);
		if( ! rval && ! totanal_of(Gkword) ) {
			rval=check_crasis_in_any_case(Gkword);
		}
		set_dialect(Gkword,olddial);
		set_gwmorphflags(Gkword,morphflags_of(&m));
		set_morphflags(stem_gstr_of(Gkword),morphflags_of(&m2));
/*
 * grc 8/4/95
 * ah! but how do we deal now with unaugmented poetic forms that are in 
 * doric? by setting the dialect for EPIC|IONIC, we weed out Doric/Aeolic
 * endings.
 *
 * for now, let's see if we came up empty and then run the sucker again if
 * we did.
 */
		if(cur_lang() != LATIN && !rval && ( ! (dialect_of(Gkword) & (IONIC| PROSE ) ))) { 
			add_morphflag(morphflags_of(Gkword),POETIC);

			add_morphflag(morphflags_of(Gkword),UNAUGMENTED);
			add_morphflag(morphflags_of(stem_gstr_of(Gkword)),UNAUGMENTED);
			rval = checkstring3(Gkword);
			if( ! rval && ! totanal_of(Gkword) ) {
				rval=check_crasis_in_any_case(Gkword);
			}
			set_dialect(Gkword,olddial);
			set_gwmorphflags(Gkword,morphflags_of(&m));
			set_morphflags(stem_gstr_of(Gkword),morphflags_of(&m2));
		}

	}

	return(totanal_of(Gkword));
}

#define Has_apostr(S) (*(S+Xstrlen(S)-1) == '\'')

/* 
   DAS 3 Dec 2001
   These enclitic suffixes should really only work with 
   certain word classes.
   I just can't seem to stop the analyses from showing up.
*/

typedef struct {
  char enclitic[MAXWORDSIZE];
  Stemtype stemtype;
} enclitic_word;

static const enclitic_word GreekSuff[] = {
  "per", NOUNSTEM|ADJSTEM,
  "", 0				/* sentinel */
};

static const enclitic_word LatinSuff[] = {
  "que", 0,
  "cumque", 0,
  "cunque", 0,
  "ne", 0,
  "ve", 0,
  "ue", 0,
  "libet", 0,
  "vis", 0, /* quantusvis */
  "piam", 0, /* quempiam */
  "dem", 0,
  "dum", 0,
  "met", PRONOUN|PERS_PRON,
  "", 0				/* sentinel */
};

/* these should only work with verbs, excluding participles */
static const enclitic_word ItalianSuff[] = {
  "glie", PPARTMASK,
  "gli", PPARTMASK,		/* needs to be before "li" */
  "mi", PPARTMASK,
  "me", PPARTMASK,
  "ci", PPARTMASK,
  "ce", PPARTMASK,
  "ti", PPARTMASK,
  "te", PPARTMASK,
  "vi", PPARTMASK,
  "ve", PPARTMASK,
  "lo", PPARTMASK,
  "li", PPARTMASK,
  "la", PPARTMASK,
  "le", PPARTMASK,
  "loro", PPARTMASK,
  "ne", PPARTMASK,
  "si", PPARTMASK,
  "se", PPARTMASK,
  "", 0				/* sentintel */
};


/*
 * Whether two analyses are the same once u and v are spelled alike.
 */
static int same_but_for_v(gk_analysis *left, gk_analysis *right)
{
  gk_analysis first = *left;
  gk_analysis second = *right;

  morpheus_latin_v_to_u(workword_of(&first));
  morpheus_latin_v_to_u(workword_of(&second));
  morpheus_latin_v_to_u(endstring_of(&first));
  morpheus_latin_v_to_u(endstring_of(&second));
  return(equiv_anal(&first,&second));
}

/*
 * Give a capitalized Latin word all the analyses that it has in another
 * spelling, in lowercase or as a proper noun, with its preverbs in u, its i's
 * for j's, and its enclitics.
 *
 * These last resorts may find something in a spelling that is not the right
 * one. Unless anything is set, they only run on a word that has an analysis
 * without them. Returns whether the spelling has one.
 */
static int check_latin_spelling(gk_word *Gkword, const char *spelling, int anything)
{
  const int before = totanal_of(Gkword);

  set_workword(Gkword,spelling);
  if( !anything ) {
    if( checkstring4(Gkword) <= 0 ) return(0);
    set_totanal(Gkword,before);
    set_workword(Gkword,spelling);
  }
  check_spellings(Gkword,0,0,1);
  return(totanal_of(Gkword) > before);
}

/* Give a spelling its analyses in lowercase or, failing that, with a capital. */
static void check_latin_word_or_name(gk_word *Gkword, const char *spelling,
                                     const char *written)
{
  char proper[MAXWORDSIZE];

  if( check_latin_spelling(Gkword,spelling,0) ) return;
  Xstrncpy(proper,spelling,MAXWORDSIZE);
  proper[0] = (char)toupper((unsigned char)proper[0]);
  if( strcmp(proper,written) )
    check_latin_spelling(Gkword,proper,0);
}

/* Drop the analyses from before on that only repeat one found earlier. */
static void drop_repeated_spellings(gk_word *Gkword, int first, int before)
{
  int i, j, kept;

  for( i = kept = before; i < totanal_of(Gkword); i++ ) {
    for( j = first; j < before; j++ )
      if( same_but_for_v(analysis_of(Gkword)+i,analysis_of(Gkword)+j) )
	break;
    if( j < before ) continue;
    if( kept != i ) analysis_of(Gkword)[kept] = analysis_of(Gkword)[i];
    kept++;
  }
  set_totanal(Gkword,kept);
}

/*
 * The spellings where each v is a consonant or a vowel whatever the others
 * are: SVAVIS is suavis, EVACVATVR evacuatur. morpheus_latin_spell_v() has
 * one rule for them all. Returns whether one has an analysis as it stands.
 */
static int check_latin_mixed_v(gk_word *Gkword, const char *written)
{
  char spelling[MAXWORDSIZE];
  const int first = totanal_of(Gkword);
  unsigned vowels;
  size_t free_v;
  int possible;

  free_v = morpheus_latin_mix_v(spelling,written,sizeof spelling,0,&possible);
  if( ! free_v || free_v > MORPHEUS_LATIN_FREE_V_LIMIT ) return(0);

  for( vowels = 0; vowels < 1u << free_v; vowels++ ) {
    const int before = totanal_of(Gkword);

    morpheus_latin_mix_v(spelling,written,sizeof spelling,vowels,&possible);
    if( !possible ) continue;
    check_latin_word_or_name(Gkword,spelling,written);
    drop_repeated_spellings(Gkword,first,before);
  }
  return(totanal_of(Gkword) > first);
}

static int check_latin_capital_v(gk_word *, const char *);

/*
 * A word in capitals with an enclitic: what the word has without it, in all
 * its spellings. VOLVITQVE is volvit and voluit, as VOLVIT is. And a word
 * with v for every u, Tenvisqve.
 */
static int check_latin_before_enclitic(gk_word *Gkword, const char *written)
{
  static const char *const enclitics[] = { "QVE", "QUE", "NE", "VE", "qve" };
  char bare[MAXWORDSIZE];
  size_t i;

  for( i = 0; i < sizeof enclitics/sizeof enclitics[0]; i++ ) {
    if( !cmpend(written,enclitics[i],bare) ) continue;
    if( isupper((unsigned char)enclitics[i][0]) &&
	!morpheus_latin_all_capitals(bare) ) continue;
    if( check_latin_capital_v(Gkword,bare) > 0 ||
	check_latin_mixed_v(Gkword,bare) ) return(1);
  }
  return(0);
}

/*
 * The last attempt on a capitalized Latin word: the spellings that mix v and
 * u, the word without an enclitic, then its lowercase spellings with every
 * means, up to the first that has an analysis (Conuersio, VIRTUSQUE).
 */
static int check_latin_last_resort(gk_word *Gkword, const char *written)
{
  char spelling[MAXWORDSIZE];
  char previous[MAXWORDSIZE] = "";
  int n, found = check_latin_mixed_v(Gkword,written);

  if( !found ) found = check_latin_before_enclitic(Gkword,written);

  for( n = 0; n < MORPHEUS_LATIN_V_SPELLINGS && !found; n++ ) {
    morpheus_latin_spell_v(spelling,written,sizeof spelling,n);
    if( !strcmp(spelling,previous) ) continue;
    Xstrncpy(previous,spelling,MAXWORDSIZE);
    found = check_latin_spelling(Gkword,spelling,1);
  }
  set_workword(Gkword,written);
  return(found);
}

/*
 * Analyze a capitalized Latin word that holds a v.
 *
 * The stem library writes the consonant with a v, but a capital V may also
 * stand for the vowel (Vbi, ABEQVITO). The spellings to try, in order, are
 * those of morpheus_latin_spell_v(): first as a consonant where it can be
 * one, last as the vowel Morpheus always took it for. Each is looked up in
 * lowercase, then with a capital, as a proper noun.
 *
 * - Where a small letter is left, the first spelling that has an analysis
 *   ends the search. The caller tries the vowel itself, after this returns 0.
 * - In a word all in capitals every V is ambiguous (VOLVIT is both volvit
 *   and voluit): all the spellings are tried. The analyses that only repeat
 *   one of an earlier spelling are dropped.
 *
 * Returns the number of analyses added. The workword is left as written.
 */
static int check_latin_capital_v(gk_word *Gkword, const char *written)
{
  char spellings[MORPHEUS_LATIN_V_SPELLINGS][MAXWORDSIZE];
  const int capitals = morpheus_latin_all_capitals(written);
  const int tried = capitals ? MORPHEUS_LATIN_V_SPELLINGS
                             : MORPHEUS_LATIN_V_VOWEL;
  const int first = totanal_of(Gkword);
  int n, i, before;

  for( n = 0; n < tried; n++ ) {
    char *spelling = spellings[n];

    /*
     * Nothing so far: each V on its own then, for VIDVA to be vidua. The
     * vowel alone is no new reading: leave it to the caller.
     */
    if( n == MORPHEUS_LATIN_V_VOWEL && totanal_of(Gkword) == first ) {
      check_latin_mixed_v(Gkword,written);
      break;
    }

    morpheus_latin_spell_v(spelling,written,MAXWORDSIZE,n);
    /* a spelling already read would only find its own analyses again */
    for( i = 0; i < n; i++ )
      if( !strcmp(spelling,spellings[i]) ) break;
    if( i < n ) continue;

    before = totanal_of(Gkword);
    check_latin_word_or_name(Gkword,spelling,written);
    if( !capitals && totanal_of(Gkword) > before ) break;

    drop_repeated_spellings(Gkword,first,before);
  }
  set_workword(Gkword,written);
  return(totanal_of(Gkword)-first);
}

int checkstring3(gk_word *Gkword)
{
  return(check_spellings(Gkword,0,0,0));
}

/*
 * The work of checkstring3(), which calls itself on other spellings of the
 * word. A Latin i may be read as a j. Each set of positions is tried once:
 * a retry goes on from first_j, after the last i it changed, and no further
 * than MORPHEUS_LATIN_J_LIMIT of them. Without that, a word made of i's kept
 * the analyzer busy for hours (#142).
 *
 * The other retries multiply too: a final n is read as s and as nothing, an
 * enclitic is taken off, a u is read as a v, and each result starts over. No
 * more than MORPHEUS_SPELLING_LIMIT spellings of a word are tried in all; what
 * they found stands.
 *
 * nested is set on these calls. Only the first one ends with the lowercase
 * spelling of a capitalized word.
 */
static int check_spellings(gk_word *Gkword, int first_j, int changed, int nested)
{
  char saveword[MAXWORDSIZE];
  char workword[MAXWORDSIZE];
  char * string = workword_of(Gkword);
  int rval = 0;
  int workval = 0;
  gk_analysis *oldanal, *newanal;
  int totanal, acount;
  int idx;

  const enclitic_word *EnclitArr;

  if( morpheus_runtime_context_current()->analysis_spellings_tried++ >=
      MORPHEUS_SPELLING_LIMIT )
    return(0);

  switch (cur_lang()) {
    
  case LATIN:
    EnclitArr = LatinSuff;
    break;
    
  case ITALIAN:
    EnclitArr = ItalianSuff;
    break;
    
  default:
    EnclitArr = GreekSuff;
  }

  Xstrncpy(saveword,workword_of(Gkword),(int)sizeof saveword);
  /*
    if( (rval=checkstring4(Gkword)) > 0 && (prntflags_of(Gkword)&STRICT_CASE) ) 
    return(rval);
  */
  rval=checkstring4(Gkword);


  if(  (isupper((unsigned char)*string) || *string == BETA_UCASE_MARKER) && !(prntflags_of(Gkword)&STRICT_CASE) ) {
    /*
     * check to see if we failed because we 
     * have a word that is upper case
     * because it stands at the beginning of a sentence
     * or paragraph.
     *
     * In Perseus, the only upper case words should be proper nouns -- so you want to
     * be able to set STRICT_CASE
     * grc -- 8/14/93
     */
    if( cur_lang() == LATIN && strpbrk(saveword,"vV") ) {
      if( (rval=check_latin_capital_v(Gkword,saveword)) > 0 )
	return(rval);
    }
    if( cur_lang() == LATIN || cur_lang() == ITALIAN ) {
      *string = (char)tolower((unsigned char)*string);
      /*
       * 12/18/97 grc
       * Vbi --> ubi
       * Vt --> ut
       * Vtinam --> utinam etc.
       */

      if(*string == 'v' && isalpha((unsigned char)*(string+1)) /* &&
	* 
	 * 07/12/2006 grc
	 * loosen this up for "vacuus/uacuus"
	 *
	 ! strchr("aeiou",*(string+1))*/ ) {
	*string = 'u';
      }
    } else
      beta_tolower(string);

    if( cur_lang() == LATIN ) {
      Xstrncpy(workword,string,(int)sizeof workword);
      if( check_latin_spelling(Gkword,workword,0) ) {
	set_workword(Gkword,saveword);
	return(totanal_of(Gkword));
      }
    } else if( (rval=checkstring4(Gkword)) > 0 ) {
      set_workword(Gkword,saveword);
      return(rval);
    }

/* If it's all capitals, try all lowercase, then try all except the first letter lowercase */
    if (cur_lang() != GREEK)
    {
	for (idx = 0;  string[idx] != 0;  idx ++)
	{
	    string[idx] = (char)tolower((unsigned char)string[idx]);
	    if (string[idx] == 'v' && strchr("aeiou", string[idx+1]) == 0)
	      string[idx] = 'u';
	}
	if( cur_lang() == LATIN ) {
	  Xstrncpy(workword,string,(int)sizeof workword);
	  if( check_latin_spelling(Gkword,workword,0) ) {
	    set_workword(Gkword,saveword);
	    return(totanal_of(Gkword));
	  }
	  set_workword(Gkword,workword);
	} else if ((rval = checkstring4(Gkword)) > 0 )
	{
	  set_workword(Gkword,saveword);
	  return(rval);
        }
	*string = (char)toupper((unsigned char)*string);
	if( cur_lang() == LATIN ) {
	  /* IUS is Ius, the proper noun, and jus: go on as for Ius */
	  Xstrncpy(workword,string,(int)sizeof workword);
	  if( strcmp(workword,saveword) &&
	      check_latin_spelling(Gkword,workword,0) ) {
	    set_workword(Gkword,saveword);
	    return(totanal_of(Gkword));
	  }
	  /* what the word has as written does not end the search */
	  rval = 0;
	} else if ((rval = checkstring4(Gkword)) > 0 )
	{
	  set_workword(Gkword,saveword);
	  return(rval);
        }
    }
    Xstrncpy(string,saveword,MAXWORDSIZE);
  }

  /* checkapostr() tries the i's as j's itself: not again on each such retry */
  if( !changed && Has_apostr(workword_of(Gkword)) ) {
    if( (rval+=checkapostr(Gkword))) {
      set_workword(Gkword,saveword);
      return(rval);
    }
  }
	 
  /*
   * try strippping a "per" off of it, as in "oi(=o/sper"
   *
   * grc 7/10/89 -- commented this out. this really belongs in the dictionary
   * rather than in the parser
   *
   * grc 7/15/89 -- put it back in for now.  i am not at all sure anymore that this
   * doesn't belong in the parser.  
   */
  /*
   * grc 12/24/90
   * have added o(/sper to the dictionary and will use the dictionary for any other
   * problems that come up
   *
   * grc 5/9/92
   * have put this back in yet again -- there are just too many damn words that have
   * per attached to them for now.
   */

  while ( !totanal_of(Gkword) && (*EnclitArr->enclitic != '\0') ) {
    if ( cmpend(workword_of(Gkword), EnclitArr->enclitic, workword) ) {
      set_workword(Gkword, workword);
      rval += check_spellings(Gkword,first_j,changed,1);

      /* If we need to check for application to a valid stemtype, */
      /* shift the analysis array down. */
      if (EnclitArr->stemtype) {
	oldanal = analysis_of(Gkword);
	totanal = 0;

	newanal = oldanal;

	for (acount = 0; acount < totanal_of(Gkword); acount++, oldanal++) {
	  if ( (stemtype_of(oldanal)) & EnclitArr->stemtype ) {
	    *newanal++ = *oldanal;
	    totanal++;
	  }
	}

	set_totanal(Gkword, totanal);
      }

      if ( rval ) {
	set_workword(Gkword, saveword);
	return rval;
      }
	set_workword(Gkword, saveword);
    }
    EnclitArr++;
  }

  /*
   * 12/8/97 
   */

/* Latin prodelision:  this may be too simplistic */
  if (cur_lang() == LATIN)
  {
    if (cmpend(workword_of(Gkword),"ast",workword) ||
       cmpend(workword_of(Gkword),"est",workword) ||
       cmpend(workword_of(Gkword),"umst",workword) ||
       cmpend(workword_of(Gkword),"amst",workword) ||
       cmpend(workword_of(Gkword),"emst",workword) ||
       cmpend(workword_of(Gkword),"omst",workword))
    {
      Xstrcpy(workword,workword_of(Gkword));
      workword[strlen(workword)-2] = 0;
      set_workword(Gkword,workword);
      rval = check_spellings(Gkword,first_j,changed,1);
      if (rval)
      {
        set_workword(Gkword,saveword);
        return(rval);
      }
    }

/* ...us + est written as ...ust */
    if (cmpend(workword_of(Gkword), "ust", workword))
    {
      Xstrcpy(workword, workword_of(Gkword)); 
      workword[strlen(workword) - 1] = 0;
      set_workword(Gkword,workword);
      rval = check_spellings(Gkword,first_j,changed,1);
      if (rval)
      {
        set_workword(Gkword,saveword);
        return(rval);
      }
    }

/* ...ist could be from either i+est (usual) or is+est (3rd decl genitives esp),
   and ...ost could be from os+est (old nominative) or o+st */
    if (cmpend(workword_of(Gkword), "ist", workword) ||
	cmpend(workword_of(Gkword), "ost", workword))
    {
      Xstrcpy(workword, workword_of(Gkword));
      workword[strlen(workword) - 1] = 0;	/* try -is first */
      set_workword(Gkword,workword);
      workval = check_spellings(Gkword,first_j,changed,1);
      if (workval)
      {
	rval += workval;
      }
      workword[strlen(workword) - 1] = 0;	/* now try -i */
      set_workword(Gkword,workword);
      workval = check_spellings(Gkword,first_j,changed,1);
      if (workval)
      {
	rval += workval;
      }
      if (rval)
      {
        set_workword(Gkword, saveword);
	return(rval);
      }
    }

/* now as for final n, this could be tacked on or could be hiding an s,
   but not if there is an analysis that includes that n  */
    if (! totanal_of(Gkword))
    {
      if (cmpend(workword_of(Gkword), "n", workword))
      {
        Xstrcpy(workword, workword_of(Gkword));
        workword[strlen(workword) - 1] = 's';	/* ...s-ne -> ...n */
        set_workword(Gkword, workword);
        workval = check_spellings(Gkword,first_j,changed,1);
        if (workval)
        {
	  rval += workval;
        }
        workword[strlen(workword) - 1] = 0;	/* ...Vne -> ...Vn */
        set_workword(Gkword,workword);
        workval = check_spellings(Gkword,first_j,changed,1);
        if (workval)
        {
	  rval += workval;
        }
        if (rval)
        {
          set_workword(Gkword, saveword);
	  return(rval);
        }
      }
    }
  }


/* why is this still here?  not obvious */
/*
  if( cur_lang() == LATIN && cmpend(workword_of(Gkword),"ne",workword)) {
    set_workword(Gkword,workword);
    rval = check_spellings(Gkword,first_j,changed,1);
    if( rval ) {
      set_workword(Gkword,saveword);
      return(rval);
    }
  }
*/


  /* grc 8/26/93
   * am going to try to add o(/de at last to clean this up
   if( cmpend(workword_of(Gkword),"de",workword)) {
   set_workword(Gkword,workword);
   rval = check_spellings(Gkword,first_j,changed,1);
   if( rval ) {
   set_workword(Gkword,saveword);
   return(rval);
   }
   }
  */
  /*
   * grc 12/24/90
   * have likewise added o(/sge and o(/ste
 
   if( cmpend(workword_of(Gkword),"ge",workword)) {
   set_workword(Gkword,workword);
   rval = check_spellings(Gkword,first_j,changed,1);
   if( rval ) {
   set_workword(Gkword,saveword);
   return(rval);
   }
   }

   if( cmpend(workword_of(Gkword),"te",workword)) {
   set_workword(Gkword,workword);
   rval = check_spellings(Gkword,first_j,changed,1);
   if( rval ) {
   set_workword(Gkword,saveword);
   return(rval);
   }
   }
  */

  /*
   * uenio and venio
   *
   * grc 12/12/97
   *
   */
  if( cur_lang() == LATIN ) {
    char * a = workword;
    Xstrcpy(workword,saveword);
    if( u2v(workword) ) {
      set_workword(Gkword,workword);
      rval = check_spellings(Gkword,first_j,changed,1);
      if( rval ) {
	set_workword(Gkword,saveword);
	return(rval);
      }
    }
    Xstrcpy(workword,saveword);
    /* u2v() leaves the u of ceruical, and that of uua. */
    if( !nested && !totanal_of(Gkword) &&
	morpheus_latin_inner_u_to_v(workword) ) {
      set_workword(Gkword,workword);
      rval = check_spellings(Gkword,first_j,changed,1);
      if( rval ) {
	set_workword(Gkword,saveword);
	return(rval);
      }
    }
    Xstrcpy(workword,saveword);
  }
  /* If we're out of ideas in Italian, turn all u's to v's. */
  else if ( (cur_lang() == ITALIAN) && !totanal_of(Gkword)) {
    char *a;

    Xstrcpy(workword,saveword);

    for (a = workword, acount = 0; *a != '\0'; a++) {
      if (*a == 'U') {
	*a = 'V';
	acount++;
      }
      else if (*a == 'u') {
	*a = 'v';
	acount++;
      }
    }

    if (acount) {
      set_workword(Gkword,workword);
      rval += check_spellings(Gkword,first_j,changed,1);
      if( rval ) {
	set_workword(Gkword,saveword);
	return(rval);
      }      
    }

    Xstrcpy(workword,saveword);
  }

  /*
   * Lewis and Short stores "jubeo" rather than "iubeo".
   *
   * grc 1/28/97
   *
   * grc 2/7/97
   *
   * also, deal with sub-iectus --> sub-jectus, i.e., 'i'-'j' in middle of word

   */
  if( cur_lang() == LATIN ) {
    char * a = workword;
    Xstrcpy(workword,saveword);

    if( *a == 'I' && changed < MORPHEUS_LATIN_J_LIMIT ) {
      *a = 'J';
      set_workword(Gkword,workword);
      rval = check_spellings(Gkword,first_j,changed+1,1);
      if( rval ) {
	set_workword(Gkword,saveword);
	return(rval);
      }
      *a = 'I';
    }

    while(*a && a-workword < first_j) a++;
    while(*a && changed < MORPHEUS_LATIN_J_LIMIT) {
      /*
       * don't look for "cupjo"
       */
      if( morpheus_latin_can_retry_j(a) ) {
	*a = 'j';

	set_workword(Gkword,workword);
	rval = check_spellings(Gkword,(int)(a-workword)+1,changed+1,1);
	if( rval ) {
	  set_workword(Gkword,saveword);
	  return(rval);
	}
	else
	{
	  *a = 'i';
	}
      }
      a++;
    }
  }

/* Latin exsT as alternate spelling for exT, T an unvoiced stop;
   our dictionary has the exsT forms, so if we find one without,
   try putting in an 's' */
  if (cur_lang() == LATIN)
  {
    /* The word itself, not the last spelling tried, whose i may be a j. */
    if (strncmp(saveword, "ex", 2) == 0)
    {
      Xstrcpy(workword, saveword);
      if (morpheus_latin_expand_ex(workword,sizeof workword,
                                   !totanal_of(Gkword)))
      {
	  set_workword(Gkword, workword);
	  rval = check_spellings(Gkword,first_j,changed,1);
	  if (rval)
	  {
	    set_workword(Gkword, saveword);
	    return(rval);
	  }
      }
    }
  }

  set_workword(Gkword,saveword);
  if( cur_lang() == LATIN && !nested && !totanal_of(Gkword) &&
      !(prntflags_of(Gkword)&STRICT_CASE) &&
      strpbrk(saveword,"ABCDEFGHIJKLMNOPQRSTUVWXYZ") )
    rval = check_latin_last_resort(Gkword,saveword);
  return(rval);
}

static int checkstring4(gk_word *Gkword)
{
	char saveword[MAXWORDSIZE];
	char wordnoacc[MAXWORDSIZE];
	char workword[MAXWORDSIZE];
	register char * a;
	char * string = workword_of(Gkword);
	int rval = 0; 

	rval=checkword(Gkword);

	if( rval > 0 ) {
		return(rval);
	}
	
	Xstrncpy(workword,string,MAXWORDSIZE);
	Xstrncpy(saveword,workword,MAXWORDSIZE);
	Xstrncpy(wordnoacc,workword,MAXWORDSIZE);
	stripacc(wordnoacc);

/* A handful of Greek orthographic variations */
	if (cur_lang() == GREEK)
	{
	
/*
 * look for "cun" instead of "sun"
 *
 * grc 6/26/89
 *
 * make this handle only nominals.  such a test is a blunt instrument:
 * it caused me to get a)pocu/rw as a form of a)po-su/rw.
 *
 * only use this in the case of nominals (in which preverbs have not been 
 * consistently coded in middle liddell). let the preverb routines handle this for
 * verbs.
 */
	  if( has_cun(workword) ) {
		Xstrncpy(string,workword,MAXWORDSIZE);
/*
		rval=checkstring4(Gkword);
*/
		rval+=checkindecl(Gkword);
		rval+=checknom(Gkword);
		Xstrncpy(string,saveword,MAXWORDSIZE);
		if( rval > 0 )
			return(rval);
	  }
	  Xstrncpy(workword,saveword,MAXWORDSIZE);

/*
 * look for "tt" and change it to "ss"
 */
	  if( has_tt(workword) ) {
		Xstrncpy(string,workword,MAXWORDSIZE);
		rval=checkstring4(Gkword);
		Xstrncpy(string,saveword,MAXWORDSIZE);
		if( rval > 0 )
			return(rval);
	  }
	  Xstrncpy(workword,saveword,MAXWORDSIZE);
	

/*
 * ok, try zapping a possible "nu" movable
 */
/*
 * grc 2/22/87
 * put this in greek.h at some point
 */
 /*
  * grc 10/3/87
  * this function removed to the ending tables. the ending generator has to be
  * smart enough to know which endings could take nu movables. we should not make the
  * search here (otherwise we have to do a post check to make sure that we don't
  * accept forms such as "pe/mpeten".
  */
/*
#define Is_sigmatic(X) (X =='s' || X == 'y' || X == 'c' )
	  a = wordnoacc;
	  while( *a ) a++; a--;
	  if( a - wordnoacc > 2 ) {
		if( ( *a == 'n' ) &&
		   ( (*(a-1) == 'i' && Is_sigmatic( *(a-2))) ||
		     (*(a-1) == 'e' )))   {
			workword[ Xstrlen(workword) - 1] = 0;
			Xstrncpy(string,workword,MAXWORDSIZE);
			rval=checkstring4(Gkword);
			Xstrncpy(string,saveword,MAXWORDSIZE);
			if( rval > 0 )
				return(rval);
		}
	  }
*/

	}

	return(0);
}

int has_cun(char *s)
{
	while(*s) {
		if( *s == 'c' && *(s+1) == 'u' ) {
			*s = 's';
			return(1);
		}
		s++;
	}
	return(0);
}


int checkapostr(gk_word *Gkword)
{
	char saveword[MAXWORDSIZE];
	gk_string TmpGstr;
	int rval = 0;
	int curval = 0;
	char * p;
	int	num_sylls = 0;
	
	Xstrncpy(saveword,workword_of(Gkword),MAXWORDSIZE );
	p = workword_of(Gkword);
	while(*p) p++; p--;
	if(  *p != '\'' ) return(0);
	if( p>workword_of(Gkword) && (*(p-1) == 'q' || *(p-1) == 'x' || *(p-1) == 'f' ) ) {
	/*
	 * note that this should set a flag that indicates that the
	 * next word in the input stream *must* begin with a rough
	 * breathing.
	 */
	 	if( *(p-1) == 'q' ) {
			*(p-1) = 't';
		/*
		 * 9/7/89
		 *
		 * neoxa/raxq' comes from neoxa/rakta
		 */
		 	if(*(p-2) == 'x' ) *(p-2) = 'k';
		} else if( *(p-1) == 'x' )
			*(p-1) = 'k';
		else
			*(p-1) = 'p';
		rval += checkapostr(Gkword);
/*
		if( rval ) return(rval);
 */
		/* make sure that you don't miss forms such as "o)/rniq'" */
		Xstrncpy(workword_of(Gkword),saveword,MAXWORDSIZE);
	}

/* Monosyllables don't drop their last vowel unless it's epsilon (Smyth 70).  
   Note, though, that the apparent number of syllables will be one less than 
   it should be, if there really is a vowel missing.  For example, a)ll' will 
   appear to be one syllable -- it's an elided disyllable.  But d' will appear 
   to have no syllables at all -- it is therefore an elided monosyllable and
   must be de.  */
/*
 * try an 'a'
 */
	num_sylls = nsylls(workword_of(Gkword));
	if (num_sylls >= 1)
	{
 		add_apostrvowel(workword_of(Gkword),p,"a");
		curval = checkstring3(Gkword);
		set_workword(Gkword,saveword);
		rval += curval;
	}

/*
 * try an 'i'
 */

	if (num_sylls >= 1)
	{
 		add_apostrvowel(workword_of(Gkword),p,"i");
		curval = checkstring3(Gkword);
		set_workword(Gkword,saveword);
		rval += curval;
	}

/*
 * try an 'o'
 */
	if (num_sylls >= 1)
	{
 		add_apostrvowel(workword_of(Gkword),p,"o");
		curval = checkstring3(Gkword);
		set_workword(Gkword,saveword);
		rval += curval;
	}

/*
 * try an 'e' -- even if it's a monosyllable
 */
 	add_apostrvowel(workword_of(Gkword),p,"e");
	curval = checkstring3(Gkword);
	set_workword(Gkword,saveword);
	rval += curval;

/*
 * try an 'ai'
 * grc 7/11/89 -- to analyze gene/sq', which appears in pindar
 *
 */
	if (num_sylls >= 1)
	{
 		add_apostrvowel(workword_of(Gkword),p,"ai");
 		set_morphflags(&TmpGstr,morphflags_of(Gkword));
 		add_morphflag(morphflags_of(Gkword),POETIC);
		curval = checkstring3(Gkword);
		set_workword(Gkword,saveword);
		rval += curval;
 		set_gwmorphflags(Gkword,morphflags_of(&TmpGstr));
	}
 	
 	if( ! rval ) {
 		int syllno = 0;
 		int accnum = 0;
 		
 		set_workword(Gkword,saveword);
 		checkaccent(workword_of(Gkword),&syllno,&accnum);
 		if( syllno == ULTIMA && accnum != C_ERR ) {
 			stripacc(workword_of(Gkword));
 			rval = checkapostr(Gkword);
 		}
 		Xstrncpy(workword_of(Gkword),saveword,MAXWORDSIZE);
 	}
	return(rval);
}

static void add_apostrvowel(char *word, char *end, char *vow)
{
	char candidate[MAXWORDSIZE];
/*
 * if it has no accents (like a)ll' from a)lla/) stick one on
 */
	Xstrncpy(end,vow,MAXWORDSIZE);
	if (!Xstrncpy(candidate,word,sizeof candidate)) {
		morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_INTERNAL);
		return;
	}
	if( naccents(word) == 0 ) {
		if (!morpheus_runtime_string_append(
		    candidate,"/",sizeof candidate)) return;
	}

	if( *end == 'u' || * end == 'i' || *end == 'a' )
		if (!morpheus_runtime_string_append(
		    candidate,"^",sizeof candidate)) return;
	Xstrncpy(word,candidate,MAXWORDSIZE);

}

static int
set_prefixed_workword(gk_word *word, const char *prefix, const char *suffix)
{
	char candidate[MAXWORDSIZE];

	if (!Xstrncpy(candidate,prefix,sizeof candidate) ||
	    !morpheus_runtime_string_append(candidate,suffix,sizeof candidate)) {
		morpheus_runtime_error_record(MORPHEUS_RUNTIME_ERROR_INTERNAL);
		return(0);
	}
	set_workword(word,candidate);
	return(1);
}

int has_tt(char *s)
{
	while(*s) {
		if( *s == 't' && *(s+1) == 't' ) {
			*s = *(s+1) = 's';
			return(1);
		}
		s++;
	}
	return(0);
}

void setepic(void)
{

AddWantDialect((Dialect )( EPIC));	
}	

void setatticprose(void)
{
SetWantDialect((Dialect )( ATTIC|PROSE));	
}


void SetWantDialect(Dialect dial)
{
	morpheus_runtime_context *context = morpheus_runtime_context_current();

	context->analysis_wanted_dialects = dial;
	context->analysis_wanted_dialects_initialized = 1;
}

void AddWantDialect(Dialect dial)
{
	SetWantDialect(GetWantDialect() | dial);
}

void ZapWantDialect(Dialect dial)
{
	SetWantDialect(GetWantDialect() & (~dial));
}

Dialect
GetWantDialect(void)
{
	morpheus_runtime_context *context = morpheus_runtime_context_current();

	if (!context->analysis_wanted_dialects_initialized)
		return(ALL_DIAL);
	return(context->analysis_wanted_dialects);
}

int updateDialect(Dialect dial)
{
	Dialect curdial;
	
	curdial = GetWantDialect();
	if( dial == 0 ) {
		SetWantDialect(dial);
		return(0);
	} else if( dial & curdial ) {
		ZapWantDialect(dial);
		return(-1);
	} else {
		AddWantDialect(dial);
		return(1);
	}
}

#define LatVow(X) (strchr("aeiouAEIOU",X))

int u2v(char *s) {
	int nchanges = 0;
	char half1[BUFSIZ], *t;

	/* The first letter is copied before the end is looked for. */
	if( ! *s ) return(0);
	half1[0] = 0;
	t = half1;
	
	if( (*s == 'U' || *s =='u' ) && LatVow(*(s+1)) ) {
		if(*s=='U') *s='V';	
		if(*s=='u') *s='v';	
		nchanges++;
	}
	*t++ = *s++;
	*t = 0;
	
	while(*s) {

		if(LatVow(*(s-1))&&LatVow(*(s+1))&&*s=='u') {
			*s = 'v';
			nchanges++;
		}
		
		if( is_rawpreverb(half1) && *s == 'u' && LatVow(*(s+1)) ) {
			*s = 'v';
			nchanges++;
		}

		if( *s=='u' && chckend(s+1) && LatVow(*(s+1)) ) {
			*s = 'v';
			nchanges++;
		}

		*t++ = *s++;
		*t = 0;
	}

	return(nchanges);
}
