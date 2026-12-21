---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "How it works"
description: "The library, its contexts, and the stem library: what each is, what analysis and generation do with them, and how the calls compare in Python, JavaScript, and C."
keywords: "coverage, accuracy, precision, recall, reliability, limits, architecture"
---

# How it works

libmorpheus is Morpheus, the analyzer that Gregory Crane developed for the Perseus Project, made into a library. This page presents its parts, its three operations, and the names that each language gives them.

## From a program to a library

Morpheus was a set of C programs, which kept their state in global variables and printed their results. libmorpheus keeps its engine and its linguistic rules, and puts them behind a small C interface, which returns structured results and can be used by several threads. The Python, Node.js, and WebAssembly packages call that interface, so that a form has the same analyses in every language.

## Three parts

- **The library** is the code: a shared library for C, Python, and Node.js, and a WebAssembly module for the rest. It contains no vocabulary.
- **A stem library**, or *stemlib*, is the data: the [stems](/guide/glossary#stem) of a language with their classes, its tables of endings, and the rules that join them. It is a directory of compiled files, published separately from the code. [Stem data](/guide/stem-data) presents those that exist.
- **A context** joins the two, for one language. It checks the files as it opens, keeps in memory the tables that it has read, and runs one request at a time. Open it once, and keep it: [Contexts and threads](/guide/contexts) says how to run several.

## Three operations

**Analysis** takes a form. It first undoes what happened to the word: an [elision](/guide/glossary#elision), a [crasis](/guide/glossary#crasis), an [augment](/guide/glossary#augment), the assimilation of a [preverb](/guide/glossary#preverb). It then splits the word into every stem and ending that the tables allow, and keeps the pairs that are compatible. Each pair is an analysis, with its lemma. The analyzer does not read the sentence, and does not rank its analyses.

**Generation** takes a lemma, and returns the forms that analysis would attribute to it. It is experimental.

**Scansion** takes a text, and tells the quantity of its vowels and the weight of its syllables; given a meter, it finds how a verse scans. It analyzes each word to know its quantities. It is experimental too.

| | Ancient Greek | Latin | Status |
| --- | :---: | :---: | --- |
| Analysis | yes | yes | Supported |
| Generation | yes | yes | Experimental |
| Scansion | yes | yes | Experimental |

## The same calls in each language

| | Python | Node.js | WebAssembly | C |
| --- | --- | --- | --- | --- |
| Load the library | `Library()` | `new MorpheusLibrary()` | `await createMorpheus()` | at link time |
| Open a context | `context()` | `createContext()` | `open()` | `morpheus_open_path()` |
| Analyze | `analyze()` | `await analyze()` | `analyze()` | `morpheus_analyze()` |
| Generate | `generate()` | `await generate()` | `generate()` | `morpheus_generate()` |
| Scan | `scan()` | `await scan()` | `scan()` | `morpheus_scan()` |
| Values | names | names | codes | codes |
| Failure | exception | rejected promise | exception | status |

Two differences matter when you go from one to another:

- **Node.js is asynchronous.** A call returns a promise, and runs outside the main thread. The others return when the work is done.
- **WebAssembly and C return codes**, where Python and Node.js return names: `4`, and `aorist`. Python and Node.js can return the codes too, with `analyze_raw()` and `analyzeRaw()`.

[Functions and classes](/reference/functions) gives the signatures.

## What to expect of it

**It proposes, and does not choose.** The analyzer gives every reading that its rules and its vocabulary allow, and an analysis is not an attestation: it says that the form is possible, not that a text has it. ἄνδρα has three lemmas, ἀνήρ and two compound verbs that no reader would think of. A count of lemmas made from the raw output is therefore wrong: choose among the analyses first, as [Annotate a text](/guide/recipes/annotate-a-text#choose-a-lemma) shows.

**Its vocabulary is that of its sources.** The files of the stem libraries name them: the lexicon of Liddell, Scott, and Jones for Greek, that of Lewis and Short for Latin, and Smith's dictionaries for the proper names, with additions made for the texts of Perseus. A word that they lack, or whose entry gave no stem, as *nux* in Latin, has no analysis.

**It knows most of the words, but not all.** In classical Greek prose, about one word in a thousand has no analysis, and in classical Latin prose five: names, rare words, unusual spellings, misprints, and in Latin some common words. [Coverage](/guide/coverage) gives the figures by genre and by work, and what they leave out. The lemma that annotators chose is among those that it proposes for 97 % of the Greek words, and 94 % of the Latin ones.

## Beta Code

Greek goes in and comes out in Beta Code, its transcription in ASCII, which Morpheus has always used: ἄνθρωπος is `a)/nqrwpos`. The results also carry marks of quantity, which Greek text does not write: `_` after a long vowel, `^` after a short one. Latin is written as it is. [Greek text and Beta Code](/guide/greek-text) says how to convert.
