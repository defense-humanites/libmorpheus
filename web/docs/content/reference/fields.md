---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Fields"
description: "Every field of an analysis and of a generated form: its name in Python, JavaScript, and C, what it holds, and when it is empty."
---

# Fields

This page describes each field of the two records, with the name that it has in the language of your snippets. [Reading an analysis](/guide/reading-an-analysis) introduces them.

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
| :n[english_form / englishForm / english_form] | The English name of a proper noun, when the stem library gives one. |
| `domains` | The fields of knowledge to which the word belongs, when the stem library gives them. |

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
| `lemma` | The lemma that was asked for, without its hyphen, its diaeresis, or its quantities. |
