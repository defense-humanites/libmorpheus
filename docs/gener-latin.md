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

The index has 58,529 keys, 60,020 blocks, and 77,068 records. CI prepares it
twice, and freezes the SHA-256 of the prepared corpus (`275908e6…`) and of the
index (`092e52ad…`).

### Exceptions and patches

Six records have no stem, and `tools/gener-latin-corpus-exceptions.tsv` lists
them: the preparer skips them.

`tools/gener-latin-corpus-patches.tsv` corrects 77 lines, by the mechanism of
[gener-data-patches.md](gener-data-patches.md#mechanism):

| Lines | Correction | Evidence |
| ---: | --- | --- |
| 53 | The class of a record that names one that does not exist: *crater*, *onager*, *multicolor*, *paterfamilias*, *Abel*. | The correction that analysis has: [`latin-unknown-classes`](analysis-data-corrections.md#latin-unknown-classes). |
| 1 | `:no: ens_entis neut` is `:no:- ens_entis neut`: the stem of *ens* is empty. | [`latin-empty-stem`](analysis-data-corrections.md#latin-empty-stem). |
| 4 | *itur*, *eatur*, *ibitur*, *iretur* are not for compounds only. | [`latin-mislabeled-records`](analysis-data-corrections.md#latin-mislabeled-records). |
| 3 | *expors* with the genitive *expordis*, *merces* with *mercidis*, and *Herbesus* without a class are left out. *merces, mercedis* has another record. | The first two are left out of analysis too. |
| 6 | *prodero*, *proderis*… are verb forms (`:vb:`), not words without inflection (`:wd:`). | The other tenses of *prosum*, in the same block. |
| 3 | A supine `/ityp`, left by the extraction from the dictionary, under *cubo*, *ingemisco* and *prosilio*, is left out. | The slash. *cubo* has `cubit` in another record. |
| 2 | The adverbs *dispergo* and *dispargo* are left out. | The dictionary has only the verb, of which the extraction misread the entry. |
| 5 | `vbs.latin.bas`: `:de:` for `:vs:` or the reverse (*eneco*, *explicui*, *silio*), and a class that does not exist (*necatum*, *subreptum*). | The tag that the class takes everywhere else. This repository has corrected its own copy in the same way. |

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
*dicere*. A request for a name that no lemma has returns the forms of all its
homographs, each under its own numbered lemma: `dico` gives those of both verbs.
`dico#2` gives those of *dicere* alone. Nine lemmas have their number without the
mark, as `caro2`, and are found in the same way. Where there is a lemma without a
number, the name is its own: `capio` does not give `capio#1`.

**Compounds.** Analysis removes the preverb, and names the compound by the list
`stemsrc/vbs.cmp.ml`: `con-facio` is `conficio`. Generation reads the same list.
A compound that is not there has the name that analysis makes up, `re-eo#1` for
instance, which a request may give with its hyphen or without.

Analysis does not find every entry. It searches the list by bisection, while the
list is not in order, and it stops at the first of two names for one verb. It
reads *effodit* under `ex-fodio`, *redeunt* under `re-eo#1`, and *reveretur* under
*reverendus*. Generation finds `effodio`, `redeo`, and `revereor`, and gives them
the forms under the name that was asked.

The list has 960 entries, and 338 of them name a word that is no verb and that
only begins with the letters of a preverb: *senator* as `se-nato`, *auris* as
`a-uro`. Analysis then reads *senatat* as a form of *senator*. Generation leaves
these entries out: *senator* has the forms of a noun. An entry is taken for a
verb when the index has a verb of that name, or, when the index does not have
the name, when it ends as Latin verbs are cited (-*o*, -*or*, -*m*, -*t*, -*tur*,
-*i*, -*re*). This rule has two flaws:

- eighteen other words that are no verbs have such an ending, and are conjugated,
  as analysis does: *aliquando*, *immerito*, *improviso*, *extremo*, *concolor*,
  *semet*;
- a few verbs are in the list only under the name of a noun, and cannot be asked
  for: *desponso* (`desponsor`), *transito* (`transitor`).

**Stems that compounds change.** The data mark `no_comp` the stems of the simple
verb that its compounds replace (*caedo*, but *incido*; *dedi*, but *abdidi*). The
engine reads this key as "no comparison", so that analysis accepts *abdedit* too.
Generation follows the intention of the mark, except in the compounds that keep
the simple verb: those of *circum*, *ante* and *super* (*circumdedi*), and, for the
other stems than the perfect, those whose name keeps it (*percaedo*,
*supergradior*).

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
not read. Three rules are its own:

- *redeo* and *prodeo* have no form in *ree-* or *proe-*;
- *trans* before *eo* is never *tra-*: analysis reads *traitum* as *transitum*,
  but no one writes it;
- a verb takes one preverb. Analysis reads no more.

## What is left out

- **The active perfect of deponents.** Analysis reads *iuravit* under *juror*,
  because the perfect stem of a deponent has no mark. Generation does not give
  it. Other active forms, such as *sequunt*, come where the data give the verb an
  active stem.
- **The movable nu** that the Greek index adds to some endings, and that the
  Latin one also has by mistake (*sin* under *si*).
- **Enclitics**: *virumque* is not a form of *vir*.

## Where the data are wrong

Analysis shares these errors, which generation returns as they are.
`test/latin-generation-gaps.tsv` lists the 137 forms, of the 3,401 of the
[reference paradigms](#measures), that are missing for such a reason:

- **The label is wrong.** *ferrem* has no mood, *fiebam* and *fierem* have no
  tense, *fieri* is passive, the imperative *ite* is singular, and the supine is a
  neuter noun. With a filter on these features, the forms do not come.
- **The form is missing.** The future imperatives in -*tor* (*amator*,
  *amantor*); the passives *audire* and *partire*, for which the tables have
  *audiere* and *partiere*, and *ferre*; the vocative of *consul*, *manus*, *res*,
  and others; the dative *manu* and the accusative *cornu*; the ablative *vi*; the
  feminine *acris*; *animali* and *animalia*, which are only under *animalis*.
- **The form does not exist.** *ferreretur*, *tegiotote*, *tegitunto*, and the
  forms of the third conjugation that the data give *redeo* (*rediebam*).
- **The analysis index lacks records** that the patches above restore:
  *explicui*, which analysis reads under the name *explicate*, *subreptum* under
  *surripio*, and *prodero*, which it reads under `pro-sum#1`.

A record is skipped, and counted, when its class has no table of endings: 99
over the whole lexicon, `ior_ius_comp` under *bonus* for one.

## Measures

**Reference paradigms.** `test/latin-generation-paradigms.tsv` has 3,401 forms of
58 lemmas, of every declension and conjugation, written after Allen and
Greenough's *New Latin Grammar* and not after the output of the generator.
Generation gives 3,264 of them. Analysis does not read the 137 others either, at
least not with that label. The test `latin_generation` requires each form, and
refuses that one of the 137 comes back unnoticed.

**From the form to the lemma.** The names of the index and those of the list of
compounds, 58,988 in all, give 5,406,091 forms with the corrected data. Analysis
reads 5,398,497 of them (99.86 %) under the same lemma, its hyphens apart, with
the same features. The 7,594 others are all known:

| Forms | Lemma | Reason |
| ---: | --- | --- |
| 7,118 | 14 compounds, such as *redeo*, *reverto*, *effodio* | Analysis reads them under another name, since it does not reach their entry in the list. |
| 326 | *surripio*, *explico*, *prosum* | The records that the analysis index lacks, and the forms of *explico* that it gives to *explicate*. |
| 74 | *similis*, *primus* | Two records differ only by the degree that they give the superlative; analysis keeps one of them. |
| 76 | 11 others | A stem with an HTML entity (`Cu&sect;rtius`), a name with a point (`L.junius`), or a spelling that analysis gives to a commoner word (*Dites*). |

177 names have no form: their class has no table of endings, or they are those
that the list of compounds gives to no verb.

**From the text to the lemma.** The words of annotated corpora, each taken once,
were analyzed, and each reading looked for among the forms of its lemma:

| Corpus | Words read | Words with a generated reading | Readings generated |
| --- | ---: | ---: | ---: |
| Caesar, *De bello Gallico* | 6,151 | 100.00 % | 99.63 % |
| Cicero, *Ad Atticum*, *De officiis* | 10,360 | 99.99 % | 99.55 % |
| Latin Dependency Treebank, without Caesar | 18,984 | 99.96 % | 99.65 % |
| UD Latin-ITTB, Thomas Aquinas | 17,680 | 99.97 % | 99.63 % |
| UD Latin-LLCT, charters of Tuscia | 4,281 | 99.70 % | 99.38 % |
| UD Latin-UDante, Dante | 10,720 | 99.93 % | 99.62 % |
| UD Latin-CIRCSE, Seneca, Tacitus, and others | 10,112 | 99.91 % | 99.56 % |

The rules were written with the first two at hand. The five others were opened
once, when the rules were settled, and nothing was changed after them; they are
the [corpora](latin-annotated-corpora.md#the-corpora) of the Latin research, at the
same revisions. Nearly all the readings that are missing are those of the words
that analysis takes for compound verbs (*aures* as a form of `a-uro`), and of the
active perfect of deponents. These figures compare generation with analysis: they
do not say whether analysis is right.

## Report to the publishers

The patches above have not been reported to Perseids or Perseus.
