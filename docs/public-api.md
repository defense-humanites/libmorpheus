<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Public C API

`<morpheus/morpheus.h>` defines the normalized structured API. Historical
`cruncher` formatting is deliberately isolated in `<morpheus/compat.h>`.
The shared library hides every other symbol, and both headers are C-compatible
from C++.

## Versioning

The current project version is 0.10.0, the SONAME major is 1, and
`MORPHEUS_ABI_VERSION` is 2. Version 0.4.0 adds opt-in, non-installed stemlib
production and qualification infrastructure: the public C declarations and
symbol set remain identical to 0.3.2. The generation surface remains
experimental, but its additions remain covered by the same ABI 2 compatibility
contract.

Call `morpheus_abi_version()` after dynamically loading the library and compare
it with the header constant. `morpheus_analysis_size()` returns the producing
library's native record size for FFI consumers. Within ABI 2, removing or
changing a function, reassigning a constant, or changing the record layout
requires another ABI review.

## Ownership and concurrency

- `morpheus_open()` and `morpheus_open_path()` return owned opaque contexts;
  release them with `morpheus_close()`.
- `morpheus_analyze()` returns an owned result, including when its count is
  zero; release it with `morpheus_result_free()`.
- `morpheus_generate()` returns an owned generation result, including when its
  count is zero; release it with `morpheus_generation_result_free()`.
- `morpheus_scan()` returns an owned scansion result, including when its count
  is zero; release it with `morpheus_scansion_result_free()`.
- `morpheus_compat_analyze()` returns an owned compatibility output; release it
  with `morpheus_compat_output_free()`.
- Distinct contexts may be used concurrently. Calls on one context, including
  destruction, must be serialized.
- A context opened before a `fork()` can be used in every process it is left
  to, if no other thread was using it at the time of the fork.
- Results remain independent of their context after a successful call.
- All documented `*_free(NULL)` operations and `morpheus_close(NULL)` are
  no-ops.

## Status values

| Status | Meaning |
| --- | --- |
| `MORPHEUS_OK` | Success and documented ownership transfer. |
| `MORPHEUS_INVALID_ARGUMENT` | Invalid pointer, input, language, or option combination. |
| `MORPHEUS_ABI_MISMATCH` | Header ABI or configuration size mismatch. |
| `MORPHEUS_NO_MEMORY` | Allocation failed. |
| `MORPHEUS_INPUT_TOO_LONG` | Input or constructed stemlib path exceeds capacity. |
| `MORPHEUS_OUT_OF_RANGE` | Result index is invalid. |
| `MORPHEUS_INTERNAL_ERROR` | Internal state or arithmetic failure, or more entries for one stem than the engine can join (changed data only). A word that gives it in a text makes the scansion of the whole text fail. |
| `MORPHEUS_BUFFER_TOO_SMALL` | Caller storage is too small. |
| `MORPHEUS_STEMLIB_ERROR` | Required language data is absent, unreadable, or empty. |
| `MORPHEUS_RESULT_LIMIT_EXCEEDED` | A generation request matched more records than its configured limit. |

`morpheus_status_message()` returns borrowed static diagnostic text. Programs
should branch on the numeric status.

Contexts created by `morpheus_open()` and `morpheus_open_path()` do not write
to standard output or standard error: failures are reported only through
status codes. The compatibility API keeps the historical analyzer's messages on
standard error, as `cruncher` always printed them.

## Function reference

| Function | Contract |
| --- | --- |
| `morpheus_abi_version()` | Returns the loaded ABI version. |
| `morpheus_analysis_size()` | Returns the native analysis-record size. |
| `morpheus_generation_size()` | Returns the native generation-record size. |
| `morpheus_status_message()` | Returns borrowed status text. |
| `morpheus_open()` | Creates a validated context from `morpheus_config`. |
| `morpheus_open_path()` | Creates a context from an explicit-length path. |
| `morpheus_close()` | Destroys a context and its caches. |
| `morpheus_analyze()` | Produces normalized structured analyses. |
| `morpheus_generate()` | Produces normalized forms for one Greek or Latin lemma. |
| `morpheus_result_count()` | Returns the count, or zero for `NULL`. |
| `morpheus_result_copy()` | Copies a record into caller storage. |
| `morpheus_result_get()` | Copies a record into `morpheus_analysis`. |
| `morpheus_result_truncated_fields()` | Reports truncated fixed-text fields. |
| `morpheus_result_free()` | Destroys a structured result. |
| `morpheus_generation_result_count()` | Returns the generated interpretation count. |
| `morpheus_generation_result_copy()` | Copies a generated record into caller storage. |
| `morpheus_generation_result_get()` | Copies a generated record into `morpheus_generation`. |
| `morpheus_generation_result_truncated_fields()` | Reports truncated generated text fields. |
| `morpheus_generation_result_skipped_records()` | Returns the number of source records skipped because they could not be generated. |
| `morpheus_generation_result_free()` | Destroys a generation result. |
| `morpheus_scan()` | Judges the syllables of a text, or scans a verse. |
| `morpheus_scansion_result_count()` | Returns the number of scansions, or zero for `NULL`. |
| `morpheus_scansion_result_copy()` | Copies the description of a scansion into caller storage. |
| `morpheus_scansion_result_get()` | Copies it into `morpheus_scansion`. |
| `morpheus_scansion_result_copy_syllable()` | Copies one syllable into caller storage. |
| `morpheus_scansion_result_syllable()` | Copies one syllable into `morpheus_syllable`. |
| `morpheus_scansion_result_free()` | Destroys a scansion result. |
| `morpheus_scansion_size()` | Returns the native scansion-record size. |
| `morpheus_syllable_size()` | Returns the native syllable-record size. |
| `morpheus_compat_analyze()` | Produces historical `cruncher` text and counts. |
| `morpheus_compat_output_data()` | Returns borrowed formatted bytes. |
| `morpheus_compat_output_length()` | Returns the formatted byte count. |
| `morpheus_compat_output_analysis_count()` | Returns the analysis count before formatting. |
| `morpheus_compat_output_lemma_count()` | Returns the distinct-lemma count. |
| `morpheus_compat_output_free()` | Destroys compatibility output. |

Analysis inputs are explicit-length byte sequences. They need not end in NUL,
but an embedded NUL is invalid.

A Latin word is read in several spellings: *u* as *v*, *i* as *j*, without its
enclitic. No more than 1,000 are tried, and a word that reaches this limit keeps
the analyses found so far, usually none, with `MORPHEUS_OK`: nothing tells it
from an unknown word. The real words tried that have an analysis stay ten times
below it. It bounds the time that a made-up word can take, to less than a second;
a text of such words for `morpheus_scan()` can still take half a minute.

## Greek lemma generation

Latin generation has the same functions and the same contract; what is proper to
it is in [Latin lemma generation](#latin-lemma-generation) below.

> [!CAUTION]
> The generation implementation and its public generation functions are
> experimental. Their interfaces are tested (differential, isolation,
> failure, portability, and sanitizer coverage); the qualification will be
> lifted once generation meets the three points below and each is measured.

Generation is the inverse of analysis: it builds the forms of a lemma from the
same stems and ending tables. Analysis sets its outer bound, and not its
default. It aims at three points ([Measures](#measures) tells how far it is):

- **no form that analysis rejects**: every generated form analyzes back to its
  lemma, with the same tense and mood;
- **by default, the forms that the tables give the lemma**, attested or not:
  those whose parts agree in dialect, with the variants of a preverb that the
  tables name;
- **with `MORPHEUS_GENERATION_EXHAUSTIVE`, everything that analysis recognizes**
  by a preverb, a stem and an ending.

Analysis can be permissive, since the text in front of it has chosen the form.
Generation has no text, and would return every form that analysis is ready to
read: the exhaustive request gives ἀπδίδωμι and συμββάλλω, which no Greek wrote.
It serves to invert analysis, as for a form-to-lemma table, and to test it.
The exhaustive request has every form of the default, in each of its dialects, so
that a filter never finds less with it: the default may lack a dialect that a form
has only by what it leaves out. The exhaustive request also returns:

- the forms of [mixed dialects](#mixed-dialects);
- those made by a rule of derivation that may be another verb's: νομίξω beside
  νομίσω, after the velars of στηρίζω, and ποιάσω beside ποιήσω
  ([gener-derivations.md](gener-derivations.md#every-rule-of-a-part));
- the preverb variants that analysis finds by the sounds that meet, and that the
  tables do not name ([Compound verbs](#compound-verbs)).

This leaves out some forms that texts have, for want of a rule to tell them from
the others: ἀπολλήξεις and ἐπιήνδανε of Homer, ἁλίοιο of the lyric poets. The
[measures](#measures) count them.

Analysis does something else too: it tolerates spellings that differ from the
form, such as a crasis, an iota adscript, or an accent that belongs to another
word. No request returns these.

The forms include dialectal, poetic and late variants, endings that a source
forces, and regular principal parts that no text may attest. They carry the
dialect and usage flags of the stem data, not attestations. A form's dialects
are those that its preverb, augment, stem and ending all allow, the parts that
name no dialect aside; a form whose parts name none is dialect-neutral.

The same reading may come in several records, some of them identical, others in
other dialects: the unaugmented γράψα is epic by one rule, and Homeric and Ionic
by another. A list for readers should unite them.

A filter of dialect keeps the neutral forms. It is only as good as the labels of
the data, where a form without a label is not always a common one: for Attic,
it still lets through the Aeolic τίμημι, which the data do not label, and the
apocopes, which they call `poetic` and no more (κάββαλε).

#### Mixed dialects

The parts of a form may name dialects with nothing in common: the lyric
ἁλίοιο has a Doric stem and an epic ending, and τιμήσωντι an Attic-Ionic
stem and a Doric ending. Analysis reads such mixed forms, with the
dialects of every part, and an exhaustive request returns them with the same
label. They belong to none of these dialects: τιμήσωντι is labelled Attic, Ionic
and Doric, and is neither Attic nor Doric. The flag `mixed-dialects`
(`MORPHEUS_MORPH_FLAG_MIXED_DIALECTS`) marks them, and a request that also names a
dialect leaves them out. Code that filters the records of an exhaustive request by
their dialects has to look at the flag.

A form whose parts have nothing in common because its preverb is unaspirated
before a rough breathing is labelled Ionic alone: Herodotus' κατελεῖν has an
ending that the tables call Attic.

#### The records of a lemma

A verb's own records may list its verbal adjective in -τός (`:aj:fert os_on
reg_conj` under φέρω). Analysis reads φερτός as a lemma of its own, never
as a form of the verb, so generation returns it under that lemma only, and
leaves out every `os_on` or `os_h_on` adjective record of a verb; the
verbal adjective in -τέος, a `verb_adj2` record, stays with the verb, as
analysis reads it. Since native release 0.11.0, it also leaves out the other nouns
and adjectives that a verb's derivation lists, those whose keys name one
(`:aj:dra^n hs_es ainw` under δραίνω, `:no:blh s_tos e_stem` under βάλλω): analysis
gives them to lemmas of their own, or does not read them.

Analysis also reads an indicative imperfect, aorist or pluperfect without
its augment, as Homeric or Ionic, for every verb. Generation returns these
forms after the others, flagged `unaugmented`, with every reading of each
(ἄγον, ἀγορήσατο, ἀπόλυον): λῦον is an imperfect as well as a participle.
As analysis does, it labels them with the dialects their parts name, within
Ionic and epic, or Homeric and Ionic when their parts name none. When their
parts name only other dialects, the form is a mixed one, as above, and only an
exhaustive request returns it. An Attic or common dialect filter therefore
leaves out the forms of this pass. Other forms carry the flag from the stem data or the ending tables (the epic
λύτο, the iteratives λύεσκε) and keep the dialects these give them.

Beside an irregular form that can take a movable ν, the analysis index holds
the same form with the ν. Generation returns these forms last, flagged
`nu_movable`: ἀνδράσιν beside ἀνδράσι, εἰσίν beside εἰσί. It follows the
index's rule, which looks only at the ending of a `:wd:` or `:vb:` record
(-σι, -ξι, -ψι, or -ε at the third person), not at its case or person, so
it also returns forms that texts do not use, such as ἐσσίν (second person
singular) or οὑτοσίν; analysis accepts them too. A form the data already
spell with its ν comes once.

Generation also reads a record's keys as the analysis index does when a
comma joins them, in any key: `xalk os_ou suff_acc,masc` is
suffix-accented (χαλκός), `ei)ru w_stem reg_conj syll_augment epic,ionic`
is Ionic and epic, and the `aor2,pb:e)pi/` stems filed under αὐρέω belong
to ἐπαυρέω, which leaves αὐρέω with nothing to generate.

Analysis reads a clitic with any accent as it reads it without: its index
holds a proclitic with an acute on its penult, or on its ultima when it has
one syllable, and the accent of an enclitic does not decide its reading.
That is a tolerance: it also reads τίνα and τοῦ under τις, though they belong to
the interrogative and to the article. Generation returns the accents that the
clitic itself takes, after the other forms, with the reading and the
`enclitic` or `proclitic` flag of the unaccented one:
- a proclitic as the analysis index accents it: ὅ, οἵ, εἴς, οὔκ, ὥς;
- an enclitic with the accent that its record writes (ἄσσα, ἄττα), or else
  with the acute that a following enclitic gives its ultima (Smyth 185):
  ἐστί, εἰσίν, φησί, τινός, μοί;
- a genitive or dative of two syllables with a long ultima also with the
  circumflex that it keeps after a paroxytone (Smyth 183d): τινῶν, τινοῖν;
- ἐστί(ν) also as ἔστι(ν), the form at the head of a sentence or meaning
  "exists" (Smyth 187), and σφισι(ν) and ἑο also as σφίσι(ν) and ἕο, their
  emphatic forms (Smyth 325).

A verb takes the acute only in an indicative of two syllables or fewer:
Smyth (181) counts as enclitic the dissyllabic forms of the present
indicative of εἰμί and φημί, and the data add φής. They also mark as
enclitic the infinitive ἐμεν, the epic ἐασι and the imperative φαθι, which
generation leaves without an accent; texts write ἔμεν and ἔασι.

Generation thus returns what the tables give, not what texts attest. It
serves to find the forms of a lemma in a text, to precompute a form-to-lemma
table, and to check the stem data; it does not give a reference paradigm,
which an application must select with other sources. A generated form may
also belong to another lemma: Doric ἄγγελον, an aorist of ἀγγέλλω, is also
the accusative of ἄγγελος. To search a text by lemma, generate the
candidate forms, then confirm each match by analysis.

Generated forms are isolated words with their own accent. To look up
running text in them, normalize the text as analysis does before it looks
a word up (grave accents, elision, enclitics). Besides turning grave
accents into acute, two steps matter: remove the second accent that an
enclitic puts on the word before it (τοῦτό, εἶναί), and remove the
diaeresis, which editions and the stem data write differently (πάϊς, ὀΐω,
νηΐ; ἀολλέες, which generation writes `a)olle/+es`). Crasis (κἀγώ, τοὔργον)
needs a table of its own.

#### Measures

Both measures read the Alpheios data, in their default and exhaustive forms.
They are compared with the generation of 0.8.0, which the correction of the
compounds of ἵημι changed only for these.

**From the text to the lemma.** The annotators of the Perseus treebank (AGDT 2.1)
gave a lemma to each word. Of the 292,711 nouns, adjectives, pronouns, articles and
verbs without elision whose lemma generation knows, this many are among the forms
of that lemma:

| | 0.8.0 | Default | Exhaustive |
| --- | ---: | ---: | ---: |
| Words whose form is generated | 97.27 % | 98.74 % | 98.84 % |
| Distinct forms of these 16,580 lemmas | 11.4 million | 13.7 million | 22.1 million |

The [homographs](#homographs) give 1.20 points of the gain: λέγω, ἀπορέω and
ὁδός had no form under their name. The last column costs 8.4 million forms for
290 words (πελεμίχθη, ἐπιήνδανε, ἀπολλήξεις, ὀπάσσας). What is still missing is
mostly another word for the data (εἶπον, which is no form of λέγω), or a crasis
(κἀγώ, τοὔργον).

The same texts can be compared with the readings of analysis, right or wrong: of
the 419,145 words that it reads, 96.65 % have every one of them generated by
default, and 97.93 % by an exhaustive request. The rest is nearly all what analysis
tolerates:

| Reading | Example |
| --- | --- |
| the accent of another word, on a clitic | τοῦ, τίνα under τις; πῶς under πως |
| crasis | κἀγώ, τοὔργον |
| an iota adscript, or a subscript read as one | νωΐ as νόῳ; πάλαι as πάλᾳ |
| ττ for σσ, tried when nothing else is found | κόττυφος |
| a suffix | ἅπερ, οἴκονδε |
| an accent that analysis overlooks on a word that is no clitic | παῖσον under παίζω |
| the preverb of a stem taken from a `:de:` line ([below](#compound-verbs)) | κούρη as κουρέω |

**From the form to the lemma.** Forms that analyze back to their lemma with the
same tense and mood, on samples (seed 78):

| | 0.8.0 | Default | Exhaustive |
| --- | ---: | ---: | ---: |
| 1,500 lemmas | 99.93 % of 320,154 | 99.87 % of 363,961 | 99.80 % of 478,770 |
| 120 listed compounds | 97.44 % of 370,868 | 97.57 % of 558,042 | 97.49 % of 992,355 |
| 60 compounds of several preverbs | not measured | 99.10 % of 381,630 | not measured |

One form in three of the two last was read in the third line, and in the second
for the exhaustive request. The failures gather in a few verbs: four fifths of
those of the 120 compounds are forms of συναΐσσω and καταΐσσω. The test
`greek_generation_round_trip` reads the forms of 400 lemmas and of 28 reviewed words
at each change.

These measures were made for 0.9.0. Native release 0.11.0 no longer gives most of the
variants of several preverbs that analysis cannot read. On another sample of 60 such compounds,
with data 0.6.0, the forms without any reading go from 4,820 of 329,087 to 1,061 of
325,188, all of them of one verb, προσεπιρρέω.

`morpheus_generate()` accepts an explicit-length Greek Beta Code lemma. It
applies the generation-index canonicalisation rules (initial `!`, hyphens,
quantity marks, and diaeresis marks are removed), preserves duplicate
morphological interpretations and dual forms by default, and returns records
in a deterministic total order. Results own all text and remain valid after
their context is closed.

#### Homographs

The data number homographs, as LSJ has (A) and (B), with a digit and no mark:
`le/gw2`, `o(do/s1` and `o(do/s2`. Often a lemma also has the bare name, and is
not the commoner: `w(/ra` has only Ionic forms, and `w(/ra2` the Attic ones. A
name without a number stands for all of them: `o(do/s` gives the forms of the
lemma and of the compound of that name, if any, and of each numbered homograph,
each under its own lemma. Code that wants one of them asks for it by its number,
or keeps the forms of its lemma: `o(do/s1` gives its own alone. Latin does the
same, though it numbers with a mark: `amicus`, the noun, also gives `amicus#1`,
the adjective. Before 0.9.0, a bare name that a lemma had gave that lemma
alone.

Pass `NULL` options for defaults, including a 65,536-record limit (4,096 before
0.6.0, which many compound verbs exceed). A non-NULL
`morpheus_generation_options` must set
`MORPHEUS_GENERATION_OPTIONS_VERSION`, its complete `struct_size`, and may set
a limit up to `MORPHEUS_GENERATION_MAX_LIMIT` (65,536). Zero trait fields mean
no filter. Equality-valued traits select one value; dialect, region, gender,
case, and voice fields accept their documented masks. Dialect-neutral forms
match any requested dialect, and forms of mixed dialects none. `MORPHEUS_GENERATION_EXCLUDE_DUALS` removes dual
records and conflicts with an explicit dual-number filter.
`MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS` returns a compound verb's
plain forms without its [preverb variants](#compound-verbs); versions before
0.6.0 reject it. `MORPHEUS_GENERATION_EXHAUSTIVE` adds all that analysis
recognizes; versions before 0.9.0 reject it, and it changes nothing in Latin.

A lemma has one or more source records in the index. A record that the
engine cannot generate — for example, one whose stem class has no ending table
in the stemlib, or whose forced ending matches no table cell — is skipped
instead of failing the request, and none of its forms are returned.
`morpheus_generation_result_skipped_records()` reports how many records were
skipped; it counts records, not forms, and does not depend on the filters. A
result with no records and a nonzero skipped count is a lemma whose records
all failed, not an absent one. Allocation failures still fail the request, and
so does a data file that is there but cannot be opened or read, when the
process has no file descriptor left for example: `MORPHEUS_STEMLIB_ERROR`, and
the same context can be used again.

Generated surfaces omit the hyphen that marks the stem boundary in the stem
source: `a)nqr-w/pwn` is returned as `a)nqrw/pwn`. Where πρό, περί or προτί,
or any preverb that a variant keeps whole, meets a vowel without elision, the engine marks the hiatus with `+` after
the preverb (`pro+e/hke`). Surfaces keep it only as the diaeresis of an iota
or upsilon that would otherwise form a diphthong with the preverb's ο or α, placed
after that letter's own marks as the engine writes diaereses: προέηκε is
returned as `proe/hke`, περιέχω as `perie/xw`, προΐσχω as `proi/+sxw`.

### Compound verbs

Analysis does not store compound verbs: it removes a preverb from the word,
analyzes the simple verb, then names the compound after
`stemsrc/vbs.cmp.ml`. Generation composes them the same way.
`morpheus_generate()` accepts the compound lemmas that analysis reports:

- a compound the list names: `a)podi/dwmi` for ἀπέδωκε;
- preverbs and a verb the list does not join, which analysis names with a
  hyphen: `a)mfi/-lu/w` for ἀμφέλυσε, canonically `a)mfi/lu/w`;
- outer preverbs before a listed compound: `a)nti/-paradi/dwmi`.

The compound's records are the simple verb's verb records with the preverbs,
as analysis applies them; the engine places the augment between preverb and
stem, elides, assimilates and aspirates (ἀπέδωκα, ἐξέβαλον, κατέστησα,
συνέβη, πάρεστι, σύνθες). Stems that occur only in compounds take part too
([gener-derivations.md](gener-derivations.md#compound-only-records)):
ἐπιδημέω generates ἐπεδήμησε though δημέω generates nothing. A compound that
has records of its own in the index returns them as well. Verbal adjectives
are not composed, since analysis attributes ἀπόδοτος to a lemma of its own,
and neither are records that carry another preverb of their own. Records
carry the requested lemma, canonicalised.

A compound also returns the variants of its preverbs, each with its flags.
`rule_files/raw_preverbs.table` names most of them: apocope (ἄμβαλε, κάββαλε,
ὕββαλε: `apocope`, `poetic`), ἐς for εἰς (`short-eis`), ξυν- for συν-
(`sigma-to-ci`), ἐνι- for ἐν-, ποτι- and προτι- for προσ-, πεδα- for μετα-,
παραι-, ὑπαι-, ὑπειρ-, and the augment before the preverb in the augmented
indicative (ἠνάβληντο, ἠφίει: `preverb-augment`). Since native release 0.11.0, they also have
the elided ἀμφ- before a vowel, the usual spelling before the augment (ἀμφέβαλε beside
ἀμφιέβαλε: `elided-preverb`). Three more come with them:

- the apocope of ἀνά, κατά and παρά before the consonants where the table has
  no spelling for it (`preverb2.c`; Smyth 75 D): ἀνστάντες, κάτθεσαν, παρθέμενοι;
- the unaspirated preverb before a rough breathing (ἀπίκετο, κατίστη:
  `unaspirated-preverb`), which is Ionic;
- Attic προὔ- for προε- (προὔβαλλον, προὔχω), which analysis takes for a crasis
  (`checkcrasis.c`). It has no flag of its own. Not before a diphthong
  (προεῖπον).

In the same way, the nominals of σύν, which are no compounds for the data, have
the forms in ξυ- that the verbs have (ξύμμαχος, beside ξυμβάλλω), with the flag
`sigma-to-ci`, although analysis does not set it there. Analysis tries ξυ- in a
nominal only when it finds nothing else: it reads συγγνώσει under συγγιγνώσκω
alone, hence not ξυγγνώσει under σύγγνωσις.

An exhaustive request adds those that analysis reads whatever the verb:

- ἀπ- cut before any consonant (ἀπδίδωμι), and κατ- before others than τ and θ;
- the preverb kept whole before a vowel, an ρ, or a consonant that would change
  its ν (ἐπιήνδανε, but also συνβάλλω: `raw-preverb`, `poetic`);
- the consonant of the stem doubled after the preverb, called epic
  (ἀπολλήγω, but also συμββάλλω: `doubled-consonant`).

A variant returns only the forms its flags change, with every reading of each
(ξυνέβαλλον, first singular and third plural), and only those that the
table spells so. In a compound of several preverbs, ἐς, ξυν-, ποτι- and the
like may stand anywhere (ξυνεπέθετο), while the variants that depend on what
follows are those of the last preverb, and no preverb is kept whole. The preverbs
must also be ones that analysis finds in the word: the table has some variants at the
beginning of a word only. So the augment stands before a second preverb for ἀνά
(προσηνέβαλλον), and not for the others: παραλαμβάνω has ἐπαρελάμβανον, but
προπαραλαμβάνω has no προεπαρελάμβανον.
`MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS` leaves all the variants out, even
from an exhaustive request. A paradigm for a reader wants it: some of the cuts
meet no text but to be misread (ἀνδρῶν as ἀναδράω).

A name that analysis never reports returns no record: `a)po/-di/dwmi`,
because analysis names that compound `a)podi/dwmi`, or a listed name that
analysis cannot reach (see the limits below). A record of a simple verb that
carries a preverb of its own (`pb:`) is generated under the lemma that
analysis names after that preverb: ἀμπέσχον under ἀμπέχω, not ἔχω.

Of the 19,289 names that `vbs.cmp.ml` lists, 19,130 generate records with
the Alpheios data. The [measures](#measures) are above. The remaining limits
mirror the data or are left for later:

- **Preverb variants.** Two kinds that depend on the following sounds are
  not generated: the dissimilated ἀμπ- (ἀμπέχω) and the elided forms that
  the table lists for ἀντί, περί and πρός (ἀντ-, περ-, προτ-) where the engine would
  keep the vowel, as before an ο (ἀντιοχεύομαι). Nor is the elided ἀμφ- with an augment
  before it (ἠμφεγνόει, of ἀμφιγνοέω). In a compound of
  several preverbs, an outer one is neither cut nor unaspirated.
- **Stems derived with their own preverb.** Analysis ignores the preverb of
  a stem derived from a `:de:` line (`:de:mel ew_denom mp pb:e)pi/` under
  μελέομαι): it reads μελεῖται under μελέομαι and μεταμελεῖται under
  μεταμέλομαι. Generation keeps these stems for the compound their preverb
  names (ἐπιμελέομαι) and does not produce the other readings; 11 listed
  names generate nothing for this reason.
- **The compound list.** `vbs.cmp.ml` is not in byte order, and analysis
  searches it by bisection: it never finds 38 of its entries and reports
  their forms with a hyphenated name (`e)k-de/rw` for ἐκδέρω). Generation
  follows; 27 of these listed names generate nothing, while their
  hyphenated names do. 11 names are hidden by another name for the same
  preverbs and verb, and 110 name a simple verb absent from the stem index;
  analysis reports none of them.

The context loads and validates `<stemlib_path>/gener.index` on its first generation call and retains it for
warm lookups. The index is derived stem data and is not part of the installed
C ABI package. Its absence does not affect analysis calls; generation reports
`MORPHEUS_STEMLIB_ERROR` until a valid index is deployed. Without
`Greek/stemsrc/vbs.cmp.ml`, the list of compound verbs, no context opens since native
release 0.11.0; before, analysis failed on the first compound.

### Latin lemma generation

A Latin context generates too, since native release 0.9.0; before, the call
returned `MORPHEUS_INVALID_ARGUMENT`, as it still does for Italian. It reads
`<stemlib_path>/Latin/gener.index`, so that one stem library can hold the index
of each language, and `Latin/stemsrc/vbs.cmp.ml`. A library without this index
gives `MORPHEUS_STEMLIB_ERROR`, and so does the index of the other language at
its place.

- The lemma is in Latin letters, with *v* and *j* as the data have them.
- A name without a number stands for its [homographs](#homographs) too: the
  result has the forms of the lemma of that name, if any, and of each numbered
  homograph, under its own lemma. `dico` gives those of `dico#1` and `dico#2`,
  and `amicus` those of the noun and of the adjective `amicus#1`.
- A compound has the forms that join its preverb as its name does (*affert*,
  *attulit*) and, as preverb variants, those of the other spellings that analysis
  reads (*adfert*, *adtulit*). `MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS`
  leaves the latter out.
- Surfaces mark the quantities as the data do, with `_` and `^`.
- Augments, movable ν, accents, and duals are Greek, and Latin has none of the
  passes above.

[Latin generation](gener-latin.md) gives the corpus, the rules, what is left out,
and the measures.

## Scansion

> [!CAUTION]
> `morpheus_scan()` and its result functions are experimental: their judgements
> may change from one version to the next. [How it works and how far it can be
> trusted](scansion.md) is measured.

`morpheus_scan()` takes a text in the language of the context, Greek in Beta
Code or Latin in ASCII, and returns syllables. Italian contexts are refused, as
is a byte outside ASCII: a text in Greek script fails with
`MORPHEUS_INVALID_ARGUMENT`. Punctuation ends a word: take the brackets of an
editor out of the text first. Write names with their capital, for the stem library
knows `Troia` and not `troia`.

`morpheus_scansion_options` has a version, `MORPHEUS_SCANSION_OPTIONS_VERSION`, and its
own size, as the generation options do. `NULL` stands for the defaults.

| Field | Meaning |
| --- | --- |
| `meter` | `MORPHEUS_METER_NONE`, `_HEXAMETER`, `_PENTAMETER` or `_IAMBIC_TRIMETER`. |
| `flags` | `MORPHEUS_SCANSION_SPELLING_ONLY` judges without analyzing the words. |
| `result_limit` | The most scansions wanted: zero for `MORPHEUS_SCANSION_DEFAULT_LIMIT` (4), at most `MORPHEUS_SCANSION_MAX_LIMIT` (16). |

**Without a meter**, the text may be verse or prose, up to
`MORPHEUS_SCANSION_TEXT_CAPACITY` bytes, and the result has one scansion. A syllable
whose weight the words leave open is `MORPHEUS_WEIGHT_EITHER`. An unknown word is
judged by habit, with `MORPHEUS_EVIDENCE_NONE`. Latin vowels are
elided as in verse.

**With a meter**, the text is one verse. The result has the scansions that fit,
the likeliest first, and none when the words do not fit. No two have the same
weights. `penalty` adds up what is unusual in a scansion, in hundredths of a
natural logarithm: an event seen once in twenty costs about 300. The first
scansion is *sure*, in the sense in which [its quality](scansion.md#quality) is
measured, when both hold:

- it costs 900 at most: above that, the verse is irregular, its text is damaged,
  or it is of another meter;
- the next one, if there is one, costs at least 300 more.

Ask for two scansions at least to tell.

Each `morpheus_syllable` gives its place in the text (`offset` and `length` for
the vowel, `word_offset` and `word_length` for the word), the `quantity` of the
vowel and the `evidence` for it, the `weight` of the syllable, its `foot` (in a
trimeter, its metron; in a pentameter, the third and the sixth are half feet), and `flags` that name what happens to it. `foot` is zero
for a syllable that is not heard. Offsets are bytes of the text that was given.
A word of 60 signs or more, the accents included but not `_` and `^`, fails with `MORPHEUS_INPUT_TOO_LONG`, as it does in
analysis.

| `evidence` | The quantity rests on |
| --- | --- |
| `MORPHEUS_EVIDENCE_TEXT` | a mark of the text itself, `_` or `^` |
| `MORPHEUS_EVIDENCE_SPELLING` | the letter, a diphthong, a circumflex, an iota subscript |
| `MORPHEUS_EVIDENCE_ACCENT` | the place of the Greek accent |
| `MORPHEUS_EVIDENCE_MARKED` | a mark of the stem library |
| `MORPHEUS_EVIDENCE_UNMARKED` | the lack of one in a word that it has: most often a short vowel |
| `MORPHEUS_EVIDENCE_READINGS` | nothing: the readings of the word disagree, or the poets do (*mihi*, *illius*) |
| `MORPHEUS_EVIDENCE_METER` | the meter alone |
| `MORPHEUS_EVIDENCE_NONE` | nothing: the word is unknown |

`MORPHEUS_QUANTITY_UNKNOWN` is also the answer for an unmarked vowel in a closed
syllable, because the stem library often leaves out the mark there.

| `flags` | Meaning |
| --- | --- |
| `MORPHEUS_SYLLABLE_ELIDED` | not heard; the weight is `MORPHEUS_WEIGHT_NONE` |
| `MORPHEUS_SYLLABLE_PRODELISION` | the *e* of Latin *est* or *es*, lost (with `_ELIDED`) |
| `MORPHEUS_SYLLABLE_SYNIZESIS` | two vowels that make one syllable; with `_ELIDED`, the last of a word and the first of the next, as in ἢ οὐχ |
| `MORPHEUS_SYLLABLE_CORREPTION` | a long vowel shortened before a vowel |
| `MORPHEUS_SYLLABLE_HIATUS` | a final vowel kept before that of the next word |
| `MORPHEUS_SYLLABLE_CLOSED` | heavy by position |
| `MORPHEUS_SYLLABLE_STOP_AND_LIQUID` | followed by consonants that may close it or not; `_CLOSED` is set too if they do |
| `MORPHEUS_SYLLABLE_LENGTHENED` | heavy for the meter only |
| `MORPHEUS_SYLLABLE_SHORTENED` | light for the meter only, though its vowel is long or consonants close it |
| `MORPHEUS_SYLLABLE_VERSE_END` | the last of a verse, whose weight is free |

The program `scando`, installed beside `cruncher`, prints the same judgements for
each line of its input; `scando -h` lists its options.

## Normalized analysis values

ABI 2 exposes only public `uint32_t` values. Person, number, tense, mood, and
degree are equality-tested enumerations. Gender, case, voice, dialect, and
geographic region are public masks and may combine values. The bridge converts
between these values and the engine's historical encodings; equality between a
public constant and an internal constant is never part of the contract.

`MORPHEUS_DEGREE_NONE` distinguishes an inapplicable degree from
`MORPHEUS_DEGREE_POSITIVE`. Irregular comparative and superlative markers are
normalized by the native bridge before a result is returned.

The record does not expose stem-type or derivation-type numbers. The public
part-of-speech classification replaces the useful lexical portion of those
internal identifiers. No stemlib record number is a supported ABI value.

Two text fields of `morpheus_analysis` are reserved, and always empty: `english_form` and
`domains`. The stem library labels some stems with the authors or the kinds of text where a
dictionary finds them (`*pind.`, `*trag.`), but the library does not copy these labels into
the record. Only the detailed text of the compatibility API (`cruncher -d`) has them, with
the stem.

## Public traits

`morph_flags` is an 11-byte public bitset covering
`MORPHEUS_MORPH_FLAG_COUNT` named traits. Trait values are zero-based
public indices, in alphabetical order up to 83, and then in the order in which
they were added. A new trait takes a free bit, without a new ABI version, so
ignore the bits that your code does not know. For trait `n`, inspect byte `n / 8` and
bit `1 << (n % 8)`. The bridge translates each selected historical flag into
this representation; raw engine bytes and sparse historical flag numbers are
not returned.

An analysis and a generated record have the flags of the word together with those of
its preverb, stem and ending. For the same form, they are usually the same: see
[the limits](#what-the-flags-do-not-say) below. Only `mixed-dialects` is proper to
[generation](#greek-lemma-generation). Stem
flags such as the irregular comparative and superlative markers therefore set
the generated record's degree as they set the analysis's.

The Node.js binding exposes the same indices through `MorpheusMorphFlag` and
returns either the public byte vector (`analyzeRaw()` and `generateRaw()`) or
stable names (`analyze()` and `generate()`); the Python binding returns the
byte vector from `analyze_raw()` and `generate_raw()` and the names from
`analyze()` and `generate()`, and `has_morph_flag()` accepts either.

### What the flags do not say

The flags are clues from the data and from the way in which the engine found the form.
They are not a full description of it. This holds from native release 0.11.0, with data
0.6.0.

**An absent flag denies nothing.** Several entries of a lemma may give the same form with
the same features. When they also agree on the class of the stem and on the marks of usage
(`late`, `poetic`…), analysis makes one reading of them:

- If one of the entries has no dialect, it is the ordinary form, and it stands alone: the
  flags, stem, and crasis of the entries that have a dialect are left out.
- Otherwise, the reading has the dialects of all, and a flag when, for each of these
  dialects, one of the entries has it. A flag that is true in only some of them is left out.
  Generation, which gives each entry its record, has it there.

**Look at all the readings of a form.** Those that differ in more stay apart, even from one
entry: the engine reads εἶπον with an augment (`has-augment`), and without one
(`unaugmented`). An entry with more marks of usage is dropped, though, when one with fewer
covers its dialects.

**A flag that is present may come from one entry only**, when several entries have the same
dialects: *primus* is `irregular-superlative`, and a superlative, for one of its two
entries. `unaugmented` is the exception: all the entries that a reading unites must agree.

| Flag or field | Limit |
| --- | --- |
| `has-augment`, `unaugmented` | A past indicative may have neither, when the data give the form or the stem with its augment: ἦν, ᾔει, ἐπέθεσαν. A few rare readings have both, such as `h)/noicen` in Ionic: 140 of the 257,979 readings of the forms of the Greek treebanks. |
| `reduplication` | Analysis gives it to the perfects that it derives from the present, such as πεφίληκα, and not to those whose stem is in the data, such as λέλυκα. Generation does not give it to the perfects. Some aorists have it too: ἤγαγον. Use the tense to find the perfects. |
| `raw-preverb`, `elided-preverb`, `syllabic-augment`, and Latin `has-preverb` | Generation leaves the first two out of nearly all Greek forms where analysis gives them, and the others out of some. |
| `poetic` | A preverb in apocope makes a form poetic. With `MORPHEUS_OPTION_DIALECT_HOMERIC` alone, only the spellings that the table of preverbs marks keep the flag: `ka/bbale` does, `ka/tqane` does not. |
| `unaspirated-preverb` | In a compound of ὑπό or ὑπέρ, it may belong to the preverb before them: `katupe/reisi`. |
| `apocope`, `dissimilation`, `unaspirated-preverb` | Data 0.6.0 leave them out of the analysis of 57 entries, since earlier engines gave them to the other readings of the same word too (#289). |
| `enclitic`, and any flag of an entry | An error of the data stays: νῦν is `enclitic`. |
| `stem`, `crasis` | One text for all the entries that a reading unites: the longest stem, and the first crasis in the order of the beta code. It may not be the only one possible. |
| `geographic_region` | A reading has a region only when all its entries have one. Nearly all are `laconia`, from endings in the data. |

The flags do not depend on the order of the entries in the data. The stem, the crasis, and
the region might, for entries that also differ by a mark of usage. No form of the Greek
or Latin treebanks shows it. The order of the readings in a result does depend on it.

## Fixed-capacity text

Every text field is NUL-terminated. At most `capacity - 1` bytes are copied.
`morpheus_result_truncated_fields()` reports any truncated field; zero means all
text was complete. The bindings' semantic APIs return named truncated fields,
while their raw APIs preserve the mask.

## Request options

Options are scoped to one `morpheus_analyze()` call. State is restored before
returning on success or failure.

| Option | Effect |
| --- | --- |
| `MORPHEUS_OPTION_STRICT_CASE` | Requires the requested capitalization path. |
| `MORPHEUS_OPTION_IGNORE_ACCENTS` | Compares forms without their accents. A Greek word in a vowel without its breathing (`en`, `*aqhnai`) has the readings of both breathings. Any other Greek word not found as it is written is searched again with each. |
| `MORPHEUS_OPTION_VERBS_ONLY` | Restricts results to verbal forms. |
| `MORPHEUS_OPTION_NO_CRASIS` | Disables crasis expansion. |
| `MORPHEUS_OPTION_QUICK` | Stops after the first successful dictionary class: indeclinables, nominals, then verbs. Each spelling tried (lowercase, crasis) has its own search. |
| `MORPHEUS_OPTION_HQ_DICTIONARY` | Uses the optional HQ dictionary backend. |
| `MORPHEUS_OPTION_DIALECT_*` | Combines one or more public Greek dialect masks. |

Dialect options are converted to the internal mask by the bridge and are
invalid for Latin or Italian contexts. Unknown option bits are invalid.

## Stemlib validation

Context creation verifies the language-specific rule, dictionary, ending, and
derivation files before analysis. This catches deployment errors but does not
fully validate historical binary formats; differential fixtures remain the
integrity check for distributed data.

## Historical compatibility API

The compatibility API exists for `cruncher` behavior and migration testing.
Include `<morpheus/compat.h>` explicitly. Its formatter flags retain their
historical octal layout, and the implementation remains on the MPL side of the
licensing boundary. New integrations should include only
`<morpheus/morpheus.h>` and use structured results.
