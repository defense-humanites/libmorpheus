<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Data check

The engine skips an entry that it cannot use, and says nothing: the word loses its
analysis. `tools/check-stemlib-data.py` reads the same files strictly and names
these entries. The CI runs it on the Greek and Latin data that `@libmorpheus/data`
prepares, with the corrections of the tree. It changes neither the engine nor the
data.

```sh
cd bindings/js/data
node data.js --dataset alpheios --subset runtime --with-gener --output /tmp/greek
node data.js --dataset perseids --languages lat --subset runtime --with-gener --output /tmp/latin
cd ../../..
python3 tools/check-stemlib-data.py --language greek /tmp/greek
python3 tools/check-stemlib-data.py --language latin /tmp/latin
```

## Known defects

`tools/stemlib-data-exceptions.tsv` lists them: language, rule, file, defect, and an
issue or a reason. Each is named by its content, not by its line number, which changes
when a correction adds a line above.

The check fails on a defect that is not in the list, and on one that is there but no
longer in the data. When a correction removes a defect, run the check with `--write`,
which brings the list up to date. If it adds a line, that line ends with `?`, and the
check refuses the file until a reason stands there.

## Rules

| Rule | Defect | What the engine does |
| --- | --- | --- |
| `order` | A key that comes after a greater one, in `nomind`, `vbind`, `derivind`, or `vbs.cmp.ml`. | Misses this key, or others near it. |
| `key-twice` | A key on two lines of one of these files. | Uses one of them. |
| `not-ascii` | A character that is not ASCII, in `nomind`, `vbind`, or the generation index. | Never finds the key, or gives the form with that character. |
| `wrong-index` | A key `1` or `3` in `nomind`, or `2` in `vbind`. | Never reads it. |
| `wrong-key` | In `nomind` or `vbind`, a key that is not its stem as the engine looks for it, without quantities or accents. Or a key that begins with `2` though the generation index has a stem, not a whole form (`:wd:`), and the reverse. | Never finds the entry, or finds it under another spelling. |
| `whole-form` | A whole form in `nomind` without `2`. | Never reads it. |
| `double-rho` | Breathings on a double rho in a key. | Never finds it: it removes them from the word. |
| `incomplete` | An entry without a lemma or a class, or a key without a space after it. | Skips it. |
| `no-class` | The first label is not a class of the tables, or, after a key `3`, not a derivation. In the generation index, no label is a class. | Gives no form. |
| `unknown-label` | A label that the engine does not know. Listed once for each label and file. | Drops it. |
| `two-values` | Two numbers, tenses, moods, persons, degrees, or an active and another voice. In `nomind` and `vbind`, two classes. Any `not`, which excludes more endings than it names. | Keeps the last. |
| `declared-twice` | A class or derivation on two lines of its table. | Keeps the last. |
| `same-number` | Two classes with one number and one kind. | Takes them for one class. |
| `no-kind` | A class whose kind the engine does not know. | Refuses the whole table: no word is analyzed. |

Labels and kinds are read from `src/morphlib/morphkeys.h`, so that the check knows what
the engine knows.

A correction has to be made twice, for analysis and for generation. Three rules
compare the two indexes, for nouns, adjectives, and irregular forms:

| Rule | Defect |
| --- | --- |
| `different` | The same stem has other labels on each side. `-` marks what analysis lacks, `+` what it has in addition. |
| `not-in-analysis` | A record of the generation index has no entry with its lemma, stem, and class in `nomind` or `vbind`. |
| `not-in-generation` | The reverse, for the entries of `nomind`. |

Synonyms are equal here: `masc fem` and `masc/fem`, `sg` and `singular`. Labels of
endings (`end:`), names of authors, and unknown labels are left out.

## What it does not see

- **Verbs are not compared.** The generation index spells out the stems that analysis
  derives from a rule, so the two do not have the same entries.
- **Quantities are not compared**, nor hyphens and diaereses: the two indexes already
  differ in thousands of stems. A quantity corrected on one side only goes unnoticed.
- **Forms with a movable nu** that only analysis has are not reported.
- **A noun stem that moves to `vbind`** counts as present, though analysis does not
  look for it there.
- **An unknown label that is already in the list**, when another entry takes it: the
  list names each label once for a file.
- **The tables of endings** (`endtables/`) and repeated records are not read.
- **A line of the sources that gives no record**, such as `;ao,-es aor1 aor opt ind epic`
  under ἀνίημι (#281), is in neither index.
- **A noun without a gender** (#280, #287) is not reported: its class may give the gender.
- **Nominal stems in `vbind`**, 277 in Greek, are not reported either: they are
  [there on purpose](https://github.com/defense-humanites/libmorpheus/issues/279).
- **A wrong word with sound labels.** The check knows nothing of Greek or Latin.
