---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "How it works"
description: "The library, its contexts, and the stem library: what each is, what analysis and generation do with them, and how the calls compare in Python, JavaScript, and C."
---

# How it works

libmorpheus is Morpheus, the analyzer that Gregory Crane developed for the Perseus Project, made into a library. This page presents its parts, its two operations, and the names that each language gives them.

## From a program to a library

Morpheus was a set of C programs, which kept their state in global variables and printed their results. libmorpheus keeps its engine and its linguistic rules, and puts them behind a small C interface, which returns structured results and can be used by several threads. The Python, Node.js, and WebAssembly packages call that interface, so that a form has the same analyses in every language.

## Three parts

- **The library** is the code: a shared library for C, Python, and Node.js, and a WebAssembly module for the rest. It contains no vocabulary.
- **A stem library**, or *stemlib*, is the data: the stems of a language with their classes, its tables of endings, and the rules that join them. It is a directory of compiled files, published separately from the code. [Stem data](/guide/stem-data) presents those that exist.
- **A context** joins the two, for one language. It checks the files as it opens, keeps in memory the tables that it has read, and runs one request at a time. Open it once, and keep it: [Contexts and threads](/guide/contexts) says how to run several.

## Two operations

**Analysis** takes a form. It first undoes what happened to the word: an elision, a crasis, an augment, the assimilation of a preverb. It then splits the word into every stem and ending that the tables allow, and keeps the pairs that are compatible. Each pair is an analysis, with its lemma. The analyzer does not read the sentence, and does not rank its analyses.

**Generation** takes a lemma, and returns the forms that analysis would attribute to it. It is experimental, and for Greek alone.

| | Ancient Greek | Latin | Status |
| --- | :---: | :---: | --- |
| Analysis | yes | yes | Supported |
| Generation | yes | no | Experimental |

## The same calls in each language

| | Python | Node.js | WebAssembly | C |
| --- | --- | --- | --- | --- |
| Load the library | `Library()` | `new MorpheusLibrary()` | `await createMorpheus()` | at link time |
| Open a context | `context()` | `createContext()` | `open()` | `morpheus_open_path()` |
| Analyze | `analyze()` | `await analyze()` | `analyze()` | `morpheus_analyze()` |
| Generate | `generate()` | `await generate()` | `generate()` | `morpheus_generate()` |
| Values | names | names | codes | codes |
| Failure | exception | rejected promise | exception | status |

Three differences matter when you go from one to another:

- **Node.js is asynchronous.** A call returns a promise, and runs outside the main thread. The others return when the work is done.
- **WebAssembly and C return codes**, where Python and Node.js return names: `4`, and `aorist`. Python and Node.js can return the codes too, with `analyze_raw()` and `analyzeRaw()`.
- **Without options, WebAssembly requires the capitalization given**, and the others do not: [Analysis options](/guide/analysis-options#capitals) explains the effect.

[Functions and classes](/reference/functions) gives the signatures.

## Beta Code

Greek goes in and comes out in Beta Code, its transcription in ASCII, which Morpheus has always used: ἄνθρωπος is `a)/nqrwpos`. The results also carry marks of quantity, which Greek text does not write: `_` after a long vowel, `^` after a short one. Latin is written as it is. [Greek text and Beta Code](/guide/greek-text) says how to convert.
