---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Troubleshooting"
description: "By symptom: a word without analysis, a wrong or unexpected lemma, generation that gives nothing, a library or data not found, a program that stops, and what to look at for each."
keywords: "empty result, no result, no analysis, nothing found, not found, not working, problem, OSError, ENOENT, 404, cannot open shared object file, illegal instruction, SIGILL, GLIBC, fix, help, FAQ"
---

# Troubleshooting

Find what you see, and go down its list: the most frequent causes come first. [Errors](/guide/errors) describes each status that the library returns.

## A word has no analysis

The result is empty, and no error says why. Look at the word itself, as your program gives it to the analyzer:

| The word | What to do |
| --- | --- |
| **Is in Greek script**: λόγος | [Convert it](/guide/greek-text#convert-a-text) to Beta Code: `lo/gos`. |
| **Has a sign around it**: “ ”, « », parentheses, a dash | [Take it out](/guide/greek-text#what-the-analyzer-reads-of-a-text). |
| **Has another apostrophe**: `a)p’` | Write the ASCII one, `'`, as greek-conversion does. |
| **Is all in capitals**: ΑΝΘΡΩΠΟΣ | [Ignore the accents](/guide/analysis-options#capitals). If you write it in lowercase, keep the first capital of a name. |
| **Has no accents or breathings**, or not those of Attic | [Ignore the accents](/guide/analysis-options#accents). |
| **Has a macron, a diaeresis, or a ligature**, in Latin: *virtūs*, *poëta*, *sæpe* | [Clean it](/guide/latin#clean-a-text). |
| **Is a name without its capital**: *roma*, `a)qh=nai` | Give it its capital: the analyzer tries a capital word in lowercase, and not the reverse. |
| **Is cut in two**, at the end of a line | Join it before you divide the text into words. |
| **Is analyzed in the wrong language** | Look at the language with which the context was opened. |
| Has none of these | The stem library lacks it: [names, rare words, and some common Latin ones](/guide/coverage#what-is-missing). |

This tells whether the word or the program is at fault: `lo/gos` in Greek, or `rosa` in Latin, always has an analysis.

## A lemma is not the one expected

- **There are others beside it.** The analyses are sorted by lemma, and not by likelihood: read them all, and [leave out the improbable ones](/guide/recipes/lemmatize-a-text#several-lemmas-for-a-word).
- **It ends in a number**, `le/gw2` or `sum#1`: this tells homographs apart. [Remove it](/guide/greek-text#convert-a-text) to show the lemma.
- **It has a hyphen**, `a)na/-didra/skw`: the engine [made up this compound](/guide/compound-verbs#the-name-of-a-compound).
- **It follows another convention**: the analyzer has εἶπον and not λέγω, *virtus* and *jam* with *v* and *j*. [Coverage](/guide/coverage#the-right-lemma) gives the main ones.

## Generation gives nothing, or fails

- **“stemlib is unavailable or incomplete”**: the data have no index. [Prepare it](/guide/generation#the-index).:in[python]{ The Python command does not.}
- **An empty result**: the lemma is not that of the stem library. Analyze a form of the word, and take the lemma from there.
- **An empty result with filters**: no form matches them all. Remove them one by one.:in[wasm c]{ A code written by hand is often the cause: check it in [Values and codes](/reference/values).}
- **“result limit exceeded”**: [raise the limit](/guide/generation#the-limit), or add filters.

## The data are not found

- **The path is relative** to the directory from which the program is run, and not to the program. Give an absolute one.
- **The path is that of `Greek` or `Latin`**, and not of the directory that holds them.
- **The dataset does not have the language**: `alpheios` has no Latin.

::: for wasm
- **In a browser, a file answers 404**: `fetchStemlib()` names it. Look at the address, and at whether the server hides the files without an extension.
- **“Unexpected token '<'”**: the server gave its page of error, in HTML, in place of `stemlib-manifest.json`. Acquire the data with `--manifest`, and look at the address.
- **Some words fail with `InternalError`** and others do not: a file is missing from [the whole set](#the-data-are-not-found).
:::

## The library is not found, or stops

::: for python
- **“No such file or directory: 'morpheus-native/MORPHEUS-NATIVE.json'”**: `libmorpheus-setup` was not run, or the program is run from another directory.
- **“invalid ELF header”**, **“incompatible architecture”**, or **“cannot open shared object file”** for a file that exists: the library is that of another system. Acquire it on the machine where it runs, and not on another from which you copy it.
:::

::: for node
- **“without omitting optional dependencies”**: npm did not install the addon of your platform. Install again without `--omit=optional`, on the machine where it runs.
- **“requires glibc on Linux”**, or **“No libmorpheus Node-API addon supports …”**: there is none for this system. [Platforms](/reference/platforms) says what to do.
- **“GLIBC_2.34 not found”**: the system is too old. [Platforms](/reference/platforms) names those that do.
- **“Identifier … has already been declared”**: an example was added twice, or after a program that already has these names. Begin again [from a copy](/guide/getting-started#analyze-a-form) of the first program.
:::

::: for wasm
- **404 on `morpheus.wasm`**: before 0.7.1, the package did not find the file that a bundler had renamed: [upgrade](/guide/upgrading). With esbuild, [give `moduleUrl`](/wasm/browsers#with-a-bundler).
- **“Can't resolve 'module'”**, or **“Could not resolve "module"”**, from webpack or esbuild: [each needs a setting](/wasm/browsers#with-a-bundler).
- **“Identifier … has already been declared”**: an example was added twice, or after a program that already has these names. Begin again [from a copy](/guide/getting-started#analyze-a-form) of the first program.
:::

::: for c
- **“cannot open shared object file”**: [link with `-rpath`](/c/install-and-link#with-pkg-config), or set `LD_LIBRARY_PATH`.
- **“undefined reference”**: the options of `pkg-config` come after the source file, in the command.
:::

::: for python node c
- **“Illegal instruction”**, on Linux x86-64: the processor has no AVX2, which the library needs from 0.4.4 to 0.9.0: take a later one. See [Platforms](/reference/platforms).
- **The commands refuse the platform**: there is no library for it. [Platforms](/reference/platforms) says what to do on each.
:::

## It is slow

- **A context is opened for each word**: open one, and [keep it](/guide/contexts#keep-a-context).
- **The same words are analyzed again**: keep those already seen, as [Analyze a corpus](/guide/recipes/analyze-a-corpus) does.

## Something else

[Report it](https://github.com/defense-humanites/libmorpheus/issues), with the form as your program gives it, the language, the options, and [the versions](/reference/versions).
