<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Latin generation

Latin generation is made as Greek generation is, and has the same contract
([public-api.md](public-api.md#greek-lemma-generation)): it returns the forms
that the analyzer accepts for a lemma, not a paradigm to learn from. It reads
its own index, `Latin/gener.index`, prepared from the stem sources of Perseids.
This document gives what is proper to Latin: the corpus, the preparation, the
names of the lemmas, the spelling of the compounds, what is left out, and the
measures.

## The corpus

The sources are those of `perseids-tools/morpheus`, at the revision
`ab6898ffed335fc6169fa02c9940657a9b5a78e0` that `@libmorpheus/data` downloads.
`tools/gener-latin-corpus-manifest.tsv` gives the SHA-256 of 15 files: the 11
files of nouns and adjectives and the 4 files of verbs that the makefile of the
Latin stemlib concatenates, in its order.

Two of them, `vbs.irreg` and `vbs.latin.bas`, have since been corrected in this
repository, which holds the Latin sources. The index is prepared from the
published files, so that the data package obtains the same bytes;
`test/gener-latin-published-sources.cmake` undoes the corrections for the tests.

The index has 58,539 keys, 60,031 blocks, and 77,629 records. CI prepares it
twice, and freezes the SHA-256 of the prepared corpus (`4dffb5c0…`) and of the
index (`6fa62f92…`).

### Exceptions and patches

Six records have no stem, and `tools/gener-latin-corpus-exceptions.tsv` lists
them: the preparer skips them.

`tools/gener-latin-corpus-patches.tsv` corrects 313 lines, by the mechanism of
[gener-data-patches.md](gener-data-patches.md#mechanism):

| Lines | Correction | Evidence |
| ---: | --- | --- |
| 53 | The class of a record that names one that does not exist: *crater*, *onager*, *multicolor*, *paterfamilias*, *Abel*. | The correction that analysis has: [`latin-unknown-classes`](analysis-data-corrections.md#latin-unknown-classes). |
| 1 | `:no: ens_entis neut` is `:no:- ens_entis neut`: the stem of *ens* is empty. | [`latin-empty-stem`](analysis-data-corrections.md#latin-empty-stem). |
| 4 | *itur*, *eatur*, *ibitur*, *iretur* are not for compounds only. | [`latin-mislabeled-records`](analysis-data-corrections.md#latin-mislabeled-records). |
| 2 | *expors* with the genitive *expordis* and *merces* with *mercidis* are left out. *merces, mercedis* has another record. | They are left out of analysis too. |
| 6 | *prodero*, *proderis*… are verb forms (`:vb:`), not words without inflection (`:wd:`). | The other tenses of *prosum*, in the same block. |
| 3 | A supine `/ityp`, left by the extraction from the dictionary, under *cubo*, *ingemisco* and *prosilio*, is left out. | The slash. *cubo* has `cubit` in another record. |
| 2 | The adverbs *dispergo* and *dispargo* are left out. | The dictionary has only the verb, of which the extraction misread the entry. |
| 5 | `vbs.latin.bas`: `:de:` for `:vs:` or the reverse (*eneco*, *explicui*, *silio*), and a class that does not exist (*necatum*, *subreptum*). | The tag that the class takes everywhere else. This repository has corrected its own copy in the same way. |
| 69 | The class of 63 other records (*Antagoras*, *Adiatorix*, *progener*), `:wd:` for four whole forms (*nostras*, *sion*), and two records with a stray word. | [`latin-unread-entries`](analysis-data-corrections.md#latin-unread-entries), and the headword of the others. |
| 5 | *Herbesus* takes its headword, and *Arista.rete* loses its point. `L.junius` and `Sex.aurelius` are left out: *Iunius* and *Aurelius* have their own records. | The same. |
| 23 | The gender of *compos*, *lis*, *cancer*…, and misspelled labels: `poet`, `syncop`, `fut perf`. | [`latin-lost-labels`](analysis-data-corrections.md#latin-lost-labels). |
| 6 | *Academicus*, *Cyclops*, *Epicureus*, and *Quiris* now have their singular, and the adjectives *Stoicus* and *Vestalis* their other genders: the label `is_group` only gave the plural. | The rule of the [Greek patches](gener-data-patches.md#current-patches). |
| 3 | The *e* of *abies*, *aries*, and *paries*, long in the nominative alone, and the gender of *aries*. | [`latin-short-cases`](analysis-data-corrections.md#latin-short-cases). |
| 131 | The labels of *fero*, *fio*, *inquam*, and *ite*; *animal* and the other neuters in -*al* and -*ar*; the compounds of *eo*; *vis*, *pes*, *os*, *idem*, *uter*; *natus*; the names with an HTML entity; the words that only false compounds named. | [`latin-wrong-records`](analysis-data-corrections.md#latin-wrong-records). |

## The preparation

`morpheus_gener_source_preparer --language latin` prepares the sources, and
`morpheus_gener_index_builder --language latin` writes the index, whose header
has the language 2 ([gener-index-format.md](gener-index-format.md)). The
preparer does what it does for Greek, derivations, default principal parts and
[compound-only records](gener-derivations.md#compound-only-records) included,
with these differences:

- **The perfect in *v*.** The makefile of the Latin stemlib rewrites
  `:vs:peti_v perfstem` as `:vs:pet ivperf` before it indexes the verbs, and so
  does the preparer. The class `ivperf` also has the contracted forms: *petisti*,
  *petisse*. A vowel after a quantity mark (`qui^e_v`) is left as it is, as the
  makefile leaves it.
- **No Greek sounds.** A derivation only adds its suffix: no reduplication,
  augment, breathing, or contraction.
- **Two stems for one part.** Where a derivation table has two rows for a part,
  Greek keeps the historical expansion, which takes the first. In Latin, both make
  a record, as analysis reads both: `ire_vb` gives *munio* the perfects *munivit*
  and *muniit*.
- `--historical` is refused: no Latin index was ever made by the historical
  `do_conj` "full" mode.

## The names of the lemmas

**Homographs.** The data number them: `dico#1` is *dicare*, and `dico#2`
*dicere*. A request for a name without a number returns the forms of the lemma
of that name, if any, and of all its homographs, each under its own lemma:
`dico` gives those of both verbs, and `amicus` those of the noun, `amicus`, and
of the adjective, `amicus#1`. `dico#2` gives those of *dicere* alone. Nine lemmas
have their number without the mark, as `caro2`, and are found in the same way.
The bare name and a number sometimes hold the same word twice (`capio` and
`capio#1`, both *capere*): their forms then come twice, under each lemma, as
analysis reads them. Greek has the same rule.

**Compounds.** Analysis removes the preverb, and names the compound by the list
`stemsrc/vbs.cmp.ml`: `con-facio` is `conficio`. Generation reads the same list.
A compound that is not there has the name that analysis makes up, `re-eo#1` for
instance, which a request may give with its hyphen or without.

The packages correct this list
([`latin-compound-verbs`](analysis-data-corrections.md#latin-compound-verbs)). What
follows concerns the data as published, which generation also accepts.

Analysis does not find every entry of the published list. It searches it by
bisection, while the list is not in order, and it stops at the first of two names
for one verb. It
reads *effodit* under `ex-fodio`, *redeunt* under `re-eo#1`, and *reveretur* under
*reverendus*. Generation finds `effodio`, `redeo`, and `revereor`, and gives them
the forms under the name that was asked.

The published list has 960 entries, and 338 of them name a word that is no verb and that
only begins with the letters of a preverb: *senator* as `se-nato`, *auris* as
`a-uro`. Analysis then reads *senatat* as a form of *senator*. Generation leaves
these entries out: *senator* has the forms of a noun. An entry is taken for a
verb when the index has a verb of that name, or, when the index does not have
the name, when it ends as Latin verbs are cited (-*o*, -*or*, -*m*, -*t*, -*tur*,
-*i*, -*re*). This rule has two flaws, which the correction does not have:

- eighteen other words that are no verbs have such an ending, and are conjugated,
  as analysis does: *aliquando*, *immerito*, *improviso*, *extremo*, *concolor*,
  *semet*;
- a few verbs are in the list only under the name of a noun, and cannot be asked
  for: *desponso* (`desponsor`), *transito* (`transitor`).

**Stems that compounds change.** The data mark `no_comp` the stems of the simple
verb that its compounds replace (*caedo*, but *incido*; *dedi*, but *abdidi*). The
engine reads this key as "no comparison", so that analysis accepts *abdedit* too,
and the charters of Tuscia write *tradedisse*. Generation returns these forms with
the other spellings of the compound, which
`MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS` leaves out, except in the compounds
that keep the simple verb: those of *circum*, *ante* and *super* (*circumdedi*), and,
for the other stems than the perfect, those whose name keeps it (*percaedo*,
*supergredior*).

**The active perfect of deponents.** Analysis reads *causavi* under *causor*,
because the perfect stem of a deponent has no mark, and late texts have such forms:
*causavi*, *recordavimus*, *testificaverunt*. Generation returns them, with the
active voice. Other active forms, such as *sequunt*, come where the data give the
verb an active stem.

## The spelling of the preverbs

A compound has the forms that join its preverb as its name does, and those of the
other spellings that analysis reads: for `affero`, *affert*, *attulit*, *allatum*,
and *adfert*, *adtulit*, *adlatum*. The latter are
[preverb variants](public-api.md#compound-verbs), which
`MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS` leaves out. The result does not
put them after the others, since its order is that of the forms, and no flag is
proper to them: to tell them apart, compare the two requests. A verb that has
stems of its own in the index, as *asto*, keeps the spellings that these give.

Each spelling goes through the rule by which analysis recognizes a preverb
(`CombPbStemL()` in `preverb2.c`): generation writes none that analysis would
not read. Analysis also reads spellings that no one writes, *reit* as *redit* and
*traitum* as *transitum*: they are among the other spellings. A verb takes one
preverb, since analysis reads no more.

## What is left out

- **The movable nu** that the Greek index adds to some endings, and that the
  published Latin one also has by mistake (*sin* under *si*).
- **Enclitics**: *virumque* is not a form of *vir*.

## Where the data are wrong

The first version of the index shared the errors of the analysis data: of the
3,401 forms of the [reference paradigms](#measures), 137 had a wrong label or were
missing, and some forms did not exist. Three
[corrections of the analysis data](analysis-data-corrections.md#latin-ending-tables)
and the patches above repair them. One form keeps a label that a grammar would
not give it: *fieri*, which is passive, as its ending is.

**Take the corrected data with this index**, as the packages do. Generation reads
the endings in the data: with the data as published (`--no-corrections`), it has
neither *amator* nor *audaci*, and analysis does not read all the forms that the
corrected records give.

A record is skipped, and counted, when its class has no table of endings: 34
over the whole lexicon, `ior_ius_comp` under *bonus* for one.

## Measures

**Reference paradigms.** `test/latin-generation-paradigms.tsv` has 3,401 forms of
58 lemmas, of every declension and conjugation, written after Allen and
Greenough's *New Latin Grammar* and not after the output of the generator. With the
corrected data, generation gives them all. The test `latin_generation` requires
each of them, and requires that analysis read every form of these lemmas.

**From the form to the lemma.** The names of the index and those of the published
list of compounds, 58,988 in all, give 5,412,683 forms. Analysis
reads 5,410,936 of them (99.97 %) under the same lemma, its hyphens apart, with
the same features. The 1,747 others are all known:

| Forms | Lemma | Reason |
| ---: | --- | --- |
| 1,636 | *revorto* | Analysis gives its forms the name *reverto*, the other name of the verb in the list. |
| 72 | *similis*, *primus* | Two records differ only by the degree that they give the superlative; analysis keeps one of them. |
| 39 | 7 others | A name with a point (`L.junius`), or a spelling that analysis gives to a commoner word (*Dites*). |

These figures are those of data 0.5.0, but for the choice of *reverto*. The names with a point,
and 62 of the names without a form, have been corrected since. Native release 0.11.0 gives
about 2 % fewer records: a compound no longer repeats a form of its own records whose stem
the data write with a hyphen (`ab-solv`). Nearly all the records left out had the flag
`has-preverb`, and the one that stays does not. So the flag does not tell the compounds: 844
of them have it on no form.

185 names have no form: their class has no table of endings, or they are those
that the published list of compounds gives to no verb.

**From the text to the lemma.** The words of annotated corpora, each taken once,
were analyzed, and each reading looked for among the forms of its lemma:

| Corpus | Words read | Words with a generated reading | Readings generated |
| --- | ---: | ---: | ---: |
| Caesar, *De bello Gallico* | 6,151 | 100.00 % | 100.00 % |
| Cicero, *Ad Atticum*, *De officiis* | 10,362 | 100.00 % | 100.00 % |
| Latin Dependency Treebank, without Caesar | 18,987 | 99.99 % | 99.99 % |
| UD Latin-ITTB, Thomas Aquinas | 17,684 | 100.00 % | 100.00 % |
| UD Latin-LLCT, charters of Tuscia | 4,275 | 100.00 % | 99.99 % |
| UD Latin-UDante, Dante | 10,718 | 100.00 % | 100.00 % |
| UD Latin-CIRCSE, Seneca, Tacitus, and others | 10,115 | 100.00 % | 100.00 % |

The five last are the [corpora](latin-annotated-corpora.md#the-corpora) of the Latin
research, at the same revisions. They were opened once the rules of generation were
settled, and gave 99.38 to 99.65 % with the data of then. They are no longer unseen:
the effect of the three corrections was measured on them, and decided a few
cases. Seven readings of 233,718 are still missing: *Cyclops*, *Iesu*, *complexa*
under `con-flexo`, and *perplexa* under `per-flexo`. These figures compare generation with
analysis: they do not say whether analysis is right.

## Report to the publishers

The patches above, and the errors of the ending tables, have not been reported to
Perseids or Perseus.
