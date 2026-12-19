<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Coverage of annotated corpora

`tools/measure-corpus-coverage.py` counts the words of four public treebanks
that the analyzer leaves without analysis. The [report](qualification/corpus-coverage-0.7.0.json)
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
one of them, PROIEL for Herodotus, Caesar, and the New Testament, and AGDT
before the Gorman trees; no two files share more than quotations. Papyri and
sentences gathered as examples are left out. The Latin Apocalypse of the Perseus treebank is
that of PROIEL.

## Words

The measure reads the words as an edition prints them, one by one, with the
default options. The treebanks divide some of them, which are put back:

| Corpus | Written | Read |
| --- | --- | --- |
| All | `οὔ` `-τε`, `κ-` `ἂν` | οὔτε, κἂν |
| Perseus, Greek | `μη` `δὲ` | μηδὲ |
| Perseus, Greek, at the end of a verse | `γυναι` `-` `κῶν` | γυναικῶν |
| Perseus, Latin | `virum` `-que`; in Ovid, Petronius, and Sallust, `que` `indigesta` | virumque, indigestaque |
| PROIEL, Latin | `ne` `que`, `vobis` `cum`, without a space between | neque, vobiscum |

The Perseus files write most elisions as a smooth breathing (`ἀλλ̓`, `μὴ`
`̓ξω`): it is read as an apostrophe, unless it is the breathing of a crasis
(κοὐ, χὠ). Greek is converted to Beta Code by `greek-conversion`.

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
  with `MORPHEUS_OPTION_IGNORE_ACCENTS`, tried for Greek only.

The annotations play no part: the measure does not say whether an analysis is
the right one. These treebanks could not serve to measure that without
precaution, since the Perseus ones were annotated with the help of Morpheus.
