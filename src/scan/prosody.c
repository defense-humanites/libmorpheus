// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Antoine Boquet

#include "prosody.h"

#include <string.h>

#define LONG_SIGNS (PROSODY_CIRCUMFLEX|PROSODY_SUBSCRIPT)
#define ACCENTS (PROSODY_ACUTE|PROSODY_GRAVE|PROSODY_CIRCUMFLEX)

/*
 * Costs that depend on the language and on the kind of verse. docs/scansion.md
 * says where they come from.
 */
typedef struct {
  int stop_liquid_heavy;       /* pa-tris or pat-ris, inside a word */
  int stop_liquid_light;
  int voiced_liquid_heavy;     /* a(-gno/s or a(g-no/s */
  int voiced_liquid_light;
  int next_stop_liquid_heavy;  /* the same, at the beginning of the next word */
  int next_stop_liquid_light;
  int next_voiced_liquid_heavy;
  int next_voiced_liquid_light;
  int next_cluster_light;      /* a short vowel before two consonants there */
  int glide_light;             /* the j of major held for one */
  int lengthen_inner;          /* a short vowel in a heavy open syllable */
  int lengthen_final;          /* the same at the end of a word */
  int lengthen_sonant;         /* before l m n s */
  int lengthen_rho;            /* before r */
  int lengthen_closed;         /* -os before a vowel */
  int shorten_inner;           /* a long vowel in a light syllable */
  int shorten_diphthong;       /* toiou=tos */
  int shorten_before_vowel;    /* h(/rwos */
  int shorten_final;
  int hiatus_short;            /* a short vowel left before a vowel */
  int hiatus_long_diphthong;   /* a final diphthong kept long there */
  int hiatus_long_vowel;       /* a final long vowel kept long there */
  int correption_diphthong;    /* the same, shortened */
  int correption_vowel;
  int elision;                 /* Latin: the vowel is lost */
  int elision_monosyllable;
  int elision_interjection;
  int join;                    /* mh/ a)- in one syllable */
  int join_ou;                 /* mh/ ou), h)\ ei)- */
} habits;

static const habits all_habits[2][PROSODY_STYLE_COUNT]={
  [PROSODY_GREEK]={
    [PROSODY_PLAIN]={
      60,60, 20,200, 60,60, 20,200, 600, 300,
      500,500,400,250,500,
      600,250,400,600,
      60,100,100,60,60,
      PROSODY_NEVER,PROSODY_NEVER,PROSODY_NEVER,PROSODY_NEVER,PROSODY_NEVER},
    [PROSODY_DACTYLIC]={
      15,200, 5,500, 15,170, 5,400, 500, 300,
      350,450,250,200,350,
      600,250,600,600,
      100,250,120,10,50,
      PROSODY_NEVER,PROSODY_NEVER,PROSODY_NEVER,900,130},
    [PROSODY_IAMBIC]={
      200,15, 20,200, 400,5, 100,50, 600, 300,
      700,800,700,150,700,
      700,300,400,700,
      350,350,350,350,350,
      PROSODY_NEVER,PROSODY_NEVER,PROSODY_NEVER,200,100}
  },
  [PROSODY_LATIN]={
    [PROSODY_PLAIN]={
      120,40, 5,500, 500,5, 500,5, 150, 350,
      600,700,700,700,500,
      600,400,500,500,
      550,550,550,700,700,
      5,40,300,PROSODY_NEVER,PROSODY_NEVER},
    [PROSODY_DACTYLIC]={
      120,40, 5,500, 500,5, 500,5, 150, 350,
      600,700,700,700,450,
      600,400,500,500,
      600,500,500,700,650,
      5,40,300,PROSODY_NEVER,PROSODY_NEVER},
    [PROSODY_IAMBIC]={
      200,20, 5,500, 500,5, 500,5, 150, 350,
      600,700,700,700,500,
      600,400,500,500,
      600,500,500,700,700,
      5,40,300,PROSODY_NEVER,PROSODY_NEVER}
  }
};

static int least(int a, int b)
{
  return(a < b ? a : b);
}

static int is_letter(char c)
{
  return(c >= 'a' && c <= 'z');
}

static int is_one_of(char c, const char *set)
{
  return(c && strchr(set,c) != NULL);
}

static char lowered(char c)
{
  return(c >= 'A' && c <= 'Z' ? (char)(c-'A'+'a') : c);
}

static int is_vowel(prosody_language language, char c)
{
  return(is_one_of(c,language == PROSODY_GREEK ? "aehiouw" : "aeiouy"));
}

static uint8_t sign_of(prosody_language language, char c)
{
  switch(c) {
  case '_': return(PROSODY_MACRON);
  case '^': return(PROSODY_BREVE);
  case '+': return(PROSODY_DIAERESIS);
  default: break;
  }
  if(language == PROSODY_GREEK) {
    switch(c) {
    case '/': return(PROSODY_ACUTE);
    case '\\': return(PROSODY_GRAVE);
    case '=': return(PROSODY_CIRCUMFLEX);
    case '|': return(PROSODY_SUBSCRIPT);
    case ')':
    case '(': return(PROSODY_BREATHING);
    default: break;
    }
  }
  return(0);
}

int prosody_next_word(prosody_language language, const char *text,
                      size_t length, size_t *position, prosody_word *word)
{
  size_t at=*position;
  size_t form=0;
  uint8_t before=0;     /* signs of a capital, written before its letter */
  size_t before_at=0;
  int pending=0;

  memset(word,0,sizeof *word);
  while(at < length) {
    const char byte=text[at];
    const char letter=lowered(byte);
    const uint8_t sign=sign_of(language,byte);
    int keep=0;

    if((unsigned char)byte >= 0x7f ||
       ((unsigned char)byte < 0x20 && !is_one_of(byte,"\t\n\v\f\r")))
      return(-1);
    if(is_letter(letter)) {
      const size_t i=word->count;
      if(i+1 >= PROSODY_WORD_LETTERS) return(-2);
      if(!i) word->start=pending ? before_at : at;
      word->letters[i]=letter;
      if(language == PROSODY_LATIN && byte == 'V') word->letters[i]='u';
      word->signs[i]=before;
      word->offsets[i]=pending ? before_at : at;
      word->ends[i]=at+1;
      if(language == PROSODY_LATIN && byte != letter && !i) word->capital=1;
      word->count++;
      before=0;
      pending=0;
      keep=1;
    } else if(language == PROSODY_GREEK && byte == '*') {
      if(!word->count) word->capital=1;
      pending=1;
      before=0;
      before_at=at;
      keep=1;
    } else if(sign && pending) {
      before|=sign;
      keep=1;
    } else if(sign && word->count) {
      word->signs[word->count-1]|=sign;
      word->ends[word->count-1]=at+1;
      keep=1;
    } else if(byte == '\'' && language == PROSODY_GREEK) {
      if(word->count) {
        word->elided=1;
        if(form+1 < sizeof word->form) word->form[form++]='\'';
        at++;
        break;
      }
      word->aphaeresis=1;
    } else if(byte == '-' && word->count &&
              !(at+1 < length && text[at+1] == '-')) {
      /* A hyphen inside a word. */
    } else if(byte >= '0' && byte <= '9' && word->count) {
      /* The variants of a letter in Beta Code: s1, s2. */
      if(!pending) word->ends[word->count-1]=at+1;
    } else if(word->count) {
      break;
    } else {
      /* Between two words. */
      word->aphaeresis=0;
      word->capital=0;
      pending=0;
      before=0;
      form=0;
    }
    if(keep && !(sign & (PROSODY_MACRON|PROSODY_BREVE))) {
      if(form+1 >= sizeof word->form) return(-2);
      word->form[form++]=language == PROSODY_GREEK ? letter : byte;
    }
    at++;
  }
  *position=at;
  if(!word->count) return(0);
  word->end=word->elided ? at : word->ends[word->count-1];
  word->form[form]=0;
  return(1);
}

/* Latin u and v, i and j are one letter each to whoever compares spellings. */
static char common_letter(prosody_language language, char c)
{
  if(language == PROSODY_LATIN) {
    if(c == 'v') return('u');
    if(c == 'j') return('i');
  }
  return(c);
}

static int aspirates(char written, char dictionary)
{
  return((written == 'f' && dictionary == 'p') ||
         (written == 'q' && dictionary == 't') ||
         (written == 'x' && dictionary == 'k'));
}

static size_t spell(const char *form, char *letters, uint8_t *marks,
                    uint8_t *apart)
{
  size_t count=0;
  for(;*form;form++) {
    const char letter=lowered(*form);
    if(is_letter(letter)) {
      if(count == PROSODY_WORD_LETTERS) return(0);
      letters[count]=letter;
      marks[count]=letter == 'j' || letter == 'v' ?
          PROSODY_CONSONANT : PROSODY_UNMARKED;
      apart[count]=0;
      count++;
    } else if(count && *form == '+') {
      apart[count-1]=1;
    } else if(count && *form == '_') {
      marks[count-1]=PROSODY_MARKED_LONG;
    } else if(count && *form == '^' && marks[count-1] != PROSODY_MARKED_LONG) {
      marks[count-1]=PROSODY_MARKED_SHORT;
    }
  }
  return(count);
}

/* A preverb such as Latin sub or Greek e)k, which keeps its consonant in its
 * own syllable before l and r. */
static size_t closing_preverb(const prosody_word *word, const char *preverb)
{
  size_t count=0;
  if(!preverb) return(0);
  for(;*preverb;preverb++) {
    const char letter=lowered(*preverb);
    if(!is_letter(letter)) continue;
    if(count == word->count || word->letters[count] != letter) return(0);
    count++;
  }
  if(count < 2 || !is_one_of(word->letters[count-1],"bdkt")) return(0);
  return(count);
}

/* The data may have serua_ta, from a text without v, under servo: the lemma
 * tells that the u is one. */
static void read_lemma(const prosody_word *word, const char *lemma,
                       size_t common, prosody_reading *reading)
{
  size_t i=0;
  for(;lemma && *lemma;lemma++) {
    const char letter=lowered(*lemma);
    if(!is_letter(letter)) continue;
    if(i == common || common_letter(PROSODY_LATIN,letter) !=
                      common_letter(PROSODY_LATIN,word->letters[i])) return;
    if(letter == 'v' && reading->marks[i] == PROSODY_UNMARKED)
      reading->marks[i]=PROSODY_CONSONANT;
    i++;
  }
}

static int starts(const prosody_word *word, size_t at, const char *text);
static int starts_any(const prosody_word *word, size_t at,
                      const char *const *list);

int prosody_align(prosody_language language, const prosody_word *word,
                  const char *workword, const char *lemma,
                  const char *preverb, int crasis, prosody_reading *reading)
{
  char letters[PROSODY_WORD_LETTERS];
  uint8_t marks[PROSODY_WORD_LETTERS];
  uint8_t apart[PROSODY_WORD_LETTERS];
  const size_t given=spell(workword,letters,marks,apart);
  size_t common=0;
  size_t i;

  memset(reading,0,sizeof *reading);
  if(!given) return(0);
  reading->known=1;
  reading->capital=workword[0] == '*' || workword[0] != lowered(workword[0]);
  while(common < given && common < word->count &&
        common_letter(language,letters[common]) ==
            common_letter(language,word->letters[common])) common++;
  if(common == word->count) {
    if(given != word->count && !word->elided) return(0);
  } else if(word->elided && common+1 == word->count && common < given &&
            aspirates(word->letters[common],letters[common])) {
    /* a)f' stands for a)po/ */
  } else if(crasis) {
    size_t tail=0;
    while(tail < given && tail < word->count &&
          letters[given-1-tail] == word->letters[word->count-1-tail]) tail++;
    if(!tail) return(0);
    for(i=0;i<tail;i++) {
      reading->marks[word->count-1-i]=marks[given-1-i];
      reading->apart[word->count-1-i]=apart[given-1-i];
    }
    for(i=0;i<word->count;i++) {
      if(is_vowel(language,word->letters[i])) {
        reading->marks[i]=PROSODY_CONTRACTED;
        break;
      }
    }
    return(1);
  } else if(common != given || common < 2) {
    return(0);
  }
  /* Otherwise the rest of the word is an enclitic, or a movable n. */
  memcpy(reading->marks,marks,common);
  memcpy(reading->apart,apart,common);
  if(language == PROSODY_LATIN) read_lemma(word,lemma,common,reading);
  /* Ioue is the god, and not Io with -ue. */
  if(language == PROSODY_LATIN &&
     (starts(word,0,"iou") || starts(word,0,"iov")))
    reading->marks[1]=PROSODY_MARKED_SHORT;
  reading->closed_prefix=closing_preverb(word,preverb);
  return(1);
}

static int sounds_consonant(prosody_language language,
                            const prosody_word *word,
                            const prosody_reading *reading, size_t i);

/* Whether an i between two vowels may be a consonant: maior, cuius and huius,
 * but not tenuia. */
static int may_glide(const prosody_word *word, size_t i)
{
  return(i && word->letters[i] == 'i' && i+1 < word->count &&
         is_vowel(PROSODY_LATIN,word->letters[i-1]) &&
         is_vowel(PROSODY_LATIN,word->letters[i+1]) &&
         (word->letters[i-1] != 'u' ||
          (i > 1 && is_one_of(word->letters[i-2],"ch"))));
}

/* Readings that the letters allow and the data do not write. */
static size_t add_glides(const prosody_word *word, prosody_reading *readings,
                         size_t count, size_t room)
{
  static const char *const hardened[]={
    "abiet","ariet","pariet","genua","tenuia","tenuio",NULL
  };
  const size_t given=count;
  size_t i;
  size_t j;
  size_t letter;

  /* An unknown word may have solvere or valuit: the letters do not tell. */
  if(given == 1 && !readings[0].known && room > 1) {
    for(letter=2;letter+1<word->count;letter++) {
      if(word->letters[letter] != 'u' ||
         !is_one_of(word->letters[letter-1],"lr") ||
         !is_vowel(PROSODY_LATIN,word->letters[letter+1])) continue;
      readings[1]=readings[0];
      readings[0].marks[letter]=PROSODY_UNMARKED;
      readings[1].marks[letter]=PROSODY_CONSONANT;
      return(2);
    }
  }
  /* abiete, ariete, genua, tenuia: -bj-, -rj-, -nv- make three syllables of a
   * word that would not enter the verse. */
  if(starts_any(word,0,hardened) && count < room) {
    letter=word->letters[0] == 'p' ? 4 : 3;
    readings[count]=readings[0];
    readings[count].marks[letter-(word->letters[0] == 'a')]=
        PROSODY_CONSONANT;
    readings[count].cost+=300;
    count++;
  }
  /* Gra_ia and Gra_ja are the same word, and the data often have only one. */
  for(i=0;i<given && count<room;i++) {
    prosody_reading other=readings[i];
    int changed=0;
    for(letter=1;letter+1<word->count;letter++) {
      if(!may_glide(word,letter) ||
         other.marks[letter] != PROSODY_UNMARKED ||
         other.marks[letter-1] == PROSODY_CONSONANT) continue;
      other.marks[letter]=PROSODY_CONSONANT;
      changed=1;
    }
    if(!changed) continue;
    for(j=0;j<count;j++)
      if(!memcmp(readings[j].marks,other.marks,sizeof other.marks)) break;
    if(j == count) readings[count++]=other;
  }
  return(count);
}

size_t prosody_compare(prosody_language language, const prosody_word *word,
                       prosody_reading *readings, size_t count, size_t room)
{
  static const char *const endings[]={"uit","uiss","uist","uer","uimus",NULL};
  size_t i;
  size_t j;
  size_t letter;

  for(letter=0;letter<word->count;letter++) {
    int unmarked=0;
    for(i=0;i<count;i++)
      unmarked|=readings[i].marks[letter] == PROSODY_UNMARKED;
    for(i=0;i<count && unmarked;i++)
      readings[i].disputed[letter]=
          readings[i].marks[letter] == PROSODY_MARKED_LONG;
  }
  if(language != PROSODY_LATIN) return(count);
  count=add_glides(word,readings,count,room);
  /* A vowel that another reading makes a consonant is seldom one: the data
   * have uentis beside ventis, and Ia beside iam. After l and r they may be two
   * words, voluit and volvit, and the ending is that of a perfect. */
  for(i=0;i<count;i++) {
    if(!readings[i].known) continue;
    for(letter=0;letter+1<word->count;letter++) {
      const int perfect=letter && word->letters[letter] == 'u' &&
          is_one_of(word->letters[letter-1],"lr") &&
          starts_any(word,letter,endings);
      if(perfect && readings[i].marks[letter] == PROSODY_CONSONANT) {
        readings[i].cost+=40;
        break;
      }
      if(readings[i].marks[letter] != PROSODY_UNMARKED || perfect ||
         sounds_consonant(language,word,readings+i,letter)) continue;
      for(j=0;j<count;j++)
        if(readings[j].marks[letter] == PROSODY_CONSONANT) break;
      if(j == count) continue;
      readings[i].cost+=120;
      break;
    }
  }
  return(count);
}

void prosody_unknown_reading(const prosody_word *word,
                             prosody_reading *reading)
{
  memset(reading,0,sizeof *reading);
  reading->capital=word->capital;
}

static int starts(const prosody_word *word, size_t at, const char *letters)
{
  const size_t length=strlen(letters);
  return(at+length <= word->count && !memcmp(word->letters+at,letters,length));
}

static int is_word(const prosody_word *word, const char *letters)
{
  return(word->count == strlen(letters) && starts(word,0,letters));
}

static int is_any_word(const prosody_word *word, const char *const *list)
{
  for(;*list;list++) if(is_word(word,*list)) return(1);
  return(0);
}

static int starts_any(const prosody_word *word, size_t at,
                      const char *const *list)
{
  for(;*list;list++) if(starts(word,at,*list)) return(1);
  return(0);
}

static int ends(const prosody_word *word, const char *letters)
{
  const size_t length=strlen(letters);
  return(word->count >= length && starts(word,word->count-length,letters));
}

/* Whether the letter sounds as a consonant, in this reading. */
static int sounds_consonant(prosody_language language,
                            const prosody_word *word,
                            const prosody_reading *reading, size_t i)
{
  static const char *const su[]={
    "suad","suasi","suaso","suasu","suav","suau","suet","suesc","suess",
    "suev","sueu","sueb",NULL
  };
  const char letter=word->letters[i];
  const char next=i+1 < word->count ? word->letters[i+1] : 0;
  const char last=i ? word->letters[i-1] : 0;
  const uint8_t mark=reading->marks[i];

  if(!is_vowel(language,letter)) return(1);
  if(language == PROSODY_GREEK) return(0);
  if(mark == PROSODY_CONSONANT) return(is_vowel(language,next));
  if(!i && (starts(word,0,"iupp") || starts(word,0,"iou") ||
             starts(word,0,"iov"))) return(1);
  if(letter == 'u' && is_vowel(language,next)) {
    if(last == 'q') return(1);
    /* Whatever the reading: uenit, nouus; but u-ua, the grape. */
    if(!i) return(next != 'u' || i+2 >= word->count ||
                  !is_vowel(language,word->letters[i+2]));
    if(is_one_of(last,"aeioy") && mark != PROSODY_MARKED_LONG &&
       !sounds_consonant(language,word,reading,i-1)) return(1);
    if(last == 'u' && i == 1) return(1);
    if(mark != PROSODY_MARKED_LONG && last == 'g' && i > 1 &&
       word->letters[i-2] == 'n') return(1);
    if(last == 's' && starts_any(word,i-1,su)) return(1);
  }
  if(mark != PROSODY_SILENT) return(0);
  if(!is_one_of(letter,"iu") || !is_vowel(language,next)) return(0);
  /* An enclitic -ve, or a word that the analyzer does not know. */
  if(reading->known) return(letter == 'u' && i+2 == word->count);
  if(!i) return(next != 'i');
  return(may_glide(word,i) && !sounds_consonant(language,word,reading,i-1));
}

/* Consonants as the ear counts them: Latin h is silent, x z and their Greek
 * equals are two. */
typedef struct {
  char sounds[PROSODY_WORD_LETTERS+8];
  size_t count;
  int units;
} cluster;

static void add_sound(prosody_language language, cluster *sounds, char letter)
{
  if(language == PROSODY_LATIN && letter == 'h') return;
  if(sounds->count == sizeof sounds->sounds) return;
  sounds->sounds[sounds->count++]=letter;
  sounds->units+=is_one_of(letter,language == PROSODY_GREEK ? "zcy" : "xz") ?
      2 : 1;
}

static int is_stop_and_liquid(prosody_language language, const cluster *sounds)
{
  if(sounds->count != 2) return(0);
  /* gm, gn, dm and dn always close the syllable (Smyth 145). */
  if(language == PROSODY_GREEK)
    return(is_one_of(sounds->sounds[0],"ptkbdgfqx") &&
           is_one_of(sounds->sounds[1],
                     is_one_of(sounds->sounds[0],"gd") ? "lr" : "lrmn"));
  return(is_one_of(sounds->sounds[0],"pbtdcgkf") &&
         is_one_of(sounds->sounds[1],"lr"));
}

static int is_voiced_and_liquid(prosody_language language,
                                const cluster *sounds)
{
  return(language == PROSODY_GREEK && is_one_of(sounds->sounds[0],"bgd") &&
         sounds->sounds[1] != 'r');
}

static prosody_closure closure_of(prosody_language language,
                                  const cluster *sounds, int prefix_ends)
{
  if(!sounds->count) return(PROSODY_NO_CONSONANT);
  if(language == PROSODY_LATIN && sounds->count == 1 &&
     is_one_of(sounds->sounds[0],"ij")) return(PROSODY_GLIDE);
  if(sounds->units == 1) return(PROSODY_ONE_CONSONANT);
  if(!prefix_ends && is_stop_and_liquid(language,sounds))
    return(is_voiced_and_liquid(language,sounds) ? PROSODY_VOICED_AND_LIQUID :
                                                   PROSODY_STOP_AND_LIQUID);
  return(PROSODY_CLOSED);
}

static prosody_onset onset_of(prosody_language language, const cluster *sounds)
{
  if(!sounds->count) return(PROSODY_BEFORE_VOWEL);
  if(sounds->units == 1) {
    if(sounds->sounds[0] == 'r') return(PROSODY_BEFORE_RHO);
    if(is_one_of(sounds->sounds[0],"lmnsv")) return(PROSODY_BEFORE_SONANT);
    return(PROSODY_BEFORE_CONSONANT);
  }
  if(is_stop_and_liquid(language,sounds))
    return(is_voiced_and_liquid(language,sounds) ?
           PROSODY_BEFORE_VOICED_AND_LIQUID : PROSODY_BEFORE_STOP_AND_LIQUID);
  if(sounds->sounds[0] == 's') return(PROSODY_BEFORE_S_CLUSTER);
  return(PROSODY_BEFORE_CLUSTER);
}

static void judge(prosody_nucleus *nucleus, prosody_reason reason,
                  int long_cost, int short_cost)
{
  nucleus->reason=(uint8_t)reason;
  nucleus->long_cost=long_cost;
  nucleus->short_cost=short_cost;
}

static int greek_diphthong(const prosody_word *word,
                           const prosody_reading *reading, size_t i)
{
  static const char *const pairs[]={
    "ai","ei","oi","ui","au","eu","ou","hu","wu","hi","wi",NULL
  };
  if(i+1 >= word->count || !starts_any(word,i,pairs)) return(0);
  if(reading->apart[i+1]) return(0);
  /* The iota of *(/aidhs stands beside the capital that would bear it. */
  if(!i && word->capital && word->letters[1] == 'i' &&
     is_one_of(word->letters[0],"ahw") && (word->signs[0] & ACCENTS) &&
     !(word->signs[1] & (ACCENTS|PROSODY_DIAERESIS))) return(1);
  /* pepthui=a: the last two letters of the three. */
  if(starts(word,i,"hi") || starts(word,i,"wi")) return(0);
  if(starts(word,i,"hui") && !(word->signs[i+1] & ACCENTS) &&
     !(word->signs[i+2] & PROSODY_DIAERESIS)) return(0);
  return(!(word->signs[i+1] & PROSODY_DIAERESIS) &&
         !(word->signs[i] & (ACCENTS|PROSODY_BREATHING|PROSODY_DIAERESIS)));
}

/* Whether two Latin vowels make a diphthong, and at what cost they do not, or
 * do. Returns 0 when they are two vowels, whatever the verse. */
static int latin_diphthong(const prosody_word *word,
                           const prosody_reading *reading, size_t i,
                           int *together, int *apart)
{
  static const char *const ui[]={
    "cui","cuique","cuiquam","cuicumque","cuicunque","cuiusmodi","cuidam",
    "cuilibet","cuivis","cuiuis","huic","huicce",NULL
  };
  static const char *const coe[]={
    "coea","coeg","coerc","coem","coeu","coeo","coer",NULL
  };
  static const char *const coeus[]={"coeus","coei","coeo","coeum",NULL};
  static const char *const poe[]={"poet","poes","poem",NULL};
  static const char *const aer[]={"aeriu","aeria","aerii","aerio","aerem",NULL};
  static const char *const dei[]={"dein","proin",NULL};
  static const char *const dee[]={"deer","dees",NULL};
  const char first=word->letters[i];
  const char second=i+1 < word->count ? word->letters[i+1] : 0;
  const uint8_t mark=reading->marks[i];
  const uint8_t next_mark=i+1 < word->count ? reading->marks[i+1] : 0;
  const int plain=mark != PROSODY_MARKED_LONG && mark != PROSODY_MARKED_SHORT &&
                  next_mark != PROSODY_MARKED_LONG &&
                  next_mark != PROSODY_MARKED_SHORT;

  *together=0;
  *apart=600;
  if(!second || (word->signs[i+1] &
                 (PROSODY_DIAERESIS|PROSODY_MACRON|PROSODY_BREVE)) ||
     (word->signs[i] & (PROSODY_MACRON|PROSODY_BREVE))) return(0);
  /* The data put the sign of a long diphthong after its second letter, as that
   * of a vowel: Phoe_bus, but poe_ta. */
  if((first == 'a' || first == 'o') && second == 'e') {
    const int second_marked=next_mark == PROSODY_MARKED_LONG ||
                            next_mark == PROSODY_MARKED_SHORT;
    if(mark == PROSODY_MARKED_LONG || mark == PROSODY_MARKED_SHORT) return(0);
    if(is_word(word,"euhoe") || (reading->capital && is_any_word(word,coeus)))
      return(1);
    if((reading->capital && i && i+3 == word->count &&
        is_one_of(word->letters[i+2],"ns")) || starts(word,0,"phaeth") ||
       starts(word,0,"introe")) return(0);
    if(starts_any(word,0,first == 'o' ? poe : aer) ||
       ((second_marked || first == 'o') && i && i+2 == word->count) ||
       is_word(word,"aer") ||
       (!i && starts(word,0,"aen") && !reading->capital)) return(0);
    /* Aer the air, and aes the bronze. */
    if(is_word(word,"aera")) { *together=80; *apart=20; }
    else if(is_word(word,"aere") || is_word(word,"aeris")) {
      *together=20;
      *apart=80;
    } else if(starts_any(word,i ? i-1 : 0,coe)) { *together=500; *apart=0; }
    return(1);
  }
  if(first == 'a' && second == 'u') {
    if(mark == PROSODY_MARKED_LONG || mark == PROSODY_MARKED_SHORT) return(0);
    if(reading->capital && i && i+3 == word->count) {
      *together=100;
      *apart=20;
    }
    return(1);
  }
  if(first == 'e' && second == 'u') {
    const size_t rest=word->count-i-2;
    if(starts(word,i,"eunt") || starts(word,i,"eund")) return(0);
    if(rest == 0) return(plain || i > 0);
    if(rest == 1 && is_one_of(word->letters[i+2],"sm")) {
      if(word->letters[i+2] == 'm' || !reading->capital || !i ||
         is_word(word,"deus")) return(0);
      *together=30;
      *apart=130;
      return(1);
    }
    if(!plain) return(0);
    *apart=200;
    return(1);
  }
  if(first == 'u' && second == 'i') {
    if(is_any_word(word,ui) || is_word(word,"alicui")) { *apart=300; return(1); }
    return(0);
  }
  if(first == 'y' && second == 'i') { *apart=100; return(1); }
  if(first == 'e' && second == 'i' && starts_any(word,0,dei)) {
    *apart=300;
    return(1);
  }
  if(first == 'o' && second == 'i' && starts(word,0,"proin")) {
    *apart=100;
    return(1);
  }
  if(first == 'e' && second == 'e' && starts_any(word,0,dee)) {
    *together=20;
    *apart=150;
    return(1);
  }
  return(0);
}

/* What the accent of a Greek word tells of its last two vowels (Smyth 163-170),
 * where neither the spelling nor the data do. */
static void read_accent(const prosody_word *word, prosody_variant *variant)
{
  static const char *const enclitic[]={
    "te","de","per","ge","tis","ti","tina","tines","tinas","tini","toi","qe",
    "nun","xi",
    NULL
  };
  const char *const *each;
  uint8_t accent[3]={0,0,0};
  prosody_nucleus *last;
  size_t i;

  if(word->elided || variant->count < 2) return;
  for(i=0;i<3 && i<variant->count;i++) {
    const prosody_nucleus *nucleus=&variant->nuclei[variant->count-1-i];
    size_t letter;
    for(letter=nucleus->first;letter<=nucleus->last;letter++)
      accent[i]|=(uint8_t)(word->signs[letter] & ACCENTS);
  }
  if(accent[0]) return;
  last=&variant->nuclei[variant->count-1];
  if((accent[2] & PROSODY_ACUTE) || (accent[1] & PROSODY_CIRCUMFLEX)) {
    if(last->reason > PROSODY_BY_ACCENT && last->reason != PROSODY_BY_MARK)
      judge(last,PROSODY_BY_ACCENT,500,0);
    return;
  }
  if(!(accent[1] & PROSODY_ACUTE)) return;
  /* ou)/te, o(/stis: the accent is that of the first part. */
  for(each=enclitic;*each;each++)
    if(ends(word,*each) && word->count > strlen(*each)) return;
  {
    prosody_nucleus *before=last-1;
    const int before_long=before->long_cost < before->short_cost &&
                          before->reason <= PROSODY_BY_MARK;
    const int last_short=last->short_cost < last->long_cost &&
                         last->reason <= PROSODY_BY_SPELLING;
    if(before_long && last->reason > PROSODY_BY_ACCENT &&
       last->reason != PROSODY_BY_MARK)
      judge(last,PROSODY_BY_ACCENT,10,200);
    else if(last_short && before->reason > PROSODY_BY_MARK)
      judge(before,PROSODY_BY_ACCENT,450,0);
  }
}

static void weigh_greek_vowel(const prosody_word *word,
                              const prosody_reading *reading,
                              prosody_nucleus *nucleus)
{
  const size_t i=nucleus->first;
  const char letter=word->letters[i];
  const uint8_t signs=word->signs[i];

  if(nucleus->diphthong) judge(nucleus,PROSODY_BY_SPELLING,0,PROSODY_NEVER);
  else if(signs & PROSODY_MACRON) judge(nucleus,PROSODY_BY_TEXT,0,1500);
  else if(signs & PROSODY_BREVE) judge(nucleus,PROSODY_BY_TEXT,1500,0);
  else if(is_one_of(letter,"hw") || (signs & LONG_SIGNS))
    judge(nucleus,PROSODY_BY_SPELLING,0,PROSODY_NEVER);
  else if(is_one_of(letter,"eo"))
    judge(nucleus,PROSODY_BY_SPELLING,PROSODY_NEVER,0);
  else switch(reading->marks[i]) {
    case PROSODY_MARKED_LONG:
      judge(nucleus,PROSODY_BY_MARK,reading->disputed[i] ? 130 : 5,250);
      break;
    case PROSODY_MARKED_SHORT: judge(nucleus,PROSODY_BY_MARK,400,0); break;
    case PROSODY_CONTRACTED: judge(nucleus,PROSODY_BY_MARK,5,300); break;
    case PROSODY_UNMARKED: judge(nucleus,PROSODY_BY_SILENCE,400,5); break;
    default: judge(nucleus,PROSODY_BY_NOTHING,110,40); break;
  }
}

static void weigh_latin_vowel(const prosody_word *word,
                              const prosody_reading *reading,
                              const prosody_variant *variant,
                              prosody_nucleus *nucleus)
{
  static const char *const anceps_i[]={
    "mihi","tibi","sibi","ibi","ubi","mihique","tibique","sibique",NULL
  };
  static const char *const ius[]={
    "illi","uni","ipsi","alteri","isti","toti","nulli","ulli","soli","utri",
    "neutri","alteriu",NULL
  };
  const size_t i=nucleus->first;
  const char letter=word->letters[i];
  const uint8_t signs=word->signs[i];
  const int last=nucleus == &variant->nuclei[variant->count-1];
  const int before_vowel=!last && nucleus->last+1u < word->count &&
      nucleus[1].first == nucleus->last+1u;
  const char after=i+1 < word->count ? word->letters[i+1] : 0;

  if(nucleus->diphthong) judge(nucleus,PROSODY_BY_SPELLING,0,PROSODY_NEVER);
  else if(signs & PROSODY_MACRON) judge(nucleus,PROSODY_BY_TEXT,0,1500);
  else if(signs & PROSODY_BREVE) judge(nucleus,PROSODY_BY_TEXT,1500,0);
  else if(letter == 'i' && is_any_word(word,anceps_i) && i >= 2)
    judge(nucleus,PROSODY_BY_MARK,70,70);
  else if(letter == 'i' && ends(word,"ius") && i+3 == word->count &&
          starts_any(word,0,ius) && i >= 2)
    judge(nucleus,PROSODY_BY_MARK,70,70);
  else switch(reading->marks[i]) {
    case PROSODY_MARKED_LONG:
      judge(nucleus,PROSODY_BY_MARK,5,
            last && letter == 'o' && !after ? 250 : 400);
      break;
    case PROSODY_MARKED_SHORT: judge(nucleus,PROSODY_BY_MARK,400,0); break;
    case PROSODY_UNMARKED:
      judge(nucleus,PROSODY_BY_SILENCE,before_vowel ? 450 : 330,5);
      break;
    default:
      /* The enclitics -que, -ve and -ne, which the reading leaves out. */
      if(reading->known && last && letter == 'e')
        judge(nucleus,PROSODY_BY_SILENCE,330,5);
      else if(before_vowel) judge(nucleus,PROSODY_BY_NOTHING,250,10);
      else if(last && !after)
        judge(nucleus,PROSODY_BY_NOTHING,is_one_of(letter,"ea") ? 200 : 10,
              is_one_of(letter,"ea") ? 15 : 150);
      else if(last && after == 's')
        judge(nucleus,PROSODY_BY_NOTHING,is_one_of(letter,"aeo") ? 20 : 120,
              is_one_of(letter,"aeo") ? 150 : 40);
      else if(last) judge(nucleus,PROSODY_BY_NOTHING,300,5);
      else judge(nucleus,PROSODY_BY_NOTHING,100,50);
      break;
  }
}

/* The cost of two vowels that are two syllables making one. */
static int greek_merge(prosody_style style, const prosody_word *word,
                       const prosody_nucleus *first,
                       const prosody_nucleus *second)
{
  const char letter=word->letters[first->last];
  if(letter == 'e' && !first->diphthong) {
    if(word->letters[second->first] == 'w')
      return(style == PROSODY_DACTYLIC ? 180 : 250);
    return(second->diphthong || starts(word,0,"qeo") ? 300 : 400);
  }
  return(650);
}

static int latin_merge(const prosody_word *word, const prosody_nucleus *first)
{
  static const char *const dii[]={
    "dii","diis","ii","iis","iidem","iisdem","diique","diisque",NULL
  };
  const char letter=word->letters[first->last];
  if(is_any_word(word,dii)) return(20);
  if(first->diphthong) return(900);
  return(is_one_of(letter,"iue") ? 500 : 800);
}

/* Where the i of obicit, reicit and the like stands, which the ear hears as ji,
 * so that the prefix is heavy; 0 for other words. */
static size_t thrown(const prosody_word *word)
{
  static const char *const prefixes[]={
    "ab","ad","circum","con","de","dis","e","in","inter","ob","pro","re","sub",
    "super","tra",NULL
  };
  const char *const *prefix;
  for(prefix=prefixes;*prefix;prefix++) {
    const size_t at=strlen(*prefix);
    if(starts(word,0,*prefix) &&
       (starts(word,at,"ici") || starts(word,at,"ice"))) return(at);
  }
  return(0);
}

void prosody_syllabify(prosody_language language, prosody_style style,
                       const prosody_word *word,
                       const prosody_reading *reading, const char *lead,
                       size_t tail, prosody_variant *variant)
{
  static const char *const joined[]={"mh","h","w","dh","epei","egw",NULL};
  static const char *const cries[]={
    "o","a","ah","heu","eheu","io","en","ei","proh","vae","uae",NULL
  };
  /* Prefixes that the data do not always name: ab-luo, ob-liuio, sub-limis. */
  static const char *const firm[]={
    "abl","abr","obl","obr","subl","subr","adl","adr",NULL
  };
  cluster sounds;
  size_t prefix=0;
  size_t i;

  memset(variant,0,sizeof *variant);
  memset(&sounds,0,sizeof sounds);
  variant->cost=reading->cost;
  for(;lead && *lead;lead++) add_sound(language,&sounds,*lead);
  for(i=0;i<word->count;) {
    prosody_nucleus *nucleus;
    int together=0;
    int apart=0;

    if(sounds_consonant(language,word,reading,i)) {
      const char letter=word->letters[i];
      /* The u of qu and gu is heard with the consonant before it. */
      if(!(language == PROSODY_LATIN && is_one_of(letter,"u") && i &&
           is_one_of(word->letters[i-1],"qgs") && i+1 < word->count &&
           reading->marks[i] != PROSODY_CONSONANT))
        add_sound(language,&sounds,letter);
      i++;
      if(i == reading->closed_prefix) prefix=i;
      continue;
    }
    if(variant->count) {
      prosody_nucleus *before=&variant->nuclei[variant->count-1];
      before->closure=(uint8_t)closure_of(language,&sounds,
          (prefix && prefix > before->last) ||
          (language == PROSODY_LATIN && variant->count == 1 &&
           starts_any(word,0,firm)));
      if(language == PROSODY_LATIN && variant->count == 1 &&
         i == thrown(word)) before->closure=PROSODY_CLOSED;
      if(before->closure == PROSODY_GLIDE &&
         (starts(word,0,"biiu") || starts(word,0,"quadriiu") ||
          starts(word,0,"biju") || starts(word,0,"quadriju")))
        before->closure=PROSODY_ONE_CONSONANT;
    } else variant->onset=(uint8_t)onset_of(language,&sounds);
    memset(&sounds,0,sizeof sounds);
    prefix=0;
    nucleus=&variant->nuclei[variant->count++];
    nucleus->first=(uint8_t)i;
    nucleus->last=(uint8_t)i;
    nucleus->merge_cost=PROSODY_NEVER;
    if(language == PROSODY_GREEK) {
      if(greek_diphthong(word,reading,i)) {
        nucleus->last=(uint8_t)(i+1);
        nucleus->diphthong=1;
      }
    } else if(i+1 < word->count &&
              !sounds_consonant(language,word,reading,i+1) &&
              latin_diphthong(word,reading,i,&together,&apart)) {
      if(apart >= 600) {
        nucleus->last=(uint8_t)(i+1);
        nucleus->diphthong=1;
      } else {
        nucleus->merge_cost=together;
        nucleus->split_cost=apart;
      }
    }
    i=nucleus->last+1u;
  }
  if(!variant->count) {
    variant->onset=(uint8_t)onset_of(language,&sounds);
    variant->coda=(uint8_t)(sounds.units > 2 ? 2 : sounds.units);
    return;
  }
  variant->coda=(uint8_t)(sounds.units+(int)tail > 2 ?
                          2 : sounds.units+(int)tail);
  variant->elided=(uint8_t)word->elided;
  variant->coda_closure=(uint8_t)closure_of(language,&sounds,0);
  if(tail) variant->coda_closure=PROSODY_CLOSED;
  if(language == PROSODY_GREEK && variant->onset == PROSODY_BEFORE_VOWEL &&
     variant->nuclei[0].diphthong &&
     (starts(word,0,"ou") || starts(word,0,"ei")))
    variant->onset=PROSODY_BEFORE_OU;
  for(i=0;i<variant->count;i++) {
    prosody_nucleus *nucleus=&variant->nuclei[i];
    if(language == PROSODY_GREEK) weigh_greek_vowel(word,reading,nucleus);
    else weigh_latin_vowel(word,reading,variant,nucleus);
  }
  if(language == PROSODY_GREEK) read_accent(word,variant);
  for(i=0;i+1<variant->count;i++) {
    prosody_nucleus *nucleus=&variant->nuclei[i];
    if(nucleus->merge_cost != PROSODY_NEVER ||
       nucleus->closure != PROSODY_NO_CONSONANT) continue;
    nucleus->merge_cost=language == PROSODY_GREEK ?
        greek_merge(style,word,nucleus,nucleus+1) : latin_merge(word,nucleus);
  }
  if(language == PROSODY_GREEK) {
    variant->joins=(uint8_t)(!variant->coda && is_any_word(word,joined));
    return;
  }
  variant->final_m=(uint8_t)(sounds.count == 1 && sounds.sounds[0] == 'm');
  variant->final_double=(uint8_t)(is_word(word,"hic") || is_word(word,"hoc"));
  variant->interjection=(uint8_t)is_any_word(word,cries);
  if(is_word(word,"est") || is_word(word,"es"))
    variant->onset=PROSODY_BEFORE_EST;
}

/* A vowel of either quantity in an open syllable. */
static prosody_costs open_costs(const prosody_nucleus *nucleus, int lengthen,
                                int shorten)
{
  prosody_costs costs;
  costs.heavy=least(nucleus->long_cost,nucleus->short_cost+lengthen);
  costs.light=least(nucleus->short_cost,nucleus->long_cost+shorten);
  costs.dropped=PROSODY_NEVER;
  return(costs);
}

/* Consonants that may or may not close the syllable. */
static prosody_costs loose_costs(const prosody_nucleus *nucleus, int heavy,
                                 int light, int shorten)
{
  prosody_costs costs;
  costs.heavy=least(nucleus->long_cost,nucleus->short_cost+heavy);
  costs.light=least(nucleus->short_cost+light,
                    nucleus->long_cost+light+shorten);
  costs.dropped=PROSODY_NEVER;
  return(costs);
}

static prosody_costs closed_costs(int light)
{
  const prosody_costs costs={0,light,PROSODY_NEVER};
  return(costs);
}

prosody_costs prosody_inner_costs(prosody_language language,
                                  prosody_style style,
                                  const prosody_variant *variant, size_t index)
{
  const habits *use=&all_habits[language][style];
  const prosody_nucleus *nucleus=&variant->nuclei[index];

  switch(nucleus->closure) {
  case PROSODY_NO_CONSONANT:
    return(open_costs(nucleus,use->lengthen_inner,
                      nucleus->diphthong ? use->shorten_diphthong :
                                           use->shorten_before_vowel));
  case PROSODY_ONE_CONSONANT:
    return(open_costs(nucleus,use->lengthen_inner,use->shorten_inner));
  case PROSODY_STOP_AND_LIQUID:
    return(loose_costs(nucleus,use->stop_liquid_heavy,use->stop_liquid_light,
                       use->shorten_inner));
  case PROSODY_VOICED_AND_LIQUID:
    return(loose_costs(nucleus,use->voiced_liquid_heavy,
                       use->voiced_liquid_light,use->shorten_inner));
  case PROSODY_GLIDE:
    return(loose_costs(nucleus,0,use->glide_light,use->shorten_inner));
  default: return(closed_costs(1200));
  }
}

int prosody_before_vowel(prosody_onset next)
{
  return(next == PROSODY_BEFORE_VOWEL || next == PROSODY_BEFORE_OU);
}

static prosody_costs before_vowel_costs(const habits *use,
                                        const prosody_variant *variant,
                                        const prosody_nucleus *nucleus,
                                        prosody_onset next)
{
  prosody_costs costs;
  const int keep=nucleus->diphthong ? use->hiatus_long_diphthong :
                                      use->hiatus_long_vowel;
  const int correption=nucleus->diphthong ? use->correption_diphthong :
                                            use->correption_vowel;
  costs.heavy=least(nucleus->long_cost+keep,
                    nucleus->short_cost+use->hiatus_short+use->lengthen_final);
  costs.light=least(nucleus->short_cost+use->hiatus_short,
                    nucleus->long_cost+correption);
  costs.dropped=variant->interjection ? use->elision_interjection :
      variant->count == 1 ? use->elision_monosyllable : use->elision;
  if(variant->joins)
    costs.dropped=next == PROSODY_BEFORE_OU ? use->join_ou : use->join;
  if(variant->interjection) {
    costs.heavy=nucleus->long_cost+60;
    costs.light=nucleus->long_cost+200;
  }
  return(costs);
}

prosody_costs prosody_final_costs(prosody_language language,
                                  prosody_style style,
                                  const prosody_variant *variant,
                                  prosody_onset next)
{
  const habits *use=&all_habits[language][style];
  const prosody_nucleus *nucleus=&variant->nuclei[variant->count-1];
  const int open_before_vowel=prosody_before_vowel(next) ||
                              next == PROSODY_BEFORE_EST;

  if(next == PROSODY_BEFORE_EST && (!variant->coda || variant->final_m))
    return(closed_costs(400));
  /* te/kn' e)/xwn divides as te/knon does. */
  if(variant->elided && open_before_vowel) {
    if(variant->coda_closure == PROSODY_STOP_AND_LIQUID)
      return(loose_costs(nucleus,use->stop_liquid_heavy,
                         use->stop_liquid_light,use->shorten_inner));
    if(variant->coda_closure == PROSODY_VOICED_AND_LIQUID)
      return(loose_costs(nucleus,use->voiced_liquid_heavy,
                         use->voiced_liquid_light,use->shorten_inner));
    /* The vowel lost after this one stood between it and the next word. */
    if(!variant->coda)
      return(open_costs(nucleus,use->lengthen_inner,use->shorten_inner));
  }
  if(variant->coda >= 2) return(closed_costs(1200));
  if(next == PROSODY_BEFORE_NOTHING)
    return(variant->coda ? open_costs(nucleus,use->lengthen_closed,
                                      use->shorten_final) :
                           open_costs(nucleus,use->lengthen_final,
                                      use->shorten_final));
  if(open_before_vowel && (!variant->coda || variant->final_m))
    return(before_vowel_costs(use,variant,nucleus,next));
  if(variant->coda) {
    if(!open_before_vowel) return(closed_costs(1200));
    if(variant->final_double) return(loose_costs(nucleus,20,150,0));
    return(open_costs(nucleus,use->lengthen_closed,use->shorten_final));
  }
  switch(next) {
  case PROSODY_BEFORE_RHO:
    return(open_costs(nucleus,use->lengthen_rho,use->shorten_final));
  case PROSODY_BEFORE_SONANT:
    return(open_costs(nucleus,use->lengthen_sonant,use->shorten_final));
  case PROSODY_BEFORE_STOP_AND_LIQUID:
    return(loose_costs(nucleus,use->next_stop_liquid_heavy,
                       use->next_stop_liquid_light,use->shorten_final));
  case PROSODY_BEFORE_VOICED_AND_LIQUID:
    return(loose_costs(nucleus,use->next_voiced_liquid_heavy,
                       use->next_voiced_liquid_light,use->shorten_final));
  case PROSODY_BEFORE_CLUSTER:
  case PROSODY_BEFORE_S_CLUSTER:
    return(loose_costs(nucleus,language == PROSODY_LATIN ? 100 : 0,
                       use->next_cluster_light,use->shorten_final));
  default:
    return(open_costs(nucleus,use->lengthen_final,use->shorten_final));
  }
}

int prosody_loses_first(const prosody_variant *variant,
                        const prosody_variant *previous)
{
  return(variant->onset == PROSODY_BEFORE_EST && previous &&
         previous->count && (!previous->coda || previous->final_m));
}
