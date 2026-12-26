// SPDX-License-Identifier: AGPL-3.0-or-later
#include <assert.h>
#include <string.h>
#include "../src/anal/latin_spelling_internal.h"

int main(void)
{
  char word[16];
  const char *inputs[] = { "exca", "expa", "exta" };
  const char *expected[] = { "exsca", "exspa", "exsta" };
  const char *unchanged[] = { "", "e", "ex", "exa", "exsa", "Exca" };
  size_t i;

  for (i = 0; i < sizeof inputs/sizeof inputs[0]; ++i) {
    /* Nonzero tail makes a missing moved terminator fail deterministically. */
    memset(word,'!',sizeof word);
    strcpy(word,inputs[i]);
    assert(morpheus_latin_expand_ex(word,sizeof word,0));
    assert(!strcmp(word,expected[i]));
    assert(word[strlen(expected[i])+1] == '!');
  }
  for (i = 0; i < sizeof unchanged/sizeof unchanged[0]; ++i) {
    strcpy(word,unchanged[i]);
    assert(!morpheus_latin_expand_ex(word,sizeof word,0));
    assert(!strcmp(word,unchanged[i]));
  }
  {
    char fits[6] = "exta";
    char full[5] = "exta";
    char unterminated[4] = { 'e','x','t','a' };
    assert(morpheus_latin_expand_ex(fits,sizeof fits,0));
    assert(!strcmp(fits,"exsta"));
    assert(!morpheus_latin_expand_ex(full,sizeof full,0));
    assert(!strcmp(full,"exta"));
    assert(!morpheus_latin_expand_ex(unterminated,sizeof unterminated,0));
    assert(!memcmp(unterminated,"exta",sizeof unterminated));
  }
  strcpy(word,"exulto");
  assert(!morpheus_latin_expand_ex(word,sizeof word,0));
  assert(morpheus_latin_expand_ex(word,sizeof word,1));
  assert(!strcmp(word,"exsulto"));
  {
    static const struct { const char *u, *v; int changes; } inner[] = {
      { "ceruical", "cervical", 1 }, { "uua", "uva", 1 },
      { "animaduersuum", "animadversuum", 1 }, { "aqua", "aqua", 0 },
      { "uenio", "uenio", 0 }, { "seruaui", "servavi", 2 }, { "u", "u", 0 },
      { "uu", "uu", 0 }, { "", "", 0 }, { "CERUICAL", "CERVICAL", 1 },
      { "UUAE", "UVAE", 1 }, { "AQUA", "AQUA", 0 }
    };
    for (i = 0; i < sizeof inner/sizeof inner[0]; ++i) {
      strcpy(word,inner[i].u);
      assert(morpheus_latin_inner_u_to_v(word) == inner[i].changes);
      assert(!strcmp(word,inner[i].v));
    }
  }
  assert(!morpheus_latin_expand_ex(NULL,sizeof word,0));
  assert(!morpheus_latin_expand_ex(word,0,0));
  {
    const char final_i[2] = { 'i','\0' };
    const char poisoned_final_i[3] = { 'i','\0','!' };
    assert(!morpheus_latin_can_retry_j(final_i));
    assert(!morpheus_latin_can_retry_j(poisoned_final_i));
    assert(!morpheus_latin_can_retry_j(NULL));
    assert(!morpheus_latin_can_retry_j(""));
    assert(!morpheus_latin_can_retry_j("ia"));
    assert(!morpheus_latin_can_retry_j("ixa"));
    assert(morpheus_latin_can_retry_j("iar"));
    assert(morpheus_latin_can_retry_j("ier"));
    assert(morpheus_latin_can_retry_j("iur"));
  }
  assert(morpheus_latin_all_capitals("VIR"));
  assert(!morpheus_latin_all_capitals("Vir"));
  assert(!morpheus_latin_all_capitals("V"));
  assert(!morpheus_latin_all_capitals(""));
  {
    static const struct { const char *word, *spellings[3]; } words[] = {
      { "VIRTVS", { "virtus", "virtus", "uirtus" } },
      { "Vbi", { "ubi", "ubi", "ubi" } },
      { "ABEQVITO", { "abequito", "abequito", "abequito" } },
      { "EQVVS", { "equus", "equus", "equus" } },
      { "QV", { "qu", "qu", "qu" } },
      { "SERVVS", { "servus", "seruus", "seruus" } },
      { "VERSVVM", { "versvum", "versuum", "uersuum" } },
      { "VVA", { "uva", "uva", "uua" } },
      { "CORNV", { "cornu", "cornu", "cornv" } },
      { "VV", { "vu", "uu", "uv" } },
      { "V", { "u", "u", "v" } },
      { "", { "", "", "" } }
    };
    char out[16];
    char tiny[4];
    int way;

    for (i = 0; i < sizeof words/sizeof words[0]; ++i)
      for (way = 0; way < MORPHEUS_LATIN_V_SPELLINGS; ++way) {
        morpheus_latin_spell_v(out,words[i].word,sizeof out,way);
        assert(!strcmp(out,words[i].spellings[way]));
      }
    morpheus_latin_spell_v(tiny,"VIRTVS",sizeof tiny,MORPHEUS_LATIN_V_SERVUS);
    assert(!strcmp(tiny,"vir"));
  }
  {
    /* Every spelling of a word, in order: - is one that cannot be. */
    static const struct { const char *word, *spellings[9]; } words[] = {
      { "SVAVIS", { "svavis", "suavis", "svauis", "suauis" } },
      { "QVAMVIS", { "quamvis", "quamuis" } },
      { "SERVVM", { "servum", "seruum" } },
      { "VVA", { "-", "uva", "vua", "uua" } },
      { "VESVVIVS", { "-", "-", "vesuvius", "uesuvius",
                      "vesvuius", "uesvuius", "vesuuius", "uesuuius" } },
      { "CORNV", { "cornu" } },
      { "", { "" } }
    };
    char out[16];
    char tiny[4];
    int possible;

    for (i = 0; i < sizeof words/sizeof words[0]; ++i) {
      const size_t free_v =
          morpheus_latin_mix_v(out,words[i].word,sizeof out,0,&possible);
      unsigned vowels;

      for (vowels = 0; vowels < 1u << free_v; ++vowels) {
        assert(morpheus_latin_mix_v(out,words[i].word,sizeof out,vowels,
                                    &possible) == free_v);
        assert(words[i].spellings[vowels]);
        assert(!strcmp(possible ? out : "-",words[i].spellings[vowels]));
      }
      assert(!words[i].spellings[vowels]);
    }
    /* No bit is read for the fifth v. */
    assert(morpheus_latin_mix_v(out,"VAVAVAVAVA",sizeof out,~0u,&possible) == 5);
    assert(!strcmp(out,"uauauauava"));
    assert(!morpheus_latin_mix_v(tiny,"CIRCVS",sizeof tiny,0,&possible));
    assert(!strcmp(tiny,"cir"));
  }
  return 0;
}
