<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Analysis data corrections

`@libmorpheus/data` and the Python package download the Greek data of Alpheios and
the Greek and Latin data of Perseids, each at a pinned revision. A few errors in
them have a certain correction, which the packages apply before they write the
files. Only such errors belong here: a class
not declared, a misspelled key, a file out of order. New vocabulary does not.

[Generation data patches](gener-data-patches.md) are another list, for the sources
from which the generation index is prepared. These corrections work on the
compiled files that analysis reads. A record that is wrong in both is corrected
in both lists, so that the forms generated are still those that analysis reads: take the
corrected data with the index.

## Mechanism

The packages hold rules, digests, and the few entries that they correct, and no
file of linguistic data ([redistribution gate](stemlib-redistribution.md)). The rules read the files of the
archive that the command has just downloaded and verified. This archive is the
whole Alpheios repository, so that it also holds sources that `dist/` leaves out.

| | JavaScript | Python |
| --- | --- | --- |
| The rules | `bindings/js/data/internal/analysis-corrections.js` | `bindings/python/src/libmorpheus/_corrections.py` |
| The digests | `corrections`, in `internal/data-manifest.js` | `Corrections`, in `_manifest.py` |

The digests of what the rules read and of what they write are both pinned. If
Alpheios changes a source, or if a rule goes wrong, the acquisition fails and
leaves nothing behind. Both languages are tested against the same digests, and so
write the same bytes; `python_package_metadata` checks that the pins are the same.

The receipt, `MORPHEUS-DATA.json`, records them under `corrections`: their names,
and the number and the digest of the files that they change or add. `files` is
still the tree as published, and `subset` is what was written. With `--manifest`,
`stemlib-manifest.json` names them too. To cite corrected data, give their names
with the revision: "Alpheios, revision `4632415`, with the corrections
`undeclared-classes`, `compound-verbs`, `mislabeled-records`, `unread-entries`,
`lost-labels`, `wrong-headwords`, and `future-perfect-participles` of libmorpheus".

The command writes the data as published, and the receipt has `null`, with
`--no-corrections`, in JavaScript `corrections: false`, and in Python
`corrections=False`. The data are also as published where they come from the
submodule: from `tools/prepare-runtime-data.sh`, and in the container image. The
generation index always has its patches. With data as published, generation
therefore gives a few forms that analysis reads otherwise: καυχός, whose forms are
still read under χαλκός, the Attic νεῶν, ἔασι, ἄττα, and ἄσσα. In Latin, the
difference is larger ([Latin generation](gener-latin.md#where-the-data-are-wrong)).

## `undeclared-classes`

**The error.** 109 records, of 98 nouns, name an inflection class that
`rule_files/stemtypes.table` does not declare: `as_a`, `aCs_a`, `hs_h`, `i_iou`,
`wCs_w`, or `wn_nos_irr`. The endings of these classes exist in
`endtables/source/`, but no table was compiled from them. The indexer dropped the
class from the records, which have no analysis.

**The correction** declares them, with the numbers that Alpheios gave them in
August 2026, and does what its build would then have done:

| File, under `Greek/` | Change |
| --- | --- |
| `rule_files/stemtypes.table` | six lines, after the first two |
| `endtables/out/` | the six tables, compiled from `endtables/source/` and, for `wn_nos_irr`, `endtables/basics/decl3.end` |
| `endtables/indices/nendind` | the classes, beside each of their endings |
| `steminds/nomind` | the class put back in 110 entries, as `stemsrc/` gives it |
| `steminds/nomind.lindex` | computed again: it holds offsets into `nomind` |

**Evidence.** The files are the same, byte for byte, as those that the program of
Alpheios builds from its own sources once the six lines are added, but for
`nomind.lindex`. That one has the same keys and offsets; the original also keeps a
few leftover bytes after the short keys, where this one has zeros.

That build also gives three other tables back changed: `evw_pr.out` and
`perfp_un.out`, whose accents differ and which would cost 35 words, and
`hs_ou.out`, with the same records in wider columns. They are left as published.

**Status**: confirmed. Alpheios declared the same classes in August 2026, at a
revision that this project does not use
([comparison](alpheios-revision-comparison.md)).

**Effect**, over the 1,228,287 Greek words of the
[coverage corpora](corpus-coverage.md):

- 348 words gain their first analysis, and 555 the lemma that the annotators chose;
- no word loses an analysis, a lemma, or a reading;
- some gain a reading that the sentence does not want. βασιλεύς has a late record
  in `as_a`, which makes βασιλέα a genitive and a vocative too, and βασιλέας a
  nominative singular, all three marked `late`. Of the 304 words that change in the
  two Greek treebanks of Universal Dependencies, 112 are these two, always
  accusative there;
- generation, with its index unchanged, reads 108 of the 109 records, all of which it
  skipped: 70 nouns had no form, Ἀπόλλων among them. Every form that it adds
  analyzes back to its lemma.

**Errors of the source that now show.** The correction gives these records the
endings that Alpheios wrote for their classes. It does not correct those endings,
nor the records:

- `as_a.end` has a short vocative in -α, where these nouns have a long one. The
  accent of 25 vocatives is therefore misplaced: generation gives Σένεκα, and
  Σενέκα is only read as a genitive.
- The stem of Λυσανδρίδας is `*lusandr`. Generation gives it Λυσάνδρας, and
  Λυσάνδρα is also read as a form of it. Λυσανδρίδας itself has no analysis.

## `compound-verbs`

**The error.** Analysis finds ἐξέδειρε as ἐκ and δέρω, and looks up `e)k-de/rw` in
`stemsrc/vbs.cmp.ml`, which names the compound: `e)kde/rw`. When the list does not
give the name, the lemma stays `e)k-de/rw`. The engine searches the list by
halves, so it must be in order, and 28 of its 19,642 lines are not. The search
missed 38 verbs, among them παρεμβάλλω, ἐκδέω, ἐκδέρω, and ἀποκαίω.

Two other faults of the same list also hide a name:

- 20 lines misspell the simple verb, which therefore never matches: `e)k-a)gi/zw`,
  with a smooth breathing, for ἁγίζω, or `su/n-geloiaz/w`;
- 11 keys are there twice, with two names, and the search returns one or the
  other by chance.

**The correction** writes the list in order, each line once, with the 20 keys
spelled as the index of verbs spells the simple verb. Of two names for a key, it
keeps the one that the search used to return, but for two, which named another
verb: `e)n-ce/w` is ἐγξέω, not ἐγξύω, and `su/n,e)k-boa/w` is συνεκβοάω, not
συνεκβοηθέω. Two lines that the search did not find are left out, for they would
give their name a second paradigm, which is wrong: `su/n,para/,kata/-ka/qhmai`, with
κατα- twice in συμπαρακάθημαι, and `e)k-kuno/w`, with forms in -όω for ἐκκυνέω.

**Evidence.** Replayed on the new list, the search finds every key. Of the keys
corrected, each one differs from a verb of `steminds/vbind` by its diacritics or
its number alone, and the corrected key was not in the list. Lines whose corrected
key was already there are left alone, and so are the 143 that name a verb unknown
to the index.

**Status**: confirmed. The list is in order in the Alpheios revision of August
2026, which also corrects 11 of the keys.

**Effect**: in the coverage corpora, 60 words have the name of their compound in
place of a lemma with a hyphen, and 30 of them gain the lemma that the annotators
chose, παρεμβάλλω for most. Generation, which uses the same list, gives a paradigm
to verbs that it refused, such as ἀποκαίω and παρεμβάλλω.

## `mislabeled-records`

| Record, at the pinned revision | Correction | Evidence |
| --- | --- | --- |
| `stemsrc/nom.irreg:606`: νεών, the Attic genitive plural of ναῦς | νεῶν | The Ionic, Doric and poetic records have the circumflex. The treebanks have νεῶν as a form of ναῦς, and νεών as one of νεώς, the temple. |
| `stemsrc/lsj.nom:152675`: the stem `kaux` under χαλκός | under καυχός | The Perseids sources have the same record under καυχός. The stem of χαλκός is in `nom06`. |
| `stemsrc/nom.irreg:1394`: ἄσσα, enclitic | not enclitic | Smyth, *Greek Grammar*, § 181 b and § 334. |
| `stemsrc/nom.irreg:1395`: ἄττα, enclitic and epic | not enclitic, Attic | The same. ἄσσα is the Ionic and epic form (the record stays epic only). |
| `stemsrc/vbs.irreg:18`: ἔασι, enclitic | not enclitic, with its accent | Only the forms of εἰμί with two syllables are enclitic (§ 181 c). |
| `endtables/source/aor2_pass.end:10`: the subjunctives in -έω of the second aorist passive, without dialect | Ionic and epic | The Attic forms are contracted: φανῶσι, and not φανέωσι. The two lines before it are epic, and the first aorist gives λυθέω to the dialects only. |

**Evidence.** Corrected in the sources and built with the program of Alpheios, they
give the same `nomind`, `vbind` and `aor2_pass.out`, byte for byte. `vbind.lindex`
is computed again, as `nomind.lindex` is.

**Effect**, over the coverage corpora: νεῶν has its Attic reading, 201 times, and
νεών, 17 times, is no longer a form of ναῦς. φανέωσι and μιγέωσιν are no longer
ordinary Greek. No word loses an annotated lemma. The generation patches correct
the first five records too: ναῦς no longer gives νεών, nor εἰμί ἐασι without an
accent. The table of endings serves analysis and generation alike.

**Left out**, for want of certainty or because the result is not better:

- φῄς and ἔμμι are marked enclitic as well. Without the mark, their compounds take
  the accent of the simple verb, and σύμφης and πάρεμμι are lost;
- ἔμεν is also enclitic: ἐμέν, in the *Electra* of Sophocles (21), is only read so;
- φάθι without the mark would lose φαθί, which is also found;
- ἀβάω, under ἡβάω, has no dialect, and the LSJ only says "Aeol.(?)";
- `vbs.cmp.ml` makes ἐσχατίζω a compound of εἰς. Without that line, ἐσχατιῇ is also
  read as a verb εἰσ-χατίζω.

## `unread-entries`

**The error.** Some entries of the stem indices are never read, or have no class that
gives them an ending. The [data check](stemlib-data-check.md) lists them. 49 are
corrected here:

| Error | Entries | Correction |
| --- | ---: | --- |
| `2*xoαs`, the accusative plural Χοᾶς, has a Greek letter in its key. The search stops there, and misses the five lines after it: Χόες, Χοῦς, Χουσί, Χουσίν, Χοῶν | 1 | `2*xoas` |
| The class is misspelled, and the indexer dropped it: `gc_ggos` for `gc_gos` (24 nouns in -γξ), `hs_ous` for `hs_ou` (Ἀμπελίδης), `s_dis`, `wn_ons`, `os_h_no`, `os`, `hs_hs`, `w^s_w^n` | 31 | The class that is meant |
| The class does not exist, but another one gives the paradigm, with a longer or shorter stem: `pais_paidos` for the five compounds of παῖς (ἀγλαόπαις), `as_ados` (Ἀνιγριάδες), `wn_wnos` (ἀκανθίων), `wCn_wCnos` (Τυφῶν), `eis_entos` (Φυγαμοῦς) | 9 | `a)glaopai` in `s_dos`, and so on. Of Τυφῶν, only the nominative: another entry has the other cases |
| A whole form without the `2` of its key: Ὁνῶρεμ, Βεθήλ, Βεθῆλ, Χαλέβ | 4 | `2` before the key |
| Ἀκτορίων has `sg dual pl`, of which the engine only keeps the last | 1 | One entry for each number |
| `::le:a(liei/a`: a stray `le:` hides the lemma | 1 | `:a(liei/a` |
| A key has the breathings of a double rho, which the engine removes from the word: `*dor)r(axi` | 1 | `*dorraxi` |
| `ulk`, the perfect of the verbs in -ύλλω, has no class in `derivind` | 1 | `perf_act`, as in `ilk` and `elk` |

Five other keys with a double rho are left out, since the right key is already there,
and `illw` loses the first of its two declarations in `derivtypes.table`, which never
counted.

**Evidence.** For the misspelled classes, the source record still has the name, and
so has the generation index. Only one declared class both resembles that name and has
the paradigm that the lemma needs. For Σίλλων, whose genitive we have not found in a
text, `wn_ons` was read as `wn_onos` from the name alone.

**Effect.** 36 lemmas have an analysis for the first time, among them ἀλάλυγξ,
ἀγλαόπαις, and Βεθήλ. These words are rare: of the 63,492 distinct forms of
the Greek treebanks, three gain a reading (Χοῶν, χαλκίων, Ἀκανθίων), and none loses
one. The [generation patches](gener-data-patches.md#current-patches) correct the same
records, but for the perfects in -λκα: generation reads the sources of the derivations,
which patches do not cover. ἔσκυλκε is thus analyzed, and not generated.

**Left as they are**:

- entries whose lemma has all its forms from another record, and would have each reading
  twice: ἀνδρόσφιγξ, σφῆλυγξ, Θυμοχάρης, Γλισᾶς, `lex` for λέχομαι, `plinq` for
  πλινθόομαι;
- `prof` for προφάω and `e)neqous` for ἐνθουσιάζω, a derivation without the `3` of its
  key. With the `3`, they add false readings;
- `aor_2`, a second aorist of περαίνω that the LSJ does not have;
- `hs_entos` (Κλήμης, Κλήμεντος) and `is_ios` (Φρῦνις, Τέλλις), which would be new
  classes ([#287](https://github.com/defense-humanites/libmorpheus/issues/287));
- the optative of ἀνίημι, which `aor opt ind` loses. The stem of the record is `a)nies`,
  and would give ἀνιέσαιμι, not the ἀνέσαιμι of the *Iliad*.

## `lost-labels`

**The error.** 149 entries of the stem indices lack a label that their source gives them:

| Label | Entries | Why it is lost |
| --- | ---: | --- |
| A gender | 48 | A line `@` adds an ending or a dialect to the record before it, and inherits what a comma joins to its class, but not the gender when a space comes before it: `:no:xalk eus_ews suff_acc masc`, then `@ nom pl attic`. ναῦς has no gender in its Attic forms, whose lines do not give it |
| `apocope`, `dissimilation`, `unasp_preverb` | 57 | The indexer of Alpheios did not know them. The engine does: κάδ, ἀμβολή, τριχός |
| The cases of σαυτοῦ and αἰγίλωψ | 4 | The source has three, in a form that the indexer dropped |
| Any other | 40 | The source misspells it: `ioni`, `dimunitive`, `geog__name`, `stem_accc`, `impf`, `3sg` |

An entry without its gender has every gender of its class: χαλκῆς, the plural of χαλκεύς,
was also feminine. Without its person, ἠμπέσχε had none.

**The correction** adds the labels to the entry, and nothing else. An entry that has then
become the same as another one is there once.

**Evidence.** The labels are those of the source record. A misspelled one is taken for
the label of the engine that it resembles and that fits the word: `super` and `compar`,
on a stem in -τατ- or -τερ-, are `irreg_superl` and `irreg_comp`, since `superl` and
`comp` would add the suffix again. For the gender of ναῦς, the evidence is its other
records in the same file.

**Effect**, over the 63,492 distinct forms of the Greek treebanks: 70 change.

- No form gains a lemma, and none loses its last reading. 36 have fewer readings, most
  often because one now covers the other: νεῶν had one without a gender, and one with it.
- λιπεῖν and its compounds are no longer forms of λιπάω, but only of λείπω: the source
  has λιπάω `late Attic`, and this was an Ionic form.
- The readings of ἀναλῶσαι… as compounds of ἡλόω, "to nail", are now Doric, as the
  source has `a(l`. Those of ἀναλίσκω are the same.

**`apocope`, `dissimilation`, and `unasp_preverb` need native 0.11.0** (#289), and come with data
0.7.0. An earlier engine also gives them to the other readings of the word: τρίχα, "in three",
would have the dissimilation of θρίξ. With 0.11.0, over the 147,068 distinct forms of the
Greek corpora, 46 change, by this flag alone, and only in the readings of the entry that has it. Generation
already had these labels.

As for a verb whose preverb is in apocope (κάββαλε), a reading with `apocope` that names no
dialect is `homeric` when a request for analysis includes Homeric forms: ἀντολαί, κάδ, and even
ὡντινοῦν, which the source calls late. Without this option, it still names no dialect, and
generation never adds this one.

The [generation patches](gener-data-patches.md#current-patches) correct the records
themselves. The forms that only came from the lost labels are gone from both, such as
ἀφηλικεστατώτατος, the superlative of a superlative.

**Left as they are**:

- the Ionic stem of καθηγεμών, `kathgem`, for which the source writes `unasp_prev`: neither
  index has the label;
- the lines `@` of μέγας (`dual`, `pl`, `voc`) and those of τέσσαρες and its compounds
  (`end:rsi dat pl`), which follow a masculine or a neuter, and are for the three genders;
- the lines `@` for one ending and nothing else, as `@ end:ew` of Ἀΐδης. The index of
  analysis does not keep this limit, so the entry has the whole paradigm. With its gender, it
  would hide the more precise readings;
- the cases of Ῥαχήλ, Ἡσαῦ, Θεοφανῶ, and τοιουτουσί, where those of the source look
  incomplete or wrong; Παραύαιος, whose headword and label disagree on the accent;
- names of authors, regions, or months, and notes (`rarely`, `needs_accent`). A few
  resemble a label of the engine (`laconian`, `boeotian`, and `laconia`, `boeotia`), and
  are undecided;
- three records with two voices (φθίω, ὀπίζομαι, τέρσομαι), and those on which the source
  and the index disagree without a clear error: κλαυστός, κεφαλή, ἱερῇς, κατωτέρω, ἐρινύω.

## `wrong-headwords`

**The error.** Some Greek headwords have no breathing on their first vowel, or have it after
the capital, where the engine does not look (`*a)ttiki/wn`), or a stray grave accent. The
right spelling of the word does not find them, and generation gives forms that are not Greek.

**The correction**, of 55 entries:

- 24 headwords take their breathing, or its usual place: ἰσόδομος, ἰσόδουλος, ἰσοδρομέω,
  ὑφαίμων, Ἑπτανομίς, Ἱεραπολίτης, Ἰαλύσσιος, Ἀσσώριον, Ἀττικίων… So do ὀδελός, the Doric
  form of ὀβελός, and the stem of Ἀραός;
- 23 others are taken out, for another entry already has the right spelling: `*euripi/dhs`,
  `*aqhnai=os`, `iso/dromos`, `*o)lumpia/s`… So are five forms of ἀββᾶ, Ἰάποδες, ἐάω, and
  μιμνῄσκω.

**Evidence.** The breathing is that of the same word, or of its first element, in another
record of the sources: ἰσο-, ἑπτα-, Ἱεράπολις, εὐώνυμος, Ἰάλυσος, Ἄσσωρος, ὕφαιμος, ὀβελός.
Where none has it, the entry is left alone.

**Effect**, over the 63,492 distinct forms, 19 of which change:

- 15, of ὄμβρος, Ὀλυμπιάς, and Ὀλυμπιακός, are no longer read twice;
- Ἐρωτικῷ and Ἐρωτικῶν gain the name Ἐρωτικός, and Ἀννίβαν a reading without dialect;
- Αἶνον has its lemma in the usual spelling. Fifteen headwords, all rare, have the first
  analysis of their forms.

Ἀμφοτερός and Ἴφικλος lose a plural, since the entry with the right spelling is only for the
singular of the man.

**Left as they are**:

- 15 names of places and peoples whose breathing the sources do not establish
  (`*agi/sumba`, `*orre/a`…). For `*erbita`, the source itself says that it varies;
- `*ullu/rioi`, `ikati/deios`, and the entries with another stray sign (`*fu/tai\on`,
  `*sab&gt;o/koi`, `*kaip/.wnos`);
- four entries with the breathing after the capital, whose forms another entry gives:
  Ἁλοσύδνη, Ἄϊδος, Ἱππῶναξ, and Ἄτλαν, which has no accent.

## `future-perfect-participles`

**The error.** The fifth line of `endtables/source/fut_perf.end` is
`@wn_ousa_on fut_perf futperf ind act`. These are the endings of a participle, but the line
calls them indicatives, with a case and a gender. It also lacks `stem_acc`, which the present
and the future have: ἑστήξων had the neuter ἕστηξον.

**The correction** makes participles of the 59 endings of `fut_perf.out`, of 156, that are
indicatives and have a case, and those in -ων and -ον keep the accent of the stem.
**Evidence**: the last line of the same file has `part` for the middle participles, and an
indicative has no case. The accent is that of `w_stem.out`, whose 59 participles have the
same endings.

**Effect**, over the 63,492 distinct forms: 15 have a participle in place of this
indicative, as κατάξοντες or κατηγορήσων. Two imperatives, ἄθρησον and ὑπούργησον, lose this
false reading. Generation, which uses the same table, gives ἑστῆξον and τεθνῆξον, and no
longer ἕστηξον and τέθνηξον.

## All together

Over the 1,228,287 words, with the seven corrections, against the data as published:

| | Words |
| --- | ---: |
| gain their first analysis | 350 |
| gain the lemma that the annotators chose | 586 |
| lose that lemma | 5 |
| lose every analysis | 3 |
| lose another lemma | 268 |

Of the 268, 60 are the compounds that change names, and 17 are νεών. The others are mostly
λιπεῖν and its compounds, no longer under λιπάω, and the words that were read twice, as
ὄμβρος and Ὀλυμπιάς.

The five that lose the annotators' lemma are no loss of a right reading: λιπεῖν, three
times under λιπάω in one treebank, and two words that the edition writes without a breathing,
or with a misplaced one, `*iapetou=` and `ea)/twsan`. The same two and `*oixalih=i` have no
analysis any more, since the entries that were spelled in this way are gone.

`analysis_data_corrections`, in CTest, checks an example of each correction with
the engine, in the data as published and as corrected.

## `latin-classes-without-endings`

This correction is that of the Latin data of Perseids.

**The error.** Four inflection classes that `rule_files/stemtypes.table` declares
have no table of endings: `es_idis`, `s_dis_adj`, `as_anis` and `aLs_aris`. The
stem index keeps their records, but no ending can join them, and their lemmas
have no analysis: *obses*, *praeses*, *discors*, *concors*, *socors*, *vecors*,
*Melas*, *semimas*. `as_anis` and `aLs_aris` also share the number 073, and the indexer
gave the record of *Melas* the class `aLs_aris`.

**The correction** writes the four tables and gives `as_anis` the next free
number:

| File, under `Latin/` | Change |
| --- | --- |
| `rule_files/stemtypes.table` | `as_anis` takes the number 074 |
| `endtables/out/` | the four tables |
| `endtables/indices/nendind` | the classes, beside each of their endings |
| `steminds/nomind` | the entry of *Melas* takes `as_anis` back, as `stemsrc/nom.livy` gives it; two wrong entries of the four classes are left out |
| `steminds/nomind.lindex` | computed again: it holds offsets into `nomind` |

The archive has no source for these tables, unlike those of the Greek correction.
The rule holds them, each with the third-declension form that the class's name
spells (*obs-es*, *obs-idis*) and the endings of `endtables/basics/decl3.end`, or of
`decl3_i.end` for the adjective, whose ablative singular ends in *-i*. The
adjective has its positive degree only.

The two entries left out had no ending, and the tables would have given them forms
that do not exist:

- `expors`, with *expordis*. The article of Lewis and Short is *exsors* or *exors*,
  *exsortis*, which still has no analysis;
- `merces1` in `es_idis`, with *mercidis*. The genitive of *merces* is *mercēdis*,
  which another entry gives.

**Evidence.** The rule compiles a table as `buildend -L` does today. Of the 52
Latin tables of the same kind (third declension, from these basic tables, with
case, number and gender keys only), it writes 51 byte for byte as `buildend` does;
the other one spells a key `voc/nom`, which `buildend` does not read. `nendind`
written again from the published file, with no class added, is the same byte for
byte, and `nomind.lindex` has the same keys and offsets as the published one,
with zeros where the published one keeps leftover bytes, as in Greek. The stem
library that the [production graph](stemlib-production-manifest.md) rebuilds
from the sources does not read these lemmas either, so the correction is not in
its staging corrections.

**Status**: confirmed by the engine (`latin_analysis_data_corrections`, in CTest).
Perseids has not been told.

**Effect**, over the 272,029 Latin words of the [coverage corpora](corpus-coverage.md):

- 33 words gain their first analysis, 19 of them forms of *obses* in Caesar, and
  the others forms of *obses*, *praeses* and *discors*;
- no word loses an analysis.

Over the 958,229 words of the six [annotated corpora](latin-annotated-corpora.md),
103 more words have the lemma that the annotators chose: 41 that had no analysis,
all of them with that lemma, and 62 whose analyses lacked it. No word loses an
analysis or that lemma. A few nouns are also read as a form of these words:
*concordia* as the neuter plural of *concors*, *praesidi* as the dative of
*praeses*.

**Errors of the source that now show.** `stemsrc/nom.livy` has *Melas* feminine,
where the rivers of this name are masculine. *praeses* is also neuter, with a
plural *praesida*, but no neuter nominative singular.

## `latin-unknown-classes`

The second correction of the Latin data of Perseids follows the first.

**The error.** 53 records name a class that the data do not know, either because
the name is misspelled (`eLr_eLis` for `eLr_eLris`, `iregg_decl3`, `c_cis`
for `x_cis`), or because no table has it while a declared class
has the paradigm that the lemma needs:

| In the record | Meant | Records | Examples |
| --- | --- | ---: | --- |
| `eLr_eLis` | `eLr_eLris` | 23 | *crater*, *-eris*; *character*, *stater*, *Soter* |
| `0_e` | `0_adj3` | 15 | *albicolor*, *-oris*, declined as *par*, *vigil*, *uber* |
| `er_i` | `er_ri` | 5 | *onager*, *onagri*; *Leander* |
| `irreg_decl3`, `iregg_decl3` | `irreg_nom3` | 5 | *paterfamilias*, *Abel* |
| `as_a`, `e_ae` | `as_ae`, `e_es` | 4 | *Hieremias* |
| `c_cis` | `x_cis` | 1 | *Thraex* |

The indexer kept the entries of these records in `steminds/nomind` and dropped
their class, as in Greek, so that no ending joins them. 48 of the records are the
only ones of their word, which had no analysis. Four others (*Menander*,
*Arsinoe*, *Ezechias*, *Thraex*) repeat a record that has the right class, and
change nothing; *Hieremias* was read under its own name, and is now also read
under `Jeremiah`.

**The correction** gives each entry its class back, after the lemma. It finds
the records by file, line and the digest of the line, and changes only
`steminds/nomind`, and `nomind.lindex`, which is computed again.

These are the type substitutions that the
[production graph](stemlib-production-manifest.md) makes in staging
(`tools/stemlib-lexical-corrections.tsv`), with seven exceptions. Four of them
would give forms that do not exist: *progenri* for *progeneri*, *Liberttatis*,
*Thelyphrontis*, *Mosei*. The other two would give a paradigm that the lemma
does not have: *Androgeos*, *Nympho*. The last one, *Anio*, would replace a right
record that marks the river as a geographic name by one that does not. Two more
change no entry and are left out. *Moses*, whose class would give *Mosei*, and
*progener* therefore still have no analysis under their names.

**Evidence.** Each of the 53 lines of `nomind` that the correction changes is,
byte for byte, the line that the production graph writes from the corrected
sources.

**Status**: confirmed by the engine (`latin_analysis_data_corrections`, in CTest).
Perseids has not been told.

**Effect**, after `latin-classes-without-endings`:

- Over the coverage corpora, 10 words gain their first analysis (*crateres*,
  *staterem*, *onagri*, *Spintheri*, *Abel*…), and none loses one. The stem
  library rebuilt by the production graph reads two more, both forms of
  *dissilio*, which another of its corrections repairs.
- Over the six annotated corpora, 26 words gain their first analysis, 21 of
  them with the lemma that the annotators chose. The other five are read as the
  lemma of these records, where the annotators chose another name for it
  (*paterfamilias* for *familia*, *onagrus* for *onager*, *Spintherus* for
  *Spinther*). No word loses an analysis or its lemma.

## `latin-mislabeled-records`

**The error.** `stemsrc/vbs.irreg` marks four forms of *eo* `comp_only`, for its
compounds only: *itur*, *eatur*, *ibitur*, *iretur*. The simple verb has them
too, as its impersonal passive (*sic itur ad astra*), and the data give it
*ibatur* without the mark. The analyzer read *aditur* and *reditur*, but not
*itur*.

**The correction** takes the mark off these four entries of `steminds/vbind`,
and computes `vbind.lindex` again (same keys and offsets as the published one
when nothing changes, as for `nomind.lindex`). The compounds that share these
forms, such as *aditur* and *praeteritur*, lose the flag `compound-only`, and
nothing else.

## `latin-empty-stem`

**The error.** The record of *ens*, *entis* in `stemsrc/ls.nom` has an empty
stem (`:no:` followed by its class, `ens_entis`), so that the indexer gave it no
entry, and no form of the word has an analysis.

**The correction** gives `steminds/nomind` its forms as whole words, as the
index has for *paterfamilias* or *Argos*: the endings of
`endtables/source/ens_entis.end` and of `basics/decl3_i.end` that a neuter takes
(*ens*, *entis*, *enti*, *ente*, *entia*, *entium*, *entum*, *entibus*). The rule
checks the record by its line and digest.

**Effect of both**, after the two corrections above:

- Over the coverage corpora, 21 more words have an analysis, all of them forms
  of *eo* (*itur*, *eatur*, *iretur*, one of them in Caesar); none loses one.
- Over the six annotated corpora, 494 words gain their first analysis, 480 of
  them with the lemma that the annotators chose: 455 forms of *ens*, nearly all
  in Thomas Aquinas, and 25 of *eo*. The other 14 are forms of *ens* that the
  annotators gave to *sum*. No word loses an analysis or its lemma.

## `latin-ending-tables`

The three corrections that follow were found by [Latin generation](gener-latin.md),
whose forms were set against the paradigms of Allen and Greenough's *New Latin
Grammar*.

**The error.** The sources of the ending tables have wrong, misspelled, or
missing endings, and analysis has had them since:

| Error | Tables | Correction |
| --- | --- | --- |
| No future imperative of the passive: *amator*, *amantor* | `conj1` to `conj4`, `conj3_io` | added |
| *audiere* for the passives *audire* | `conj4` | `i_re` |
| *tegiotote*, *tegitunto*, beside the right forms | `conj3` | left out |
| The supine is a nominative and a dative | `pp4` | an accusative (*amatum*) and an ablative (*amatu*) |
| A misspelled tense, `plub`: *delessem* also had no tense | `evperf` | left out, since the pluperfect is there |
| The nominative is not a vocative: *consul*, *manus*, *res* | 29 of the third, fourth, and fifth declensions | `nom/voc` |
| *sanctissimus* is also a vocative, beside *sanctissime* | those with this superlative | `nom`, as *sanctissumus* |
| The vocative in -*e* has no gender, so that *bellum* has *belle* | those that take the basic endings `decl2` | masculine and feminine |
| *poema*, *cornu*, *rete* are no accusatives; *manu* is no dative | `ma_matis`, `us_us`, `is_is_C` | added |
| The feminine of *acer* is *acis*; *acerrima* is masculine and neuter | `er_ris_re` | *acris*; the genders of *levissimus* |
| *audax* has the plural *audaca*, and no *audaci*, *audacia*, *audacium* | `ax_adj`, `ix_adj`, `ox_adj` | the endings of the adjective |
| No ablative in -*i*, or a misspelled one (`able`) | `0_adj3`, `ex_icis_adj` | added |

**The correction** writes 56 tables, and the indices `nendind` and `vbendind`.

**Evidence.** The sources, corrected in the same way and compiled by
`buildend -L`, give tables with the same endings and the same morphology: 101
tables, all that have a source. `os_i` and `us_i` differ by one record, which
`buildend` writes twice.

## `latin-wrong-records`

**The error.** Records of `stemsrc/` whose labels, class, or text are wrong, as
the indexer compiled them into `steminds/nomind` and `steminds/vbind`:

| Error | Correction |
| --- | --- |
| *ferrem*, *auferrem*, *referrem* have no mood, *fiebam*, *fierem*, *inquiebat* no tense, and *ite* is singular | subjunctive, imperfect, plural |
| *ferreretur*, under a stem `ferr-` of the third conjugation; no passive *ferre* | left out; added |
| *retroeo*, *redeo*, *prodeo* and five other compounds of *eo* have all the endings of *audio* | only the imperfect *rediebam* and the future *rediam*, with the mark `late`; the other forms are those of *eo* |
| The perfects *pepulsi* and *rapti* | left out |
| *natus*, *gnatus* are a noun under *nascor* | its participle |
| *quasin*, *sin* have the movable nu of Greek | left out |
| *cubo*, *ingemisco*, *prosilio* have a stem `/ityp`, a mark of the dictionary | left out |
| *dispergo*, *dispargo* are adverbs | left out: the dictionary has the verb only |
| *prodero*, *proderis*... are whole words | forms of *prosum*, like its other tenses |
| *eneco*, *explicui*, *necatum*, *silio*, *subreptum* have a misspelled class or tag | the class that the data use elsewhere |
| *animal*, *vectigal*, *exemplar*: 41 neuters in -*al* and -*ar* have the nominative only | *animali*, *animalia*, *animalium*. *nectar* and three others decline otherwise, and are left as they are |
| *vis* has no ablative *vi*, *pes* has *pedium* and no *pede*, *os* (*ossis*) has *ossia* and no *osse*, *idem* has the dative *eodem* | *vi*; *pedum*, *pede*; *ossa*, *osse*; *eidem*, and the ablative *iisdem* |
| *os* (*oris*) has neither case nor number, and *utrum*, *alterutrum* are no accusatives | added |
| `Cu&sect;rtius`, `L&auml;nivium`, `Philomu&sect;sus` | *Curtius*, *Lanivium*, *Philomusus* |

It also adds fourteen words that analysis only knew as false compounds, named by
the list that the next correction cleans: *aliquando* (`a-liquo`), *arena*
(`a-reno`), *proceres* (`pro-cero`), *decies*, *deforis*, *ador*, *aliger*, *astriger*,
*circuitor*, *conflator*, *devorsor*, *concolor*, *discolor*, and the spelling *coena*
of *cena*. This is the one place where these corrections add vocabulary: without
it, the words would lose a name that they had.

The [generation patches](gener-latin.md#exceptions-and-patches)
correct the same records, so that generation gives what analysis reads.

## `latin-compound-verbs`

**The error.** The engine looks by bisection for the name of a compound in
`stemsrc/vbs.cmp.ml`, as in Greek ([`compound-verbs`](#compound-verbs)). The
Latin list

- is not in order, so that *effodit* was read as `ex-fodio`;
- writes *redeo* `red-eo` and *prodeo* `prod-eo`, where the engine looks for
  `re-eo` and `pro-eo`: *redeunt* was read as `re-eo#1`;
- names 338 words that are no verbs and that only begin with the letters
  of a preverb: *senator* as `se-nato`, *auris* as `a-uro`. Analysis read *senatat*
  as a form of *senator*, and *reveretur* as one of *reverendus*.

**The correction** writes the list again, in order: 594 entries out of 960. It
keeps an entry when the verb index has a verb of that name, or, when no index has
the name, when it ends as Latin verbs are cited; eighteen more, such as *aliquando*
or *semet*, are listed as no verbs. Four entries that name a verb by another word
are renamed (*desponsor* as *desponso*, *transitor* as *transito*, *peroptato* as
*peropto*, *procitant* as *procito*), and *retroeo* and
*comedo* are added. Where two names share a
key, the list keeps one. *reverto* and *revorto* both stay: analysis gives the
first, which is the headword of the dictionaries (up to data 0.5.0, it gave the second),
and generation knows both.

**Compounds of *edo*.** The index numbers the verb "to eat", `edo#1`, and the list does not:
`ex-edo exedo` never matched, and *exesa* was read as `ex-edo#1`. The keys of *exedo*, *ambedo*,
and *interfundo* (`fundo#1`) have the number from data 0.7.0. *comedo* was not in the list at
all: with native 0.11.0, which finds *comedit* (#295), it was `con-edo#1`. Over the 272,029 Latin
words of the coverage corpora, 32 change a lemma, `con-edo#1` for *comedo*. 25 of them gain
the one that the annotators chose; the 7 others are *comes*, "companion", which already had
this second reading.

Generation reads the same list, and changes with it. `comedo` gave nothing, and gives 429 records;
those of *exedo* and *ambedo* are all under these names, and no longer half under `exedo#1`;
*interfundo* no longer has 409 of its forms twice. `con-edo#1` and `ex-edo#1`, the names that
analysis gave, give nothing any more: ask for `comedo` and `exedo`.

*adedo*, *obedo*, and *subedo* have the same error, and keep it: their name would also go to
*adest*, *obesse*, and *subesse*, which are forms of *adsum*, *obsum*, and *subsum*. With its
hyphen, `ad-edo#1` is easy to leave out. `inter-edo interest`, `in-calo incalanto`, and
`pro-calo procalare` also lack a number, and stay: they name a verb by one of its forms.

## The three corrections together

**Status**: confirmed by the engine (`latin_analysis_data_corrections`, in CTest).
Perseids has not been told.

**Effect**, over the 952,415 words of the six annotated corpora, after the four
corrections above:

| | Words |
| --- | ---: |
| gain the lemma that the annotators chose | 388 |
| lose that lemma | 37 |
| gain their first analysis | 66 |
| lose every analysis | 75 |

The gains are *animalia* and *animalium* (172), the forms of *redeo* and *prodeo*
(71), *pedum* and *pede* (53), *nata* and *natae* (33), and *ossa* and *osse* (24).
These corrections are the first that take readings away, and each loss was
examined:

- **The 75 words** are nearly all medieval spellings, read until then as the vocative of a
  neuter that does not exist: *alie* (*aliae*) under *allium*, *iustitie*
  (*iustitiae*) under *justitium*, *septe* (*septem*) under *saeptum*. Seven of the 75 had
  the right lemma by that wrong reading (*euangelie*, *signe*). *reintroire* (2) was
  read with the endings of *audio*, and *vase* (2) as the vocative of *vasum*.
- **The other losses of a lemma** also had the right name for a wrong reason:
  *sin* as *si* with a nu; *comice*, *oblique*, *avide* as verbs that the list
  named by the adverb, and that are now read as the adverbs of *comicus*, *obliquus*,
  *avidus*; *desponsata*, now under *desponso*.

Some new readings are right for the form and wrong for the text: the rare passive
imperative gives *amator* to *amo* too, and *avitator* (*habitator*, in the charters
of Tuscia) to `a-vito`. Over the whole, the 69,845 different words have 172,274
readings instead of 172,593.

## `latin-unread-entries`

**The error**, as in Greek ([`unread-entries`](#unread-entries)): entries that no ending can
join, or that analysis looks for elsewhere, and a few that it finds under a wrong headword or
with a wrong tense. The correction makes 75 changes:

| Error | Changes | Correction |
| --- | ---: | --- |
| Greek names in *-as* have the Greek class `hs_ou`: *Antagoras*, *Athyras* | 57 | `as_ae`, that of *Protagoras* and *Pythagoras* in the same source |
| The class is misspelled, or the stem is cut in the wrong place: *Adiatorix* (`ix_igis`), *Ilerges* (`es_eLtis_adj`), *Libertas* (`as_atis`), *progener* (`er_i`) | 4 | The class of *Ambiorix*, `es_eLtis`, and those of *libertas*, with its quantity, and *gener*. *Ilerges*, an adjective of one ending, has the three genders |
| A whole form without the `2` of its key: *nostras*, *sion*, *sii*, *sio* | 4 | `2` before the key |
| *licenter* and *quia* are in the index of verbs. *quia* is in the other one too | 3 | Moved, or taken out |
| *Herbesus* has no headword in `stemsrc/nom.livy`, and was read under *Hegeas* | 3 | Its own headword |
| A point in the headword: `Arista.rete`, `L.junius`, `Sex.aurelius` | 3 | *Aristarete*; the two others are taken out, for *Iunius* and *Aurelius* |
| *faxo* is a perfect: the source has `fut perf`, of which the engine keeps the second | 1 | `futperf` |

**Effect**, over the 272,029 Latin words of the [coverage corpora](corpus-coverage.md): one
word gains its first analysis, *progeneri*, and none loses it. *nostras*, "of our country", is
also read where the text has the feminine of *noster* (15), and *sion*, a plant, where it has
Mount *Sion* (8). Its record has no quantity, so that
three syllables of the *Aeneid* and the *Metamorphoses* are no longer determined; no verse is
scanned otherwise. These names are rare.

**Left as they are**: *Androgeos*, *Anio*, *caelebs*, *convenienter*, *Crus*, *idoleum*,
*Moses*, *Nympho*, *Suffenas*, and *Thelyphron*, whose paradigm or stem the source does not
settle, and 15 headwords as Smith's dictionaries spell them (*Bethany*, *Genseric*).

## `latin-lost-labels`

**The error**, as in Greek ([`lost-labels`](#lost-labels)): 22 entries lack a label of their
source.

- Thirteen are of adjectives of one ending, `:aj:` in the source, without a gender: *compos*,
  *insons*, *sons*, *trux*, *perpes*, *inops*, *pernox*, *impar*, *dives*, *Privernates*, and one
  record of *anceps*. They take the three genders, as the other record of *anceps* has them.
- *cancer* and *lis* have `m` and `f`, which the engine does not know, and one record of
  *Hercules* has no gender, unlike the other. *quaquam* lost `fem neut`.
- *divom* has `poet`, *Euctus* `pereson`, and *isse*, *deperisse*, and *disperisse* `syncop`.

**Effect**: *litem* is feminine only, and *cancrum* masculine only. No word gains or loses a
lemma.

**Left as they are**: *Maecenas*, *Aequus*, *Bergistanus*, *Aletrinas*, and *Anapis*, whose
gender the source does not give, and *Ajax*, whose label `pname`, for `pers_name`, would take
its plural from generation. *Euctus*, one man, loses it.

### With *reverto*

Over the coverage corpora, 106 words of *revertor* and *reverto* are now under *reverto*, and no
longer *revorto*. Over the 958,229 words of the six [annotated
corpora](latin-annotated-corpora.md), one word gains its first right analysis, four the
lemma that the annotators chose, and 46 lose it: the annotators of these have *revorto*. Two
others are Mount *Sion* read as the plant.

## `latin-short-cases`

**The error.** *abies*, *aries*, and *paries* have the long *e* of their nominative in all their
cases. It is short in the others: *abiĕtis*, *ariĕtis*, *pariĕtis* (#327). *aries* is also
feminine, where the line above it in the source has `<gen>m.</gen>`.

**The correction** gives each noun three entries: the nominative and vocative singular with
the long vowel, the other cases of the singular, and the plural. *aries* takes the class of the two
others, `s_tis`: its own, `es_eLtis`, is made for *quies*, *quietis*, and has a long vowel in
the endings themselves. It is masculine.

**Evidence.** Lewis and Short, and Gaffiot, give *ăbĭēs, ĕtis* and *părĭēs, ĕtis*. For *aries*,
the source (`<itype>i^e_tis</itype>`) and Lewis and Short, from whom it comes, print a long *e*, but
the dictionary quotes *āriĕtis* from Ennius and *āriĕtes* from Accius: the correction rests on the
verse, not on the source. In the *Aeneid*, the
*Metamorphoses*, and Lucan, as Pedecerto scans them, the *e* is light in the 10 forms of the other
cases, and the last syllable of the 15 nominatives is heavy.

**Effect.** Alone, *abiete* and *pariete* are scanned with four short vowels. In the three poems,
four more syllables are right, all in Lucan, where the nominative *aries* now has its long
vowel, and no verse is scanned otherwise. *arietem* is masculine. No lemma changes. With the class
`s_tis`, *aries* gains *arietium* and *arietīs*, as the two others have them, which no source gives,
and loses the Greek accusative *arieta*.

## What was left as it is

- **`no_comp`.** The data mark *dedi* so, since *abdo* has *abdidi*, but the engine
  reads the mark as "no comparison" and accepts *abdedit*. The charters do write
  *tradedisse*: the reading is useful.
- **The active perfect of deponents**, *iuravit* under *juror*. Late texts have
  *causavi*, *testificaverunt*.
  Generation, the inverse of analysis, gives these two kinds of perfect too.
- ***fieri*** has the label of its ending, passive.
- **Quantities and vocabulary.** A wrong vowel length does not stop an analysis,
  and belongs with scansion. Only those of [three nouns](#latin-short-cases) are corrected. Words that are missing, such as *salem*,
  *vase* (the data have only *vasum*), or *veneunt*, are no errors of the records that are there.

## Adding a correction

1. Establish the error and its correction from the sources themselves, and measure
   the effect with `tools/compare-stemlib-revisions.py`. No word should lose the
   lemma that the annotators chose, unless the reading that gave it was wrong.
2. Write the rule in both languages. Pin the digests of the sources that it reads
   beside the dataset, and of all the files that the corrections write. If
   generation reads the same record, add a
   [patch](gener-data-patches.md#adding-a-patch) too.
3. Give it a name, which the receipts will carry, and describe it here: the error,
   the correction, the evidence, and the effect.
4. Extend `test/analysis-data-corrections.py`, or
   `test/latin-analysis-data-corrections.py`, with words that it corrects.
5. Take the defects that it corrects out of the
   [exceptions of the data check](stemlib-data-check.md). The CI fails until this is
   done, and if the correction leaves the other index as it was.
6. Add it to what is to be reported to the publisher of the data.

When the pin moves, the digests no longer match, and each correction has to be
reviewed. Drop it if the publisher has made it.
