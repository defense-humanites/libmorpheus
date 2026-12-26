// SPDX-License-Identifier: AGPL-3.0-or-later

#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

#include <morpheus/morpheus.h>

#ifndef MORPHEUS_TEST_STEMLIB
#error MORPHEUS_TEST_STEMLIB is required
#endif

static size_t
analysis_count(morpheus_context *context, const char *word,
               morpheus_options options)
{
  morpheus_result *result = NULL;
  size_t count;

  assert(morpheus_analyze(context,(const uint8_t *)word,strlen(word),
                          options,&result) == MORPHEUS_OK);
  count=morpheus_result_count(result);
  morpheus_result_free(result);
  return(count);
}

/* Analyses of `word` whose lemma is `lemma` and whose voice is `voice`
 * (any voice when `voice` is MORPHEUS_VOICE_NONE). */
static size_t
lemma_voice_count(morpheus_context *context, const char *word,
                  morpheus_options options, const char *lemma,
                  morpheus_voice voice)
{
  morpheus_result *result = NULL;
  morpheus_analysis analysis;
  size_t count;
  size_t matches=0;
  size_t i;

  assert(morpheus_analyze(context,(const uint8_t *)word,strlen(word),
                          options,&result) == MORPHEUS_OK);
  count=morpheus_result_count(result);
  for(i=0;i<count;i++) {
    assert(morpheus_result_copy(result,i,&analysis,sizeof analysis) ==
           MORPHEUS_OK);
    if(strcmp(analysis.lemma,lemma) == 0 &&
       (voice == MORPHEUS_VOICE_NONE || analysis.voice == voice)) matches++;
  }
  morpheus_result_free(result);
  return(matches);
}

static size_t
lemma_count(morpheus_context *context, const char *word,
            morpheus_options options, const char *lemma)
{
  morpheus_result *result = NULL;
  morpheus_analysis analysis;
  size_t found = 0;
  size_t i;

  assert(morpheus_analyze(context,(const uint8_t *)word,strlen(word),options,
                          &result) == MORPHEUS_OK);
  for(i=0;i<morpheus_result_count(result);i++) {
    assert(morpheus_result_get(result,i,&analysis) == MORPHEUS_OK);
    found+=!strcmp(analysis.lemma,lemma);
  }
  morpheus_result_free(result);
  return found;
}

static size_t
part_of_speech_count(morpheus_context *context, const char *word,
                     morpheus_options options,
                     morpheus_part_of_speech part_of_speech)
{
  morpheus_result *result = NULL;
  morpheus_analysis analysis;
  size_t count;
  size_t matches=0;
  size_t i;

  assert(morpheus_analyze(context,(const uint8_t *)word,strlen(word),
                          options,&result) == MORPHEUS_OK);
  count=morpheus_result_count(result);
  for(i=0;i<count;i++) {
    assert(morpheus_result_copy(result,i,&analysis,sizeof analysis) ==
           MORPHEUS_OK);
    if(analysis.part_of_speech == part_of_speech) matches++;
  }
  morpheus_result_free(result);
  return(matches);
}

/* Analyses of `word` for `lemma` that no dialect restricts; then those that
 * carry `flag`. */
static size_t
unrestricted_count(morpheus_context *context, const char *word,
                   const char *lemma)
{
  morpheus_result *result = NULL;
  morpheus_analysis analysis;
  size_t matches=0;
  size_t i;

  assert(morpheus_analyze(context,(const uint8_t *)word,strlen(word),
                          0,&result) == MORPHEUS_OK);
  for(i=0;i<morpheus_result_count(result);i++) {
    assert(morpheus_result_copy(result,i,&analysis,sizeof analysis) ==
           MORPHEUS_OK);
    if(!strcmp(analysis.lemma,lemma) && !analysis.dialect) matches++;
  }
  morpheus_result_free(result);
  return(matches);
}

/* Analyses of `word` for `lemma` with exactly these dialects, marked late or
 * poetic, or not. */
static size_t
usage_count(morpheus_context *context, const char *word, const char *lemma,
            morpheus_dialect dialect, int marked)
{
  static const unsigned int marks[] = {
    MORPHEUS_MORPH_FLAG_LATE, MORPHEUS_MORPH_FLAG_POETIC
  };
  morpheus_result *result = NULL;
  morpheus_analysis analysis;
  size_t matches=0;
  size_t i;

  assert(morpheus_analyze(context,(const uint8_t *)word,strlen(word),
                          0,&result) == MORPHEUS_OK);
  for(i=0;i<morpheus_result_count(result);i++) {
    int has_mark=0;
    size_t k;

    assert(morpheus_result_copy(result,i,&analysis,sizeof analysis) ==
           MORPHEUS_OK);
    for(k=0;k<sizeof marks / sizeof marks[0];k++)
      if(analysis.morph_flags[marks[k]/8] & (1u << (marks[k]%8))) has_mark=1;
    if(!strcmp(analysis.lemma,lemma) && analysis.dialect == dialect &&
       has_mark == marked) matches++;
  }
  morpheus_result_free(result);
  return(matches);
}

static size_t
flag_count(morpheus_context *context, const char *word,
           morpheus_options options, const char *lemma, unsigned int flag)
{
  morpheus_result *result = NULL;
  morpheus_analysis analysis;
  size_t matches=0;
  size_t i;

  assert(morpheus_analyze(context,(const uint8_t *)word,strlen(word),
                          options,&result) == MORPHEUS_OK);
  for(i=0;i<morpheus_result_count(result);i++) {
    assert(morpheus_result_copy(result,i,&analysis,sizeof analysis) ==
           MORPHEUS_OK);
    if(!strcmp(analysis.lemma,lemma) &&
       (analysis.morph_flags[flag/8] & (1u << (flag%8)))) matches++;
  }
  morpheus_result_free(result);
  return(matches);
}

/*
 * The longest words a request may hold. The engine spells them longer still,
 * which used to overrun its buffers or to end in an internal error.
 */
static void
check_long_words(morpheus_context *context, const char *const *seeds)
{
  static const morpheus_options options[] = {
    0, MORPHEUS_OPTION_STRICT_CASE, MORPHEUS_OPTION_IGNORE_ACCENTS
  };
  char word[60];
  size_t length;
  size_t seed;
  size_t i;

  for(;*seeds;seeds++)
    for(length=55;length<sizeof word;length++) {
      seed=strlen(*seeds);
      /* the seed ends the word, after as many b's as it takes: a's would be
       * so many preverbs, which the engine refuses for another reason */
      memset(word,'b',sizeof word);
      memcpy(word+length-seed,*seeds,seed);
      if(**seeds == '\'') word[0]='\'';
      word[length]=0;
      for(i=0;i<sizeof options/sizeof options[0];i++)
        analysis_count(context,word,options[i]);
    }
}

int
main(void)
{
  morpheus_config config = {
    MORPHEUS_ABI_VERSION,
    sizeof config,
    MORPHEUS_TEST_STEMLIB,
    MORPHEUS_LANGUAGE_GREEK
  };
  morpheus_context *context = NULL;
  const morpheus_options strict=MORPHEUS_OPTION_STRICT_CASE;

  assert(morpheus_open(&config,&context) == MORPHEUS_OK);
  assert(analysis_count(context,"bi/ou",strict) == 4);
  assert(analysis_count(context,"bi/ou",
                        strict|MORPHEUS_OPTION_IGNORE_ACCENTS) == 8);
  assert(analysis_count(context,"tou=",strict) == 3);
  assert(analysis_count(context,"anqrwpos",
                        strict|MORPHEUS_OPTION_IGNORE_ACCENTS) > 0);
  assert(analysis_count(context,"a)nalow",
                        MORPHEUS_OPTION_IGNORE_ACCENTS) > 0);
  assert(analysis_count(context,"a(napinw",
                        MORPHEUS_OPTION_IGNORE_ACCENTS) > 0);
  /* Compounds that had no reading, or a wrong one (issues #296, #305). */
  {
    static const struct { const char *word, *lemma; } words[] = {
      { "sugkaqupokri/nw", "su/n-kaqupokri/nomai" },
      { "a)ntikaqupoba/llw", "a)nti/,kata/-u(poba/llw" },
      { "a)mbh/seo", "a)nabai/nw" }, { "a)nh/usen", "a)nau/w" },
      { "e)phu/thse", "e)paute/w" }, { "e)phu+/thse", "e)paute/w" }
    };
    size_t i;

    for(i=0;i<sizeof words/sizeof words[0];i++)
      assert(lemma_count(context,words[i].word,0,words[i].lemma) > 0);
    /* Prose has no such apocope. */
    assert(lemma_count(context,"a)mbh/seo",MORPHEUS_OPTION_DIALECT_PROSE,
                       "a)nabai/nw") == 0);
    /* kata- cannot give way to the preverb of another entry. */
    assert(lemma_count(context,"proskakta/menai",0,"pro/s-ktei/nw") == 0);
  }
  /* Flags that depended on the way that led to the reading (issue #297). */
  assert(flag_count(context,"a)=gon",0,"a)/gw",
                    MORPHEUS_MORPH_FLAG_HAS_AUGMENT) > 0);
  assert(flag_count(context,"a)/pesti",0,"a)/peimi1",
                    MORPHEUS_MORPH_FLAG_UNASPIRATED_PREVERB) == 0);
  assert(lemma_count(context,"a)/pesti",0,"a)/peimi1") > 0);
  assert(flag_count(context,"a)pei=men",0,"a)fi/hmi",
                    MORPHEUS_MORPH_FLAG_UNASPIRATED_PREVERB) > 0);
  assert(flag_count(context,"katupe/rkeitai",0,"kata/-u(pe/rkeimai",
                    MORPHEUS_MORPH_FLAG_UNASPIRATED_PREVERB) > 0);
  assert(flag_count(context,"katupe/reisi",0,"kata/,u(pe/r-ei)=mi",
                    MORPHEUS_MORPH_FLAG_UNASPIRATED_PREVERB) > 0);
  assert(flag_count(context,"ka/tqane",0,"kataqnh/skw",
                    MORPHEUS_MORPH_FLAG_POETIC) > 0);
  assert(flag_count(context,"ka/tqesan",MORPHEUS_OPTION_DIALECT_HOMERIC,
                    "katati/qhmi",MORPHEUS_MORPH_FLAG_POETIC) == 0);
  /* A word in a vowel without its breathing has the readings of both (issue
   * #298), even when it is found as it is. */
  {
    static const struct { const char *word; const char *lemma; } names[] = {
      { "*aqhnai", "*)aqh=nai" }, { "*odusseus", "*)odusseu/s" },
      { "*ellas", "*(ella/s" }, { "*ellas", "e)llo/s" },
      { "*rodos", "*(ro/dos" }, { "uiou", "ui(o/s" }, { "uikon", "u(iko/s" },
      /* The breathing of a diphthong is on its second vowel. */
      { "*aiantos", "*ai)/as" }, { "*eurwphs", "*eu)rw/ph" },
      { "*uiou", "ui(o/s" }, { "*oi", "o(" },
      { "*aidou", "*(/aidhs" }, { "rhtwr", "r(h/twr" },
      { "en", "e)n" }, { "en", "ei)mi/" }, { "ws", "w(s" }, { "oi", "o(" },
      { "hu+te", "h)u/te" }
    };
    size_t i;

    for(i=0;i<sizeof names/sizeof names[0];i++)
      assert(lemma_voice_count(context,names[i].word,
                               MORPHEUS_OPTION_IGNORE_ACCENTS,names[i].lemma,
                               MORPHEUS_VOICE_NONE) > 0);
    /* What the search finds with and without a breathing is given once. */
    assert(analysis_count(context,"estin",MORPHEUS_OPTION_IGNORE_ACCENTS) == 1);
    /* With the breathing of its lemma, when both find it. */
    {
      morpheus_result *result=NULL;
      morpheus_analysis analysis;
      size_t count;

      assert(morpheus_analyze(context,(const uint8_t *)"hgeito",6,
                              MORPHEUS_OPTION_IGNORE_ACCENTS,&result) ==
             MORPHEUS_OK);
      count=morpheus_result_count(result);
      assert(count);
      while(count--) {
        analysis.struct_size=sizeof analysis;
        assert(morpheus_result_get(result,count,&analysis) == MORPHEUS_OK);
        assert(strcmp(analysis.lemma,"h(ge/omai") ||
               !strcmp(analysis.raw,"h(geito"));
      }
      morpheus_result_free(result);
    }
    /* With its breathing, a name has the readings of that one alone. */
    assert(lemma_voice_count(context,"*)ellas",MORPHEUS_OPTION_IGNORE_ACCENTS,
                             "*(ella/s",MORPHEUS_VOICE_NONE) == 0);
    assert(analysis_count(context,"*ellas",0) == 0);
  }
  assert(part_of_speech_count(context,"du/o",strict,
                              MORPHEUS_PART_OF_SPEECH_NUMERAL) == 1);
  assert(part_of_speech_count(context,"tou=",strict,
                              MORPHEUS_PART_OF_SPEECH_ARTICLE) == 1);
  assert(part_of_speech_count(context,"tou=",strict,
                              MORPHEUS_PART_OF_SPEECH_PRONOUN) == 1);
  assert(part_of_speech_count(context,"tou=",strict,
                              MORPHEUS_PART_OF_SPEECH_UNKNOWN) == 1);
  assert(part_of_speech_count(context,"tw\\",strict,
                              MORPHEUS_PART_OF_SPEECH_ADVERB) >= 1);
  assert(part_of_speech_count(context,"a)n",
                              strict|MORPHEUS_OPTION_IGNORE_ACCENTS,
                              MORPHEUS_PART_OF_SPEECH_PARTICLE) >= 1);
  assert(part_of_speech_count(context,"a)n",
                              strict|MORPHEUS_OPTION_IGNORE_ACCENTS,
                              MORPHEUS_PART_OF_SPEECH_CONJUNCTION) >= 1);
  assert(part_of_speech_count(context,"a)n",
                              strict|MORPHEUS_OPTION_IGNORE_ACCENTS,
                              MORPHEUS_PART_OF_SPEECH_PREPOSITION) >= 1);
  {
    static const char *const seeds[] = { "a", "'", "lu", "ex'", "*a", NULL };
    check_long_words(context,seeds);
  }
  /* A form both ordinary and dialectal is ordinary (issue #153). */
  assert(unrestricted_count(context,"o(rw=ntes","o(ra/w") == 1);
  assert(unrestricted_count(context,"h(me/rai","h(me/ra") == 1);
  /* One that is only late or poetic is not: it is given beside the form of a
   * dialect. The Alpheios fixtures have one found the other way round. */
  assert(usage_count(context,"ginw/skei","gignw/skw",
                     MORPHEUS_DIALECT_IONIC,0) == 2);
  assert(usage_count(context,"ginw/skei","gignw/skw",0,1) == 2);
  assert(usage_count(context,"xruse/ois","xru/seos",
                     MORPHEUS_DIALECT_EPIC,0) == 1);
  assert(usage_count(context,"xruse/ois","xru/seos",0,1) == 1);
  /* Nor does it mark the ordinary form that is found after it. */
  assert(usage_count(context,"fu/goimen","feu/gw",0,0) == 1);
  assert(usage_count(context,"fu/goimen","feu/gw",0,1) == 0);
  /* Found last, the ordinary form replaces both. */
  assert(usage_count(context,"o)sta=","o)ste/on",0,0) == 1);
  assert(analysis_count(context,"o)sta=",0) == 1);
  /* Nor does a mark spread from one dialect to another (issue #187). */
  assert(usage_count(context,"xruse/h|","xru/seos",
                     MORPHEUS_DIALECT_EPIC,0) == 1);
  assert(usage_count(context,"xruse/h|","xru/seos",
                     MORPHEUS_DIALECT_IONIC,1) == 1);
  assert(analysis_count(context,"xruse/h|",0) == 2);
  /* With the same mark on both, the dialect does not restrict the form. */
  assert(usage_count(context,"u(lh/enti","u(lh/eis",0,1) == 1);
  assert(analysis_count(context,"u(lh/enti",0) == 1);
  /* An irregular entry leaves no mark on the next readings (issue #154). */
  assert(flag_count(context,"a)/gete",0,"a)/ge",
                    MORPHEUS_MORPH_FLAG_IRREGULAR_FORM) == 1);
  assert(flag_count(context,"a)/gete",0,"a)/gw",
                    MORPHEUS_MORPH_FLAG_IRREGULAR_FORM) == 0);
  assert(flag_count(context,"tou=",MORPHEUS_OPTION_DIALECT_DORIC,"o(",
                    MORPHEUS_MORPH_FLAG_ENCLITIC) == 0);
  /* A mark before a word changes nothing, capital or not. */
  {
    static const struct { const char *plain; const char *marked; } words[] = {
      { "*)axilleu/s", "\"*)axilleu/s" },
      { "*)axilleu/s", "[*)axilleu/s]" },
      { "autos", "\"autos" },
      { "autos", "a[utos]" },
      { "ai+dws", "<ai+dws>" }
    };
    const uint32_t options[] = { 0, MORPHEUS_OPTION_IGNORE_ACCENTS };
    size_t i;
    size_t j;

    for(j=0;j<2;j++) {
      for(i=0;i<sizeof words/sizeof words[0];i++)
        assert(analysis_count(context,words[i].marked,options[j]) ==
               analysis_count(context,words[i].plain,options[j]));
      /* Marks alone are no word, and no error. */
      assert(analysis_count(context,"\"",options[j]) == 0);
    }
    assert(analysis_count(context,"*)axilleu/s",0) > 0);
    assert(analysis_count(context,"autos",MORPHEUS_OPTION_IGNORE_ACCENTS) > 0);
    /* Not ai)dw/s: the diaeresis parts the two vowels. */
    assert(lemma_voice_count(context,"\"ai+dws",MORPHEUS_OPTION_IGNORE_ACCENTS,
                             "a)idh/s",MORPHEUS_VOICE_NONE) > 0);
  }
  /* A crasis at the head of a sentence (issue #155). */
  assert(analysis_count(context,"*ka)gw/",0) ==
         analysis_count(context,"ka)gw/",0));
  assert(lemma_voice_count(context,"*ka)gw/",0,"e)gw/",
                           MORPHEUS_VOICE_NONE) == 1);
  assert(lemma_voice_count(context,"*(anh/r",0,"a)nh/r",
                           MORPHEUS_VOICE_NONE) == 1);
  assert(analysis_count(context,"*ka)gw/",strict) == 0);
  /* In Beta Code, ? is the dot below an uncertain letter (issue #161). */
  assert(analysis_count(context,"lo/?gos",0) == 1);
  /* A preverb of which nothing is left without its accents. */
  assert(analysis_count(context,"/k",0) == 0);
  morpheus_close(context);

  config.language=MORPHEUS_LANGUAGE_LATIN;
  assert(morpheus_open(&config,&context) == MORPHEUS_OK);
  assert(analysis_count(context,"est",strict) == 2);
  /*
   * Fourth-principal-part stems (class pp4, named "pp_su" in the Latin
   * stemtypes.table) must resolve on every platform: the WebAssembly build
   * once dropped every one of them (issue #37). amatus is only the perfect
   * passive participle; rosarum is both the participle of rodo and the
   * noun; the deponent ingredior keeps its deponent participle distinct
   * from a passive one, which an all-ones stem type used to hide.
   */
  assert(analysis_count(context,"amatus",strict) == 1);
  assert(lemma_voice_count(context,"amatus",strict,"amo",
                           MORPHEUS_VOICE_PASSIVE) == 1);
  assert(analysis_count(context,"rosarum",strict) == 2);
  assert(lemma_voice_count(context,"rosarum",strict,"rodo",
                           MORPHEUS_VOICE_NONE) == 1);
  assert(lemma_voice_count(context,"rosarum",strict,"rosa",
                           MORPHEUS_VOICE_NONE) == 1);
  assert(lemma_voice_count(context,"ingressus",strict,"ingredior",
                           MORPHEUS_VOICE_DEPONENT) == 1);
  assert(lemma_voice_count(context,"ingressus",strict,"ingredior",
                           MORPHEUS_VOICE_PASSIVE) == 1);
  {
    static const char *const seeds[] = { "a", "'", "que", "est", "V", NULL };
    check_long_words(context,seeds);
  }
  /*
   * Each i may be read as a j: these took hours when every order of every
   * set of them was tried (issue #142).
   */
  {
    static const char *const words[] = {
      "iiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iuiuiuiuiuiuiuiuiuiuiuiuiuiuiu",
      "IUIUIUIUIUIUIUIUIUIUIUIUIUIUIU", "iiiiiiiiiiiiiiiiiiiiiiiiiiiii'"
    };
    size_t i;

    for(i=0;i<sizeof words/sizeof words[0];i++)
      analysis_count(context,words[i],0);
  }
  /* Compounds and spellings that had no reading (issue #295). */
  {
    static const struct { const char *word, *lemma; } words[] = {
      { "comedit", "con-edo#1" }, { "comesse", "con-edo#1" },
      { "cones", "consum" }, { "reinuenit", "re-invenio" },
      { "ceruical", "cervical" }, { "Ceruicalque", "cervical" },
      { "CERUICAL", "cervical" }, { "UUAE", "uva" },
      { "centumuiros", "centumviri" }, { "uua", "uva" },
      { "exculptionibus", "exsculptio" }, { "expatiatur", "exspatior" },
      { "expatiatur", "expatior" }, { "exultate", "exsulto" },
      { "'rosa", "rosa" }
    };
    size_t i;

    for(i=0;i<sizeof words/sizeof words[0];i++)
      assert(lemma_count(context,words[i].word,0,words[i].lemma) > 0);
    /* es is of sum, and exit of exeo alone. */
    assert(lemma_count(context,"comes",0,"consum") == 0);
    assert(lemma_count(context,"exit",0,"exeo") ==
           analysis_count(context,"exit",0));
    /* Greek aphaeresis is not Latin: 'clamavit is clamavit. */
    assert(analysis_count(context,"'clamavit",0) ==
           analysis_count(context,"clamavit",0));
    assert(analysis_count(context,"nosse",strict) > 0);
    assert(analysis_count(context,"NOSSE",strict) == 0);
    assert(analysis_count(context,"NOSSE",0) > 0);
  }
  /*
   * A capital V is first read as a consonant before a vowel, which it never
   * was (issue #130), then as the vowel it stands for elsewhere.
   */
  {
    static const struct { const char *word, *lemma; } capitals[] = {
      { "Verbum", "verbum" }, { "Vir", "vir" }, { "VIRTUS", "virtus" },
      { "DIVUS", "divus" }, { "Virumque", "vir" },
      { "Vbi", "ubi" }, { "Vtinam", "utinam" }, { "Vrbs", "urbs" },
      { "VRBS", "urbs" }, { "VIRTVS", "virtus" }, { "CORNV", "cornu" },
      { "ABEQVITO", "ab-equito" }, { "VERGILIUS", "Vergilius" },
      { "SERVVS", "servus#1" }, { "VVLT", "volo#1" }, { "VVA", "uva" },
      { "VERSVVM", "versus#3" }, { "Uir", "vir" },
      /* In capitals, both readings: volvit and voluit, calvius and Calvius. */
      { "VOLVIT", "volvo" }, { "VOLVIT", "volo#1" },
      { "CALVIUS", "calvus#1" }, { "CALVIUS", "Calvius" },
      /* Issue #143: what only the lowercase word used to find. */
      { "Iniuria", "injuria" }, { "INIURIA", "injuria" },
      { "INIVRIA", "injuria" }, { "Conuersio", "conversio" },
      { "CONUERSIO", "conversio" }, { "Aduersus", "adversus" },
      { "Inuenitur", "invenio" }, { "SERUUS", "servus#1" },
      { "VIRTUSQUE", "virtus" }, { "QVAMVIS", "quamvis" },
      /* Issue #156: one V is a consonant and another a vowel. */
      { "QVAMDIV", "quamdiu" }, { "EQVITATV", "equitatus#1" },
      { "QVERCV", "quercus" }, { "CIRCVITV", "circuitus#2" },
      { "EVACVATVR", "evacuo" }, { "EVANVIT", "evanesco" },
      { "EVANVITQVE", "evanesco" }, { "VOMVIT", "vomo" },
      { "SVAVIS", "suavis" }, { "INDIVIDVA", "individuus" },
      { "VIDVA", "vidua" }, { "INVALVIT", "invalesco" },
      { "VOLVITQVE", "volvo" }, { "VOLVITQVE", "volo#1" },
      { "TENVISQVE", "tenuis" }, { "TENVISNE", "tenuis" },
      { "Tenvisqve", "tenuis" }, { "ROMAQVE", "Roma" },
      /* Issue #200: a contracted perfect with -QVE. */
      { "NOSSETQVE", "nosco" }, { "COGNORAMQVE", "cognosco" },
      { "COGNOROQVE", "cognosco" }, { "COGNOSSEMQVE", "cognosco" },
      /* In capitals, the proper noun does not hide the common word. */
      { "IAM", "jam" }, { "IAM", "Ia" }, { "IUS", "jus" },
      { "IVS", "jus" }, { "IUS", "Ius" }, { "CAUA", "cavus" },
      { "Niniue", "Ninive" }
    };
    size_t i;

    for(i=0;i<sizeof capitals/sizeof capitals[0];i++)
      assert(lemma_voice_count(context,capitals[i].word,0,capitals[i].lemma,
                               MORPHEUS_VOICE_NONE) >= 1);
  }
  /* A question mark ends a word as a full stop does (issue #161). */
  {
    static const char *const marked[] = {
      "nostra", "nostra?", "nostra.", "nostra?!", "\"nostra?\""
    };
    size_t i;

    for(i=0;i<sizeof marked/sizeof marked[0];i++)
      assert(analysis_count(context,marked[i],0) == 3);
    assert(analysis_count(context,"Verbum?",0) ==
           analysis_count(context,"Verbum",0));
    assert(analysis_count(context,"?",0) == 0);
  }
  /* No analysis comes twice, under v and under u. */
  assert(analysis_count(context,"VACUUS",0) ==
         analysis_count(context,"vacuus",0));
  assert(analysis_count(context,"Vacuus",0) ==
         analysis_count(context,"vacuus",0));
  /* With one capital, all that the lowercase word has, and no more. */
  assert(analysis_count(context,"Volui",0) ==
         analysis_count(context,"volui",0));
  assert(analysis_count(context,"Inuenitur",0) ==
         analysis_count(context,"inuenitur",0));
  assert(analysis_count(context,"Iniuria",strict) == 0);
  assert(analysis_count(context,"Verbum",strict) == 0);
  morpheus_close(context);
  return(0);
}
