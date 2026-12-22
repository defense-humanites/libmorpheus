---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Greek text and Beta Code"
description: "Beta Code, the form in which Greek goes in and comes out: its signs, how to convert a text in Greek script to it and back, and what the analyzer does with grave accents, elisions, and punctuation."
keywords: "Unicode, polytonic, transliteration, betacode, convert"
---

# Greek text and Beta Code

Morpheus reads and writes Greek in Beta Code, and a word in Greek script has no analysis, without an error to say so. This page gives the signs of Beta Code, and converts a text to it and back.

## Beta Code

The letters are those of the Latin alphabet, in lowercase, and the marks follow the letter that bears them.

| Greek | Beta Code |
| --- | --- |
| α β γ δ ε ζ η θ ι κ λ μ | `a b g d e z h q i k l m` |
| ν ξ ο π ρ σ τ υ φ χ ψ ω | `n c o p r s t u f x y w` |
| Smooth and rough breathing: ἀ, ἁ | `a)`, `a(` |
| Acute, grave, circumflex: ά, ὰ, ᾶ | `a/`, `a\`, `a=` |
| Iota subscript, diaeresis: ᾳ, ϊ | <code v-pre>a&#124;</code>, `i+` |
| Capital, with its marks before the letter: Ἀθῆναι | `*)aqh=nai` |

The marks of a letter come in this order: breathing, diaeresis, accent, iota subscript. Write the letters in lowercase: the analyzer does not read `LO/GOS`.

## Convert a text

The [greek-conversion](https://greek-conversion.humanites.fr/) library converts Greek script to Beta Code and back, in Python and in JavaScript.

::: for c
There is no such library in C: convert the text beforehand, or include the table above in your program. The marks of a precomposed letter are those of its canonical decomposition (NFD), and the elision is the ASCII apostrophe, `'`: the analyzer does not read `’`.
:::

::: for python node wasm
```sh [python]
pip install greek-conversion
```

```sh [js]
npm install @humanities/greek-conversion
```

```python
from greek_conversion import convert

form = convert("ἐγένετο", "greek", "beta-code")
lemma = greek.analyze(form)[0].lemma
print(form, lemma, convert(lemma, "beta-code", "greek"))
# → e)ge/neto gi/gnomai γίγνομαι
```

```js
import { convert } from "@humanities/greek-conversion";

const form = convert("ἐγένετο", "greek", "beta-code");
const [{ lemma }] = await greek.analyze(form);
console.log(form, lemma, convert(lemma, "beta-code", "greek"));
// → e)ge/neto gi/gnomai γίγνομαι
```

The example takes the first analysis, which is enough for this form, since it has one lemma. In a program, go through them all: they are sorted by lemma, not by likelihood, and there may be none.
:::

A lemma may end in a number, which tells homographs apart, such as `ce/nos1` and `ce/nos2`. Remove it to convert or to show the lemma, but keep it to [generate](/guide/generation#generate-with-filters) its forms.

## Quantities

The stems, the endings, the generated forms, and the [workword](/guide/glossary#workword), which is the form as the engine understood it, carry the quantity of some vowels: `_` after a long one, `^` after a short one. Remove these two signs before you compare a form with a text, or convert it:

```python
from greek_conversion import convert

workword = greek.analyze("e)/lusa")[0].workword
plain = workword.replace("_", "").replace("^", "")
print(workword, plain, convert(plain, "beta-code", "greek"))
# → e)/lu_sa e)/lusa ἔλυσα
```

```js goes-on
const [{ workword }] = await greek.analyze("e)/lusa");
const plain = workword.replace(/[_^]/g, "");
console.log(workword, plain, convert(plain, "beta-code", "greek"));
// → e)/lu_sa e)/lusa ἔλυσα
```

```c
morpheus_result *result = NULL;
morpheus_analysis a;
if (morpheus_analyze(greek, (const uint8_t *)"e)/lusa", 7, 0, &result)
      == MORPHEUS_OK &&
    morpheus_result_get(result, 0, &a) == MORPHEUS_OK) {
  char plain[MORPHEUS_TEXT_CAPACITY], *end = plain;
  for (const char *c = a.workword; *c != '\0'; c++)
    if (*c != '_' && *c != '^') *end++ = *c;
  *end = '\0';
  printf("%s %s\n", a.workword, plain);
}
morpheus_result_free(result);
// → e)/lu_sa e)/lusa
```

## What the analyzer reads of a text

A word taken from a text needs no other preparation. The analyzer reads:

- a **grave accent** as an acute: `kai\` is καί;
- the **second accent** that an enclitic puts on the word before it: τοῦτό;
- an **elision** marked by an apostrophe: `a)p'` is ἀπό, and `a)/lge'` ἄλγεα;
- a **crasis**: κἀγώ, τοὔνομα;
- a **punctuation mark** around the word: a comma, a question mark, a hyphen, a square bracket, or the straight quotation mark `"`.

Remove the others, for the word has no analysis with them: parentheses, which are breathings in Beta Code, single quotation marks, which are apostrophes, and every mark that is not ASCII, such as “ ”, « », an em dash, or a dagger.

It reads one word at a time: divide the text first. The apostrophe belongs to the word before it.
