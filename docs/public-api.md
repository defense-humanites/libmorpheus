<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Public C API

`<morpheus/morpheus.h>` defines the normalized structured API. Historical
`cruncher` formatting is deliberately isolated in `<morpheus/compat.h>`.
The shared library hides every other symbol, and both headers are C-compatible
from C++.

## Versioning

The current project version is 0.8.0, the SONAME major is 1, and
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
| `MORPHEUS_INTERNAL_ERROR` | Internal state or arithmetic failure. |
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
| `morpheus_generate()` | Produces normalized forms for one Greek lemma. |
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
| `morpheus_compat_analyze()` | Produces historical `cruncher` text and counts. |
| `morpheus_compat_output_data()` | Returns borrowed formatted bytes. |
| `morpheus_compat_output_length()` | Returns the formatted byte count. |
| `morpheus_compat_output_analysis_count()` | Returns the analysis count before formatting. |
| `morpheus_compat_output_lemma_count()` | Returns the distinct-lemma count. |
| `morpheus_compat_output_free()` | Destroys compatibility output. |

Analysis inputs are explicit-length byte sequences. They need not end in NUL,
but an embedded NUL is invalid.

## Greek lemma generation

Latin generation has the same functions and the same contract; what is proper to
it is in [Latin lemma generation](#latin-lemma-generation) below.

> [!CAUTION]
> The generation implementation and its public generation functions are
> experimental. Their interfaces are tested (differential, isolation,
> failure, portability, and sanitizer coverage); the qualification will be
> lifted once generation meets both properties below and both are measured.

Generation is the inverse of analysis. It returns the forms that the
analyzer accepts for a lemma, built from the same stems and ending tables,
and aims at two properties:

- every generated form analyzes back to its lemma, with the same tense and
  mood;
- every form that analysis recognizes by its preverb, stem and ending,
  attested or not, can be generated.

The second stops there. Analysis does something else too: it tolerates
spellings that differ from the form, such as a crasis, an iota adscript, or an
accent that belongs to another word. Generation does not return these
([Measures](#measures) lists them).

These forms include dialectal, poetic and late variants, endings that a
source forces, and regular principal parts that no text may attest. They
carry the dialect and usage flags of the stem data, not attestations. A
form's dialects are those that its preverb, augment, stem and ending all
allow, the parts that name no dialect aside; a form whose parts name none is
dialect-neutral.

The parts of a form may name dialects with nothing in common: the lyric
ἁλίοιο has a Doric stem and an epic ending, and τιμήσωντι an Attic-Ionic
stem and a Doric ending. Analysis reads such mixed forms, with the
dialects of every part, and generation returns them with the same label. They
belong to none of these dialects: τιμήσωντι is labelled Attic, Ionic and Doric,
and is neither Attic nor Doric. The flag `mixed-dialects`
(`MORPHEUS_MORPH_FLAG_MIXED_DIALECTS`) marks them, and **a request that names a
dialect leaves them out**. Without a filter, the paradigm is what analysis
accepts; with one, it is that of the dialect. Code that filters the records itself
by their dialects has to look at the flag.

A verb's own records may list its verbal adjective in -τός (`:aj:fert os_on
reg_conj` under φέρω). Analysis reads φερτός as a lemma of its own, never
as a form of the verb, so generation returns it under that lemma only, and
leaves out every `os_on` or `os_h_on` adjective record of a verb; the
verbal adjective in -τέος, a `verb_adj2` record, stays with the verb, as
analysis reads it.

Analysis also reads an indicative imperfect, aorist or pluperfect without
its augment, as Homeric or Ionic, for every verb. Generation returns these
forms after the others, flagged `unaugmented`, with every reading of each
(ἄγον, ἀγορήσατο, ἀπόλυον): λῦον is an imperfect as well as a participle.
As analysis does, it labels them with the dialects their parts name, within
Ionic and epic, or Homeric and Ionic when their parts name none. When their
parts name only other dialects, the form is a mixed one, as above. An Attic
or common dialect filter therefore leaves out the forms of this pass. Other
forms carry the flag from the stem data or the ending tables (the epic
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

Generation thus returns what analysis accepts, not what texts attest. It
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

**From the form to the lemma.** On 1,500 lemmas of the Alpheios data, 99.70 %
of the 477,702 generated forms analyze back to their lemma with the same tense
and mood; on 120 listed compounds, 97.36 % of their 991,042 forms, one in three
read; on 60 compounds of several preverbs, 98.74 % of 563,162, one in five read
(seed 78). Before the mixed forms and the variants below were generated, the
first two figures were 99.93 % of 320,154 forms and 97.44 % of 370,868. The
failures gather in a few verbs: three quarters of those of the 120 compounds are
forms of συναΐσσω and καταΐσσω.

**From the text to the lemma.** Of the 419,145 tokens of the Perseus treebank
(AGDT 2.1) that analysis reads as nouns, adjectives, pronouns, verbs or
indeclinables, 97.87 % have every one of their readings generated (95.17 %
before), capitals, the acute that an enclitic adds and the diaeresis aside. The
readings that are still missing come nearly all from the spellings that analysis
tolerates. Four in ten are τοῦ and τῷ, read under τις beside the article:

| Reading | Example |
| --- | --- |
| crasis, also of a preverb | κἀγώ, τοὔργον; προὔχοντι |
| an iota adscript, or a subscript read as one | νωΐ as νόῳ; πάλαι as πάλᾳ |
| ξυ- for συ- in nouns, ττ for σσ, tried when nothing else is found | ξυμμάχων |
| a suffix | ἅπερ, οἴκονδε |
| the accent of another word, on a clitic | τοῦ, τίνα under τις; πῶς under πως |
| an accent that analysis overlooks on a word that is no clitic | παῖσον under παίζω |
| the preverb of a stem taken from a `:de:` line ([below](#compound-verbs)) | κούρη as κουρέω |

`morpheus_generate()` accepts an explicit-length Greek Beta Code lemma. It
applies the generation-index canonicalisation rules (initial `!`, hyphens,
quantity marks, and diaeresis marks are removed), preserves duplicate
morphological interpretations and dual forms by default, and returns records
in a deterministic total order. Results own all text and remain valid after
their context is closed.

Pass `NULL` options for defaults, including a 131,072-record limit (4,096 before
0.6.0 and 65,536 up to 0.8.0, which some compound verbs exceed). A non-NULL
`morpheus_generation_options` must set
`MORPHEUS_GENERATION_OPTIONS_VERSION`, its complete `struct_size`, and may set
a limit up to `MORPHEUS_GENERATION_MAX_LIMIT` (131,072). Zero trait fields mean
no filter. Equality-valued traits select one value; dialect, region, gender,
case, and voice fields accept their documented masks. Dialect-neutral forms
match any requested dialect, and forms of mixed dialects none. `MORPHEUS_GENERATION_EXCLUDE_DUALS` removes dual
records and conflicts with an explicit dual-number filter.
`MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS` returns a compound verb's
plain forms without its [preverb variants](#compound-verbs); versions before
0.6.0 reject it.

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

A compound also returns the variants of its preverbs that analysis accepts,
each with its flags. `rule_files/raw_preverbs.table` lists most of them:
apocope (ἄμβαλε, κάββαλε, ὕββαλε: `apocope`, `poetic`), ἐς for
εἰς (`short-eis`), ξυν- for συν- (`sigma-to-ci`), ἐνι- for ἐν-, ποτι- and
προτι- for προσ-, πεδα- for μετα-, παραι-, ὑπαι-, ὑπειρ-, and the augment
before the preverb in the augmented indicative (ἠνάβληντο, ἠφίει:
`preverb-augment`). Analysis finds four more by the sounds that meet, and so
does generation:

- any preverb in -α or -ο cut before a consonant (`preverb2.c`): ἀν-, ἀπ-,
  κατ-, παρ- (ἀνστάντες, κάτθεσαν, παρθέμενοι: `apocope`, `poetic`). ἀν- and
  ἀπ- are not read after a preverb in -ς, nor καφ- before a φ;
- the preverb kept whole before a vowel, an ρ, or a consonant that would change
  its ν (ἐπιήνδανε, ἐνπίμπλημι: `raw-preverb`, `poetic`);
- the consonant of the stem doubled after the preverb (ἀπολλήγω:
  `doubled-consonant`), which is epic;
- the unaspirated preverb before a rough breathing (ἀπίκετο, κατίστη:
  `unaspirated-preverb`), which is Ionic. When the parts of the form name only
  other dialects, analysis labels it with every dialect, and so does generation;
  like the other mixed forms, a request that names a dialect leaves it out.

A variant returns only the forms its flags change, with every reading of each
(ξυνέβαλλον, first singular and third plural), and only those that the
table spells so. In a compound of several preverbs, ἐς, ξυν-, ποτι- and the
like may stand anywhere (ξυνεπέθετο), while the variants that depend on what
follows are those of the last preverb, and no preverb is kept whole.
`MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS`
leaves all the variants out. A paradigm for a reader wants it: most of the cuts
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
  the table lists for ἀμφί, ἀντί, περί and πρός (ἀμφ-, ἀντ-, περ-, προτ-),
  which the engine would also produce before a consonant. In a compound of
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
`MORPHEUS_STEMLIB_ERROR` until a valid index is deployed, and also when
`Greek/stemsrc/vbs.cmp.ml`, the list of compound verbs, is missing or empty.

### Latin lemma generation

A Latin context generates too, since native release 0.9.0; before, the call
returned `MORPHEUS_INVALID_ARGUMENT`, as it still does for Italian. It reads
`<stemlib_path>/Latin/gener.index`, so that one stem library can hold the index
of each language, and `Latin/stemsrc/vbs.cmp.ml`. A library without this index
gives `MORPHEUS_STEMLIB_ERROR`, and so does the index of the other language at
its place.

- The lemma is in Latin letters, with *v* and *j* as the data have them.
- When no lemma has the name asked, but numbered homographs do, the result has
  the forms of each, under its own lemma: `dico` gives those of `dico#1` and
  `dico#2`.
- A compound has the forms that join its preverb as its name does (*affert*,
  *attulit*) and, as preverb variants, those of the other spellings that analysis
  reads (*adfert*, *adtulit*). `MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS`
  leaves the latter out.
- Surfaces mark the quantities as the data do, with `_` and `^`.
- Augments, movable ν, accents, and duals are Greek, and Latin has none of the
  passes above.

[Latin generation](gener-latin.md) gives the corpus, the rules, what is left out,
and the measures.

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

## Public traits

`morph_flags` is an 11-byte public bitset covering
`MORPHEUS_MORPH_FLAG_COUNT` named traits. Trait values are zero-based
public indices, in alphabetical order up to 83, and then in the order in which
they were added. A new trait takes a free bit, without a new ABI version, so
ignore the bits that your code does not know. For trait `n`, inspect byte `n / 8` and
bit `1 << (n % 8)`. The bridge translates each selected historical flag into
this representation; raw engine bytes and sparse historical flag numbers are
not returned.

An analysis and a generated record carry the same flags for the same form:
those of the word together with those of its preverb, stem and ending. Only
`mixed-dialects` is proper to [generation](#greek-lemma-generation). Stem
flags such as the irregular comparative and superlative markers therefore set
the generated record's degree as they set the analysis's.

The Node.js binding exposes the same indices through `MorpheusMorphFlag` and
returns either the public byte vector (`analyzeRaw()` and `generateRaw()`) or
stable names (`analyze()` and `generate()`); the Python binding returns the
byte vector from `analyze_raw()` and `generate_raw()` and the names from
`analyze()` and `generate()`, and `has_morph_flag()` accepts either.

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
| `MORPHEUS_OPTION_IGNORE_ACCENTS` | Enables accent-insensitive fallback. |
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
