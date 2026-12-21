---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Fields"
description: "Every field of an analysis, of a generated form, and of a scansion: its name in Python, JavaScript, and C, what it holds, and when it is empty."
---

# Fields

This page describes each field of the records, with the name that it has in the language of your snippets. [Reading an analysis](/guide/reading-an-analysis) introduces them.

## Texts of an analysis

They are in Beta Code for Greek, with quantities, and empty when the form has no such part.

| Field | Holds |
| --- | --- |
| `raw` | The form as it was given. |
| `workword` | The form that was analyzed: without its enclitic or the word joined by crasis, with its quantities. |
| `lemma` | The lemma, in the spelling of the stem library. A number may tell homographs apart, and a hyphen may join [a compound](/guide/compound-verbs). |
| `preverb` | The preverb, in its full form. Several are separated by a comma: `a)nti/,para/`. |
| `augment` | The augment: `e)`, or, when it lengthens the first vowel, that vowel before and after, as `a)>h)` in ἤκουσα. |
| `stem` | The stem, or the whole of an irregular form. |
| `suffix` | A suffix between the stem and the ending. |
| `ending` | The ending. |
| `crasis` | The word joined to the form by crasis: `kai/` in κἀγώ. |
| :n[raw_preverb / rawPreverb / raw_preverb] | The preverb as the form has it. |
| :n[dictionary_form / dictionaryForm / dictionary_form] | The form of the dictionary, when the stem library gives one. |
| :n[english_form / englishForm / english_form] | Reserved for the English name of a proper noun. Always empty: nothing in the library fills it. |
| `domains` | Reserved for the authors and genres, such as `*anth.`, under which the Greek stem library files some stems. Always empty: the analysis [does not return them](https://github.com/defense-humanites/libmorpheus/issues/218). |

The last four, and `suffix`, come from the engine, but are empty in all the analyses that this documentation made with the Alpheios and Perseids data: do not rely on them.

## Morphology

An analysis and a generated form have the same morphology fields, whose values [Values and codes](/reference/values) gives.:in[python]{ A field that can have several values is a tuple of names, and one that has one value a name, or `None`.}:in[node]{ A field that can have several values is an array of names, and one that has one value a name, or `null`.}:in[wasm c]{ A field that can have several values is a mask, whose bits are the codes, and one that has one value a code, or 0.}

| Field | Holds |
| --- | --- |
| :n[part_of_speech / partOfSpeech / part_of_speech] | The part of speech: one value. An adverb made from an adjective is an adjective, of the `adverbial` gender. |
| :n[person / person / person] | The person: one value. |
| :n[grammatical_number / grammaticalNumber / number / number] | The number: one value. |
| :n[genders / genders / gender / gender] | The genders: several values. |
| :n[grammatical_cases / grammaticalCases / grammaticalCase / grammatical_case] | The cases: several values. |
| :n[tense / tense / tense] | The tense: one value. |
| :n[mood / mood / mood] | The mood: one value. |
| :n[voices / voices / voice / voice] | The voice: one value, of which the medio-passive and the deponent each join two others. |
| :n[degree / degree / degree] | The degree of an adjective or an adverb: one value. |
| :n[dialects / dialects / dialect / dialect] | The dialects to which the form is restricted: several values. None means no restriction. |
| :n[geographic_regions / geographicRegions / geographicRegion / geographic_region] | The regions to which the form is restricted: several values. |
| :n[morph_flags / morphFlags / morph_flags] | [The flags](/reference/morphology-flags). |
| :n[truncated_fields / truncatedFields / truncatedFields / morpheus_result_truncated_fields()] | The text fields that were cut. Empty, or 0, for every ordinary word. |

::: for python node
The raw records have the names of the C structure, in the singular, with the codes, and the size of the record, :n[struct_size / structSize / struct_size].
:::

## Texts of a generated form

| Field | Holds |
| --- | --- |
| `surface` | The form, with its quantities. |
| `lemma` | The lemma of the form, with the number of its homograph: a request for `le/gw` gives `le/gw2`. It has no diaeresis, no quantity, and no hyphen: that of `a)mfi/-lu/w` is written `a)mfi/lu/w`, and is not found as it is among the lemmas of an analysis. |

## A scansion and its syllables {#scansion}

[Scansion](/guide/scansion) introduces them.:in[python node]{ The values are names, which [Values and codes](/reference/values#scansion) gives with their codes.}:in[wasm c]{ The values are the codes of [Values and codes](/reference/values#scansion).}:in[c]{ In C, `morpheus_scansion_result_get()` gives the scansion and `morpheus_scansion_result_syllable()` each of its syllables.}

| Field of a scansion | Holds |
| --- | --- |
| `meter` | The meter:in[python]{, or `None`}:in[node]{, or `null`}:in[wasm c]{, or 0} without one. |
| `penalty` | What is unusual in the scansion, in hundredths of a natural logarithm; 0 without a meter. |
| :n[word_count / wordCount / word_count] | The number of words of the text, those without a vowel too. |
| `pattern` | The weights: `-` heavy, `u` light, `?` either, `x` the last syllable of a verse, the syllables that are not heard left out.:in[c]{ (Not in C: write it from the syllables.)} |
| :n[syllables / syllables / syllable_count] | :in[python node wasm]{The syllables, in the order of the text.}:in[c]{The number of syllables, from 0 to give to `morpheus_scansion_result_syllable()`.} |

| Field of a syllable | Holds |
| --- | --- |
| `word` | The word, counted from 0. |
| :n[word_offset / wordOffset / word_offset], :n[word_length / wordLength / word_length] | The place of the word in the text, in bytes, which are characters since the text is ASCII. |
| `offset`, `length` | The place of the vowel or vowels of the syllable, with their marks. |
| `text` | :in[python node wasm]{Those vowels.}:in[c]{(Not in C: take them from the text.)} |
| `quantity` | The quantity of the vowel: `unknown`, `short`, or `long`. |
| `evidence` | What the quantity rests on. |
| `weight` | `light`, `heavy`, `either`, or `none` for a syllable that is not heard. |
| `foot` | The foot, from 1, or the metron of a trimeter; 0 without a meter, and for a syllable that is not heard. |
| `flags` | What happens to the syllable::in[python]{ a tuple of names.}:in[node]{ an array of names.}:in[wasm c]{ a mask.} |
