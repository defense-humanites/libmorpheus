<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Generation data patches

The generation corpus is read from the pinned Alpheios stem sources
([gener-corpus.md](gener-corpus.md)). A few of their lines cannot be read as
written. `tools/gener-corpus-exceptions.tsv` records them as observations, and
the preparer skips them. When the intended reading is clear, or can be argued
from the neighbouring records, a **data patch** corrects the line instead.
Patches are listed in `tools/gener-corpus-patches.tsv` and documented here,
with the evidence for each and how firm it is. Those of the Latin corpus are in
`tools/gener-latin-corpus-patches.tsv`, with the same mechanism, and in
[Latin generation](gener-latin.md#exceptions-and-patches).

## Mechanism

Each patch has four tab-separated fields:

- the source path, relative to the stemlib root of the language;
- the one-based line number;
- the SHA-256 of the trimmed source line;
- the line that replaces it, or the lines, separated by ` || `.

The preparer (`--patches MANIFEST`) applies a patch only after it has checked
the path, the line number and the fingerprint. It fails on a fingerprint
mismatch and on a patch that matches no line. While it loads the manifest, it
also rejects a patch out of source order (by path in byte order, then by
line), a second patch for the same line, and a replacement that is empty or
starts or ends with whitespace. A patch supersedes an exception recorded at
the same place, which must carry the same fingerprint. The exception stays in
its manifest, because it describes the upstream source; the patch decides how
this project reads it.

The preparer's options (`--exceptions`, `--patches`, `--historical`) may come
in any order, each at most once. `--historical` reproduces the historical
preparation, which read the sources unpatched, so the preparer refuses to
combine it with `--patches`.

Patches change what the generation index contains, and only that:

- the analysis indices that Alpheios publishes (`steminds/`) are not
  rebuilt (another list [corrects them](analysis-data-corrections.md));
- the stem sources are not modified on disk;
- nothing from the sources is redistributed beyond the corrected lines that
  the manifest itself holds.

The data package embeds the same manifest (`internal/gener-manifest.js`,
checked byte for byte by `gener_corpus_manifest`) and applies it when it
prepares `gener.index`. `--historical`, without patches, reproduces the
historical index (`5aa76d8c…`).

## Current patches

There are 288 patches. 105 give a record the labels that it lacks, as
[`lost-labels`](analysis-data-corrections.md#lost-labels) does: 45 lines `@` that lose
the gender of the record before them, ten forms of ναῦς without a gender, the two lines
of κεφαλῆφιν, which the index of analysis has feminine and genitive, and 48 misspelled
labels. Fifty others correct entries that analysis never found, as
[`unread-entries`](analysis-data-corrections.md#unread-entries) does: a misspelled
class, a stem cut in the wrong place, `:no:` for a whole form (`:wd:`), several numbers
in one record, a Greek letter, a stray `:le:`, or the breathings of a double rho. Two of
these take out a record that another one repeats with its right spelling. Three more only
tidy a record that already gave the right forms: `sg … pl` in ᾐδέατε
(`stemsrc/vbs.irreg:1283`), `mid … act` in the future infinitive of οἶδα (`:1269`), and
two records on one line for σῴζω (`stemsrc/vbs.simp.ml:22881`).

45 take the label `is_group` out of the records of 39 headwords. The source gives it to
peoples, families, schools, and gods who come in number, and a record that has it and no
number only gives the plural. But these headwords are singulars, as Σάτυρος, Στωϊκός, or
Νεαπολίτης, and generation never gave them: the paradigm of Σάτυρος lacked Σάτυρος.
Analysis reads their singular, since its index does not have this label. The rule is only
this: the headword is a singular nominative that analysis reads, and that no record
generates, or an adjective of which no record generates the feminine singular (Λιμναῖος). The label stays on plural headwords (Νύμφαι, Ἡρακλεΐδαι, Διόσκουροι), on the
lemmas whose singular another record gives (Ῥωμαῖος, Περσείδης), and on the records with
a number of their own. The plurals of the 39 headwords no longer have the flag
`group-name`, as in analysis.

76 correct 47 headwords without their breathing, or with a misplaced or stray mark, and
seven single records, as [`wrong-headwords`](analysis-data-corrections.md#wrong-headwords) does.

Five correct a record that analysis also reads wrongly,
and give it the correction that the
[analysis data](analysis-data-corrections.md#mislabeled-records) have, with its
evidence:

| Source | Original | Patched |
| --- | --- | --- |
| `stemsrc/lsj.nom:152675` (καυχός) | `:le:xalko/s` | `:le:kauxo/s` |
| `stemsrc/nom.irreg:606` (ναῦς) | `:wd:new/n irreg_decl3 attic gen pl` | `:wd:new=n irreg_decl3 fem attic gen pl` |
| `stemsrc/nom.irreg:1394` (τις) | `:wd:a)/ssa indef_pron enclitic neut nom acc pl epic` | `:wd:a)/ssa indef_pron neut nom acc pl epic` |
| `stemsrc/nom.irreg:1395` (τις) | `:wd:a)/tta indef_pron enclitic neut nom acc pl epic` | `:wd:a)/tta indef_pron neut nom acc pl attic` |
| `stemsrc/vbs.irreg:18` (εἰμί) | `:vb:e)a_si irreg_mi pres ind act pl enclitic 3rd epic` | `:vb:e)/a_si irreg_mi pres ind act pl 3rd epic` |

Four others correct `invalid_derivation` exceptions of the corpus
([gener-derivations.md](gener-derivations.md#invalid-source-records)). Their
evidence is first the reading that the Alpheios analysis index
(`steminds/vbind`) gives the same stem: the historical analysis build parsed
some of these lines more leniently than the generation preparer does. A patch
needs that index, or an identical record elsewhere in the sources, to give the patched
reading.

| Source | Original | Patched | Reason and evidence |
| --- | --- | --- | --- |
| `stemsrc/nom.proper:7941` (Ἀμμάτας) | `:de:*)ammat as_a masc stem_acc` | `:no:*)ammat as_a masc stem_acc` | `as_a` is a noun declension, not a derivation type. The same record is in `nom.proper:3864` as `:no:`. |
| `stemsrc/vbs.simp.ml:3928` (βεβόλημαι) | `:de:bol e_stem,epic` | `:de:bol e_stem epic` | The comma joins the key `epic` to the derivation type. Analysis reads `bebolh :bebo/lhmai:perfp_vow:e_stem:epic`. |
| `stemsrc/vbs.simp.ml:9214` (ἔχω) | `:de:e)x  reg_conj,syll_aug` | `:de:e)x reg_conj syll_aug` | The comma joins the key `syll_aug` to the derivation type. Analysis reads `e)x :e)/xw:w_stem:reg_conj:syll_augment`. |
| `stemsrc/vbs.simp.ml:25428` (φράσσω) | `:de:farg numi,poetic` | `:de:farg numi poetic` | The comma joins the key `poetic` to the derivation type. Analysis reads `fargn :fra/ssw:umi_pr:numi:poetic`. |

The three other `invalid_derivation` lines are left as they are, and give no form. Until
data 0.5.0, a patch read each of them in the way that needed the smallest change, but
analysis did not know the forms that they added:

- `stemsrc/vbs.simp.ml:6272`: `:de:dein ew late`, under δινεύω. `ew` names no type of
  derivation. The patch read `ew_denom`. Neither δεινέω nor δεινεύω is in the LSJ.
- `:15142`: `:de: melitt ow_denom`, under μελιτόομαι. The space empties the stem. Analysis
  only knows `melit` under this lemma.
- `:22130`: `:de:sten w_stem mp`, under στείνω. `w_stem` is not a type of derivation, and
  analysis has the stem `sten` under στένω.

## Effect

The five records of the first table add one lemma, καυχός, whose forms were under χαλκός, and
no record. The four patches of `invalid_derivation` lines add the lemma βεβόλημαι and 757 generated
forms. They change nothing else and add no
skipped record. The Ἀμμάτας block becomes identical to its correct twin and is
merged with it. Its stem class has no ending table in the data as published, so
its single record is skipped there; the
[corrections of the analysis data](analysis-data-corrections.md) add the table.

| Lemma | Forms before | After | Restored |
| --- | ---: | ---: | --- |
| ἔχω | 3,518 | 3,899 | the present system: ἔχω, εἶχον, ἔχεσκον… |
| φράσσω | 2,310 | 2,610 | the poetic present φάργνυμι |
| βεβόλημαι | — | 76 | the epic perfect, absent until now |

The corpus test now requires ἔχω to gain exactly its four present and
imperfect records against the historical, unpatched preparation.

The 53 patches of `unread-entries` give a paradigm to 36 lemmas that had none, such as ἀλάλυγξ or
ἀγλαόπαις, and complete a few more, such as Ἀκτορίων, whose singular was missing. The
index has one lemma less, `:le:a(liei/a`. Analysis reads back every form that they add.

The 105 patches of `lost-labels` change the paradigms of 49 lemmas. With the `exhaustive`
option, they take out 1,877 forms: those of λιπάω that are not Attic (1,443), the
superlatives of superlatives (320), the masculines and feminines of κτέρεα or τηλικοῦτος,
the wrong tenses of ἔχω and ἀμπέχω. They add eight, most of them for the accent:
ἱπποχάρμαι instead of ἱππόχαρμαι. Analysis reads them all back but ἠμπέσχεν, since it knows
this verb form only as the source writes it, without the final nu. The index has seven
records less, the Doric, Aeolic, and Ionic derivations of λιπάω.

The 76 patches of `wrong-headwords` rename 24 lemmas, whose forms are the same but for the
breathing, and take out 23 others that repeated a lemma with its right spelling. The index
has 25 lemmas less, since Αἶνος and Ἀννίβας were there twice.

The 45 patches of `is_group` add 951 forms, with the `exhaustive` option, and take none
out. Analysis reads them all back.

## Upstream report

The Alpheios sources are licensed under CC BY-SA 3.0 US, and their licence
adds: "You must offer Perseus any modifications you make." This project reads
that as making the modifications available: the manifest, which holds every
corrected line, and this document, which gives the reasons, are public in the
libmorpheus repository. Telling the Alpheios project or Perseus about them is
welcome but not required. The text below is ready for that, as an issue on
`alpheios-project/morpheus` or a message to Perseus.

> **Seven unreadable `:de:` lines in the Greek stem sources**
>
> While preparing a generation index from `stemlib/Greek/stemsrc` (commit
> pinned by libmorpheus), seven derivation lines cannot be parsed as written.
> The analysis index reads some of them leniently, but the generation tools
> reject all seven:
>
> - `nom.proper:7941`: `:de:*)ammat as_a masc stem_acc` should be a `:no:` record,
>   like line 3864;
> - `vbs.simp.ml:3928`: `:de:bol e_stem,epic` → `:de:bol e_stem epic`;
> - `vbs.simp.ml:6272`: `:de:dein ew late` → `:de:dein ew_denom late`, unless
>   `dein` was meant as a spelling of δινεύω (`euw`) rather than of δινέω;
> - `vbs.simp.ml:9214`: `:de:e)x  reg_conj,syll_aug` → `:de:e)x reg_conj syll_aug`
>   (ἔχω's present stem);
> - `vbs.simp.ml:15142`: `:de: melitt ow_denom` → `:de:melitt ow_denom`;
> - `vbs.simp.ml:22130`: `:de:sten w_stem mp` → `:vs:sten w_stem mp`, unless the
>   stem was meant for στένω;
> - `vbs.simp.ml:25428`: `:de:farg numi,poetic` → `:de:farg numi poetic`.
>
> libmorpheus applies four of these corrections, and not those of lines 6272, 15142, and
> 22130 of `vbs.simp.ml`, when it prepares its generation index
> (`tools/gener-corpus-patches.tsv`, documented in
> `docs/gener-data-patches.md`) and will drop each one once the upstream
> source carries it.

The records of the analysis data are to be reported with the others of
[analysis-data-corrections.md](analysis-data-corrections.md).

Upstream status: available in this repository; not reported to Alpheios or
Perseus.

## Adding a patch

A patch corrects one line, keeps the source's content when the intent is not
certain, and comes with its reason and evidence in the table above.
Adding one takes these steps:

1. Add the line to `tools/gener-corpus-patches.tsv`, in source order; the
   preparer rejects a manifest out of order.
2. Copy the manifest into `GENER_CORPUS_PATCHES` in
   `bindings/js/data/internal/gener-manifest.js`.
3. Update the corpus digests and counts in `test/gener-corpus.cmake` and the
   pinned index digest wherever the tree pins it.
4. Add the patch to the upstream report.

When the upstream source changes, the fingerprint check fails and the patch
has to be reviewed again. Drop it if the source now carries the correction.
