---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Glossary"
description: "The words that this documentation uses, from analysis to workword: those of Morpheus, those of Greek and Latin grammar, and those of the library."
---

# Glossary

The words that this documentation uses in a precise sense: those of Morpheus and its data, those of grammar, and those of the library.

ABI
: The binary interface of the C library: its functions, its constants, and the layout of its records. Its version is a number of its own, 2 today. See [Records and ABI](/c/records-and-abi).

analysis
: One reading of a form: its lemma, its parts, and its morphology. A form has none, one, or several.

augment
: The ε- or the lengthened vowel that marks the past in the Greek indicative: ἔ-λυσα. Homer and the Ionic writers may leave it out.

Beta Code
: The transcription of Greek in ASCII that the *Thesaurus Linguae Graecae* made common, and that Morpheus reads and writes. See [Greek text](/guide/greek-text).

compound verb
: A verb with one or more preverbs: ἀπο-δίδωμι. See [Compound verbs](/guide/compound-verbs).

context
: An open stem library, for one language, with the state of the engine. See [Contexts and threads](/guide/contexts).

crasis
: Two words joined in one, as κἀγώ for καὶ ἐγώ.

dialect
: The dialects to which a stem, an ending, or a form is restricted. None means that it is restricted to none.

ending
: The last part of a form, which the tables of endings give with its morphology.

flag
: A trait of an analysis that has no field of its own, such as `unaugmented` or `nu-movable`. See [Morphology flags](/reference/morphology-flags).

form
: A word as a text writes it.

generation index
: The file `gener.index`, which lists the stems of each lemma, and which generation reads. See [Stem data](/guide/stem-data#the-generation-index).

lemma
: The name of a word in the stem library, that of its dictionary entry. A number tells homographs apart: `sum#1`.

mask
: A value that can hold several at once, as the cases of a neuter do.

native library
: The shared library, `libmorpheus.so` or `libmorpheus.dylib`, which the Python and Node.js packages load.

preverb
: The preposition at the head of a compound verb: ἀπο- in ἀποδίδωμι.

quantity
: The length of a vowel, written `_` when long and `^` when short, after it.

receipt
: The JSON file that a command writes beside what it has acquired, with its origin and its digests.

stem
: The part of a form that carries its sense, and to which its endings are added. A verb has several.

stem library, stemlib
: The data of a language. See [Stem data](/guide/stem-data).

workword
: The form that the engine analyzed, after crasis and elision are undone, with its quantities.
