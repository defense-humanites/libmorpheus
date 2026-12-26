<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Coverage of annotated corpora

`tools/measure-corpus-coverage.py` counts the words of four public treebanks
that the analyzer leaves without analysis. The [report](qualification/corpus-coverage-0.11.0.json)
gives the counts for each work, with the digests of the library and of the
data, and the [Coverage](https://libmorpheus.humanites.fr/guide/coverage) page
of the site presents them. This document gives the rules of the measure.

## Run it

```sh
mkdir corpora && cd corpora
git clone https://github.com/PerseusDL/treebank_data
git clone https://github.com/perseids-publications/gorman-trees
git clone https://github.com/perseids-publications/pedalion-trees
git clone https://github.com/proiel/proiel-treebank
# check out in each the revision that the tool names
cd .. && pip install libmorpheus greek-conversion
python3 tools/measure-corpus-coverage.py --corpora corpora \
  --library libmorpheus.so --greek GREEK_DATA --latin LATIN_DATA \
  --output report.json --unanalyzed unanalyzed.tsv
```

The tool refuses another revision than those of the report. It takes about
two minutes. `--unanalyzed` writes the words themselves, to read them: keep
that file out of the repository, since the licences of the corpora (CC BY-SA,
and CC BY-NC-SA for PROIEL) are not its own. The report holds counts only.

## Texts

The list of works is in the tool. A text that several corpora have is read in
one of them: PROIEL for Herodotus, Caesar, and the New Testament, the Gorman
trees for Lysias, and AGDT for the others; no two files share more than
quotations. Papyri and sentences gathered as examples are left out. The Latin
Apocalypse of the Perseus treebank is that of PROIEL. The header of
`phi1351.phi005` calls it *Annales*: its text is the first book of the
*Histories*. Works of doubtful authorship stay under the name that they bear:
the *Clitophon*, the *Constitution of the Athenians* of Xenophon, the *Ass* of
Lucian.

## Words

The measure reads the words as an edition prints them, one by one, with the
default options. The treebanks divide some of them, which are put back:

| Corpus | Written | Read |
| --- | --- | --- |
| All | `οὔ` `-τε`, `κ-` `ἂν` | οὔτε, κἂν |
| Perseus, Greek | `μη` `δὲ`, `οὐ` `δ̓`, `οὔ` `τε`, `εἴ` `τε` | μηδὲ, οὐδ’, οὔτε, εἴτε |
| Perseus, Greek, cut by a hyphen (relation `XSEG`) | `γυναι` `-` `κῶν` | γυναικῶν |
| Perseus, Latin | `virum` `-que`, and in Phaedrus `sono` `que` | virumque, sonoque |
| Ovid, Petronius, and Sallust | `que` `indigesta`, `c` `ne` | indigestaque, nec |
| PROIEL, without a space between | `ne` `que`, `vobis` `cum`, `eius` `modi`, `ὅ` `περ` | neque, vobiscum, eiusmodi, ὅπερ |

The Perseus files write most elisions as a smooth breathing (`ἀλλ̓`, `μὴ`
`̓ξω`): it is read as an apostrophe, unless it is the breathing of a crasis
(κοὐ, χὠ). Greek is converted to Beta Code by `greek-conversion`. Latin is read
without its accents and diaereses, and with its ligatures undone: *poëta* is
read *poeta*, since the analyzer does not find it otherwise.

The following words are left out, and counted in the report:

- *damaged or marked*: a bracket, a dot, a digit, a sign of the meter;
- *letter or number*: a letter alone, or letters that name a figure (Heron), a
  numeral, a date or a sum that PROIEL marks as such;
- *abbreviation*, in Latin: a word with a full stop or without a vowel, a
  month or a praenomen cut short;
- *crasis undone by the annotators*: Pedalion writes `κ-` `ἐγὼ`, with the
  breathing of the word alone, where the edition has κἀγὼ;
- *another script or sign*.

Words that the annotators supplied, for an ellipsis, are not read.

## Counts

- `words`: the occurrences read;
- `unanalyzed`: those that have no analysis;
- `unanalyzed_capitalized`: among these, those that begin with a capital;
- `unanalyzed_whatever_the_accents`: among these, those that still have none
  with `MORPHEUS_OPTION_IGNORE_ACCENTS`, tried for Greek only. The option also
  tries the other breathing.

The annotations play no part in this measure.

## Lemmas

`tools/measure-lemma-recall.py` takes the same options, reads the same words
by the same rules, and looks for the lemma that the annotators chose among
those of the analyses. Its [report](qualification/lemma-recall-0.11.0.json)
gives, for each group and each corpus:

- `found`: the lemma is among those proposed;
- `other_marks`: one of them has the same letters, but not the same accents,
  breathing, capital, or hyphen;
- `other_lemma`: all of them are other words;
- `unanalyzed`: the word has no analysis;
- `lemmas_proposed`, `one_lemma`: the lemmas proposed in all, and the words
  for which there is one;
- `without_lemma`: the words whose lemma is not annotated, which are not
  counted.

Lemmas are compared as strings, without the numbers of homographs and the
quantities; in Latin, without diacritics, and with one letter for *u* and *v*,
and for *i* and *j*. A word that was put back (*virumque*) has the lemma of its
main part. No table brings the conventions together: οὐδέ is under οὐ in the
Perseus trees, εἶπον under λέγω in Pedalion and PROIEL, ὑμῖν under ὑμεῖς in
PROIEL. The figures are thus a lower bound.

They are not independent of Morpheus either, since the Perseus treebanks were
annotated with its help. The report keeps the corpora apart for that reason:
PROIEL is another project, with conventions of its own. `--missing` writes the
words and their lemmas, for a private reading.
