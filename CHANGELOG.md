<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Changelog

This file records user-visible changes to the supported `libmorpheus` runtime.
Historical standalone utilities are outside the release contract. Stemlib data
changes are recorded separately because the native installation does not ship
the corpus.

## [Unreleased]

### Changed

- Node.js binding 0.10.0 (`docs/release-node-0.10.0.md`) and Python binding 0.10.0
  (`docs/release-python-0.10.0.md`) prepare the data of `@libmorpheus/data` 0.7.0 instead of
  0.6.0. They still declare native release 0.11.0.
- `@libmorpheus/data` 0.7.0 (`docs/release-data-0.7.0.md`), and version 0.10.0 of the Python
  package, give 57 Greek entries the flags `apocope`, `dissimilation`, or `unaspirated-preverb`,
  which only generation had (`lost-labels`, #289): κάδ, ἀμβολή, τριχός. They need native 0.11.0: an earlier one also gives
  these flags to other words, as `dissimilation` to τρίχα, "in three".
- Node.js binding 0.9.0 (`docs/release-node-0.9.0.md`) and Python binding 0.9.0
  (`docs/release-python-0.9.0.md`) declare native release 0.11.0 instead of 0.10.0, and
  prepare the data of `@libmorpheus/data` 0.6.0 instead of 0.5.0. They have the names
  `MorpheusAnalysisOption` and `AnalysisOption` (#229). C ABI 2 does not change.

### Fixed

- From `@libmorpheus/data` 0.7.0, and version 0.10.0 of the Python package, *comedit* and the
  other forms of the verb are read under *comedo*, and no longer `con-edo#1` (#295). *exedo*,
  *ambedo*, and *interfundo* also have their names, where a part of their forms had one with a
  hyphen. Generation changes too: it gives the forms of `comedo`, and no longer knows
  `con-edo#1`, `ex-edo#1`, `amb-edo#1`, or `inter-fundo#1`, nor `conedo#1`, `exedo#1`,
  `ambedo#1`, or `interfundo#1`. `con-edo` alone gives the other verb, `con-edo#2`.
- The same data have a short *e* in *abiete*, *ariete*, *pariete*, and the other cases of these
  nouns, but for their nominative (`latin-short-cases`, #327). *aries* is masculine. The Latin
  generation index changes with them.

## [0.11.0] - 2026-12-26

Target project version: **0.11.0**. C ABI: **2**. Shared-library SONAME: **1**.

This native release reads more words: with the option that ignores accents, Greek ones without
their breathing; Latin ones with *u* for *v*. Its flags say more, and no longer depend on the order of the data.
Generation gives the elided forms of ἀμφί, and leaves out forms that analysis does not read.
The C ABI does not change. It is the release WebAssembly binding 0.8.0 is compiled from and
declares. The releases published since 0.10.0 (WebAssembly 0.7.1, Node.js and Python 0.8.0,
and `@libmorpheus/data` 0.6.0) are listed below; the Node.js and Python bindings will declare
this release in their next versions.

### Changed

- **A Greek or Latin stem library without `stemsrc/vbs.cmp.ml`, the list of compound
  verbs, is refused when the context opens**, with `MORPHEUS_STEMLIB_ERROR`. It opened,
  and the first compound failed with `MORPHEUS_INTERNAL_ERROR` (#290).
  `Morpheus.requiredFiles()` of the WebAssembly binding lists the file. The data that the
  packages acquire have it.
- **With `MORPHEUS_OPTION_IGNORE_ACCENTS`, a Greek word in a vowel without its breathing
  has the readings of both.** Names were not found, since the breathing to try was put
  before the asterisk: `*aqhnai`, `*eurwph`, `*ellas`. Other words stopped at the first
  one found: `en` was only a form of εἰμί, and never ἐν, nor `ws` ὡς. Words in rho are
  found too (`*rodos`, `rhtwr`). So the option finds the right lemma more often, among
  more lemmas: 2.5 for a common word in a vowel, instead of 1.6. Without the option,
  nothing changes (#298).
- **More Latin words have a reading** (#295). A *u* is tried as a *v* after a consonant
  too, inside a word: `ceruical`, `conseruatio`, `UUA`. *exs-* is tried for *ex-* in the
  words that also have an *i* that may be a *j*, `expatiaveritis`, and before a vowel
  when the word has no reading, `exultate`. The compounds of *edo* are in *com-*,
  `comedit`, and no longer *con-*; their name is still `con-edo#1`. Of the 958,229 words
  of six annotated corpora, 374 have their first analysis, 23 of them a wrong one, 365
  gain the right lemma, and none loses a lemma. Three epics have 25 more verses with a
  sure scansion.
- **An apostrophe before a Latin word is a quotation mark**: `'rosa` is *rosa*. The rule of
  Greek aphaeresis put *e* before it, so that most of these words had no reading, and some
  a false one (#295).
- The Latin contractions follow `MORPHEUS_OPTION_STRICT_CASE`: `NOSSE` is no longer read
  as *nosse* with it (#295).
- **Forms have the regions that the data give them**, `laconia` or `boeotia`, in analysis and
  in generation: `geographic_region` was always empty, and a request with one returned
  nothing (#301).
- The options of `analyze()` have the name `AnalysisOption` in Python, and
  `MorpheusAnalysisOption` in Node.js and WebAssembly, like those of generation and
  scansion. `Option` and `MorpheusOption` are deprecated, and stay as other names of the
  same objects until the next major version. In Python, `repr()` and the pickled values
  have the new name, which an earlier version of the package cannot load. C does not
  change (#229). WebAssembly binding 0.8.0 has the new name, and the next versions of the
  two others will.
- **Four labels of Greek readings are no longer lost, or false** (#297): `has-augment`, when
  another augment comes first in the tables, `a)=gon`; `poetic`, after a preverb in apocope,
  `ka/tqane`; `unaspirated-preverb`, which whole forms with a smooth breathing had,
  `a)/peimi`, `sunapie/nai`; and `crasis`, which could pass from one reading to another. No reading is
  added or lost.
- **The flags of a reading that unites several entries no longer depend on the order of
  the entries** (#201). It had those of the first one read. It now has the flags that are
  true in each of its dialects, whichever entry says so, but for `unaugmented`, which all
  of them must say. Most of the changes add one: `person-name` to Ἕκτωρ, `contracted` to
  ἀνδρῶν, `no-comparison` to *ago*; and *primus* is a superlative, as one of its two
  entries says. The stem is the longest, with its accents and marks of quantity. No
  reading is added or lost.
- **Generation gives the compounds of ἀμφί their elided forms**, with the flag
  `elided-preverb`: ἀμφέβαλε, ἀμφεκάλυψε, ἄμφεπε, beside ἀμφιέβαλε (#243). Without the
  preverb variants, nothing is added. These compounds have about a quarter more forms.
- **Generation no longer gives forms of compounds of several preverbs that analysis
  cannot read** (#304): two augments (προεπαρελάμβανον), a spelling that stands only at
  the beginning of a word (διύββαλλε), or ἐνι- between two preverbs (προενικατοίκιζε).
  προσηνέβαλλον, which analysis reads, stays.
- **Generation no longer gives a verb the nouns and adjectives of its derivation**, which
  analysis never gives to it: βλής under βάλλω, δράνης under δραίνω (#279). The verbal
  adjective in -τέος stays. The verb λαμβάνω loses λαβητέος, which the data file
  otherwise, and that no analysis reads. 13 verbs change.
- **A hyphen in a Latin stem no longer makes the same form come twice** (#300): `nequam`
  gave *nēquam* from `ne_quam` and from `ne_-quam`. A compound no longer repeats a form of
  its own records either: 103,034 records fewer, of 5,808,341, and no spelling lost. Nearly
  all had the flag `has-preverb`, which 844 compounds, such as *abbrevio*, no longer have
  on any form. 2,203 records still repeat another, where the data have two stems for one
  form, as in *assideo*.
- WebAssembly binding 0.7.1 (`docs/release-wasm-0.7.1.md`) corrects 0.7.0 for the
  bundlers (see below). Its module is that of 0.7.0, compiled from native 0.10.0.
- Node.js binding 0.8.0 (`docs/release-node-0.8.0.md`) and Python binding 0.8.0
  (`docs/release-python-0.8.0.md`) declare native release 0.10.0 instead of 0.9.1,
  and so are faster and have its corrections of dialects and paradigms. C ABI 2 and
  `@libmorpheus/data` 0.5.0 do not change.

### Deprecated

- **The historical text interface is deprecated**: `<morpheus/compat.h>`, with its six
  functions, `cruncher`, and `analyzeCompat()` with `MorpheusCompatFlag` in WebAssembly.
  Nothing changes in this version. They stay in all those of ABI 2, and will not be in
  ABI 3, which has no date. Use `morpheus_analyze()`, or `analyze()`: [Coming from another
  Morpheus](https://libmorpheus.humanites.fr/c/cruncher#coming-from-another-morpheus)
  tells which field has each part of the text. Two things have no field: the classes, and
  the traits of each part of a form, which `cruncher` writes with `-d`, `-i` and `-p`.

### Fixed

- Greek compounds that had no reading are found (#296, #305): those of three preverbs,
  the last of them rough, `sugkaqupokri/nw`, beside `sugkatupokri/nw`, which is still
  read and has the flag `unaspirated-preverb`; whole forms after a preverb in apocope,
  `a)mba=te`, unless prose is asked for; and the verbs in ἀϋ-, `a)nh/usen`, `e)phu/thse`.
  `proskakta/menai` is no longer a form of προσκτείνω. These forms are rare: of the
  1,228,287 words of the Greek treebanks, 5 change. None loses a lemma, and two gain a
  false one.
- Generation spells these compounds in the same way, `sugkaqup-`. It puts the augment
  before a third preverb too, beside the ordinary form and with the flag
  `preverb-augment`: `prosephnw/rqwsa` of προσεπανορθόω.
- The scansion tries *pariete*, *parietibus* with their *i* as a consonant, as it does
  *abiete* and *genua*: it marked the letter after it. The penalty of *Aeneid* II, 442 goes
  from 1205 to 725. Two more verses of the *Aeneid* have a sure scansion, and none loses it;
  the *Metamorphoses* and Lucan do not change (#306). Alone, *pariete* now has the long *e*
  of the data, as *abiete* already had, where the wrong mark left it in doubt. This *e* is
  short: the data are to be corrected.
- When the entries of one stem are too long to be joined, analysis fails with
  `MORPHEUS_INTERNAL_ERROR`. It left out those that did not fit, and their readings,
  without an error. The scansion of a text that has such a word fails too. The published
  data do not reach this limit, which concerns those who add entries (#299).
- Analyzing in Latin a word of which nothing is left, such as `+`, no longer reads memory
  that was never written (#294). Nor does generation read past an ending that is
  shorter than what a record asks for (#302). No result changes.
- `@libmorpheus/data` 0.6.0 (`docs/release-data-0.6.0.md`), and the Greek data that the
  next Python package corrects, have entries that analysis never found
  (`unread-entries`): 24 nouns in -γξ (ἀλάλυγξ), the compounds of παῖς (ἀγλαόπαις), the
  plural of Χόες, Βεθήλ, the singular of Ἀκτορίων, ἔσκυλκε… 36 lemmas have an analysis
  and a paradigm for the first time. The Greek generation index changes with them.
- The same data have the labels that 92 Greek entries lacked, though their source gives
  them (`lost-labels`, #280): genders (χαλκῆς, from χαλκεύς, is no longer feminine),
  misspelled labels (ἠμπέσχε is a third person). λιπεῖν is only a form of λείπω, and
  paradigms lose wrong forms, such as ἀφηλικεστατώτατος.
- With their Greek generation index, 39 lemmas have their singular: Σάτυρος, Στωϊκός,
  Ἀντιγονίδης, Γοργών… The source labels them as groups, and generation only gave the
  plural (#286).
- Greek headwords without their breathing, or with a misplaced one, are corrected
  (`wrong-headwords`, #291): ἰσόδομος, Ἱεραπολίτης, Ἀττικίων… are analyzed. Those that
  repeated a right one are gone, such as `*euripi/dhs`.
- The active participles of the Greek future perfect are participles, and no longer
  indicatives (`future-perfect-participles`, #303). Their neuter has its accent: ἑστῆξον.
- The Latin data of the same packages have entries that analysis never found
  (`latin-unread-entries`): 57 names in *-as* (*Antagoras*), *Adiatorix*, *progener*,
  *licenter*, *sion*, and *Herbesus*, which was read under *Hegeas* (#277, #278). 22
  others take the label that their source gives (`latin-lost-labels`): *lis* is
  feminine, *compos* has its genders (#280). The Latin generation index changes with
  them, and gives *Cyclops* and *Academicus* their singular (#286).
- *revertit* and the other forms of the verb are read under *reverto*, no longer *revorto*.
  Generation still accepts both (#275).
- The `runtime` subset of `@libmorpheus/data` 0.6.0 leaves out six files that the
  runtime never opens, of which `Greek/stemsrc/lemlist` is the only large one: the Greek
  files of Alpheios take 399 KB less (about 120 KB once compressed), those of Perseids
  590 KB less (176 KB), and the Latin ones 557 bytes less (#283). A program that reads
  `lemlist` itself needs the full subset.
- Generation no longer gives the forms of three doubtful patches: `dein-`
  under δινεύω, `melitt-` under μελιτόομαι, and `sten-` under στείνω (#304). Analysis never
  read them under these lemmas.
- From WebAssembly binding 0.7.1, `createMorpheus()` finds `morpheus.wasm` in the
  production build of a bundler that renames it, such as Vite. It asked for the
  former name, and failed with HTTP 404 unless `moduleUrl` was given. The build no
  longer holds a second copy of `morpheus.mjs` either. `moduleUrl` works with
  webpack, which took it for a module of the bundle.
- From Node.js binding 0.8.0, `libmorpheus-setup --dataset perseids --with-gener`,
  and `setupMorpheus()` with these options, prepare the Latin data with the index
  that generation needs. They refused it, though `@libmorpheus/data` has
  prepared it since 0.5.0 (#240).

## [0.10.0] - 2026-12-22

Target project version: **0.10.0**. C ABI: **2**. Shared-library SONAME: **1**.

This native release is faster: about three times for the analysis of Greek, and
nearly twice or a little more for that of Latin and for most paradigms. It also corrects labels of dialect:
a request for one no longer misses forms of its own, and no reading is labelled of
all nine at once. No analysis is added or lost without an option of dialect, and
the C ABI and the data do not change. It is the release WebAssembly binding 0.7.0 is
compiled from and declares. The binding releases published since 0.9.1 (Node.js
0.7.1 and Python 0.7.1) are listed below; both bindings declare this release in
their next versions, 0.8.0.

### Faster

- Greek words are analyzed about three times as fast, and Latin ones nearly twice
  (63,492 Greek forms in 8 seconds instead of 24, 27,409 Latin ones in 0.9 instead
  of 1.6, with `cruncher`), and scansion with them. The analyses are the same, in
  the same order. An ending is compared by its letters before its grammar, the
  endings of a stem are no longer sorted by copying them all, and a context
  remembers the verb stems, the preverbs and the keys that it looked for last,
  since a Greek word is read two or three times. A context takes some 50 KB more.
- Generation takes a little less than half the time (14,609 Greek lemmas, six
  million forms, in 9 seconds instead of 22; παρίστημι, 21,197 forms, in 87 ms
  instead of 205). The records are the same, in the same order.

### Changed labels of Greek analyses

- **A compound of several preverbs is no longer called Ionic for the breathing
  of its verb.** ἐπανίσταται, μετανίσταται and ἀπανίστασθαι were labelled `ionic`
  alone, with the flag `unaspirated-preverb`, as if ἐπί had to become ἐφ- before
  ἀν-. The flag stays on a preverb before ὑπό and ὑπέρ (κατυπέρκειται). Generation
  already had these labels right.
- **No reading is of every dialect any more.** A reading with an unaspirated
  preverb whose parts exclude Ionic had all nine dialects, `paradigm` and `prose`
  included, and so passed any filter: κατελεῖν under καθαιρέω, ἐπαίρει under
  ἐφαιρέω. It is `ionic`, as ἀπίκετο is. An exhaustive generation request labels
  these forms in the same way, which may change the order of its records.
- Of 63,492 Greek forms of the treebanks, 440 change (851 of 392,025 words), in
  their dialects or in this flag only. Without an option of dialect, none gains or
  loses a reading. With one that excludes Ionic and Aeolic, about twenty lose a
  reading that was labelled Ionic or of every dialect: ἀπαντήσει under ἀπό, ἀντί
  and ἵημι, with `attic`.

### Fixed in generation

- An exhaustive request has every form of the default. It left out a form that
  came after one of the same reading in mixed dialects, or in other ones, and a
  filter then found nothing: φέρω had no Ionic ἐνεικέατο and ἄγω no epic ἄχθεν,
  which the default gave. Of 700 lemmas, 32 lacked such forms; the exhaustive
  paradigms of the 700 grow by 0.2 % in all.
- A request for a dialect no longer misses a form that another variant gave first
  in other dialects. With `ionic`, there was no unaugmented ἔχον or γράψα, which
  came as epic alone. Without options, such a form now comes again, with its
  other dialects, most often Homeric and Ionic: 0.05 % more records over the
  lemmas of the index, and 0.18 % over the listed compounds, of which 4,214 in
  18,963 change. None loses a record. καταβάλλω has 6,673 instead of 6,605, and
  ἵημι 2,900 instead of 2,890.
- In Latin, the variants of a preverb no longer change the other forms of a
  compound. *erapienda* and other forms of 24 compounds had the flag
  `no-comparison` or not, depending on
  `MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS`: comparing the two requests, as
  `docs/gener-latin.md` advises, took them for variants.

### Added

- `@libmorpheus/wasm/names`, a new entry of the WebAssembly package:
  `nameMorpheusAnalysis()`, `nameMorpheusGeneration()` and
  `nameMorpheusScansion()` give a record the names of the Node.js binding in
  place of its codes; `hasMorpheusMorphFlag()` tests a flag by name; and the
  constants `MorpheusTense`, `MorpheusCase` and the others serve the filters of
  `generate()`. The records of `analyze()`, `generate()` and `scan()` do not
  change. It comes with WebAssembly binding 0.7.0.

### Changed

- Node.js binding 0.7.1 (`docs/release-node-0.7.1.md`) and Python binding 0.7.1
  (`docs/release-python-0.7.1.md`) declare native release 0.9.1 instead of 0.9.0,
  and bring the changes announced for them under 0.9.1 below. C ABI 2 and
  `@libmorpheus/data` 0.5.0 do not change.

## [0.9.1] - 2026-12-22

Target project version: **0.9.1**. C ABI: **2**. Shared-library SONAME: **1**.

This native release corrects 0.9.0. A short Latin word can no longer keep the
analyzer busy for minutes, and the Linux x86-64 package runs again on processors
without AVX2. The analyses of real words do not change, nor do the C ABI and the
data. It is the release WebAssembly binding 0.6.1 is compiled from and declares.
The binding releases published since 0.9.0 (Node.js 0.7.0 and Python 0.7.0) are
listed below; both bindings declare this release in their next versions, 0.7.1,
which also bring the changes that concern them.

### Security

- From their next versions, 0.7.1, the Node.js and Python packages carry the
  SHA-256 of the native archives that they install. Up to 0.7.0, they compare an
  archive with the checksum published beside it, so that whoever could replace one
  in the GitHub release could replace both. The `.sha256` file is no longer
  downloaded. Whatever the archive says, only the owner of an installed file may
  write to it.
- `fetchStemlib()` and `writeStemlib()` in WebAssembly refuse a path that leaves
  the root of the data (`..`, a backslash), and `fetchStemlib()` one that leaves
  the given address (`https://…`, `//…`, `/…`). A query in that address is left
  out: it was taken for a part of the path. A hostile list of files could
  overwrite a file in a directory mounted with `mountDirectory()`.

### Fixed

- **A short made-up Latin word no longer keeps the analyzer busy for seconds, or
  minutes.** `iuiuiuiuiuiuiuiunnnnnnnnnnnn`, 28 bytes, took 3 seconds, and one of
  59 bytes several minutes, during which nothing could stop it; `morpheus_scan()`
  reads each word of a verse in the same way. The limit that 0.7.0 set (#142) was
  on the *i* read as *j* alone, while the other spellings still multiplied. No
  more than 1,000 spellings of a word are now tried. A word that reaches the limit
  keeps the analyses found so far, usually none. The words with an analysis that
  were tried need about a hundred at most, and the analyses of 27,409 Latin forms
  do not change, in capitals or with *que* or *cumque* either. A service that
  analyzes Latin words from anyone should upgrade, and still limit the length of
  its texts: 4,096 bytes of such words, scanned without a meter, take half a
  minute.
- The Linux x86-64 library, `cruncher` and `scando` run on every x86-64 processor
  again, as will the Node.js addon from 0.7.1. From 0.4.4 to 0.9.0, they were
  built by a compiler that targets x86-64-v3 unless told otherwise, and stopped
  with an illegal instruction, or did not start, on a processor without AVX2
  (#242). They are now built on a runner whose compiler targets the baseline, and
  the release is refused if one of them needs more. Results and speed are
  unchanged.
- A field of 80 bytes or more in an index of stems, `steminds/nomind` or `vbind`,
  was written past its buffer: by up to two bytes, or, in an irregular verb form,
  by the whole of its length. The distributed data have none over 37 bytes: only
  damaged data, or a lexicon of one's own, could reach it.
- An irregular or indeclinable form whose record has a key that the tables of the
  data do not know no longer leaks a kilobyte each time that it is analyzed.
- `morpheus_compat_analyze()` returns `MORPHEUS_NO_MEMORY`, and no longer
  `MORPHEUS_OK` without a text, when memory fails at the very end.
- `cruncher` returns 1, with a message, when its output could not be written: a
  full disk left a truncated file and a success. A word without analysis, or one
  that it cannot analyze, still does not change what it returns.
- `cruncher -P -e` no longer gives a word without inflection, such as an adverb,
  the number, gender and case of the word before it. The flag
  `MORPHEUS_COMPAT_ENDING_INDEX` had the same fault.
- From 0.7.1, the types of the Node.js package accept several values of a filter
  that is a mask, as the library does: `MorpheusGender.Masculine |
  MorpheusGender.Neuter` was a TypeScript error. The fields are `dialect`,
  `geographicRegion`, `gender`, `grammaticalCase` and `voice`.
- Values that no code can be are refused instead of being read as another one, in
  WebAssembly 0.6.1, and in Node.js and Python from 0.7.1. In Python `tense=2**32`
  was no filter, `tense=1.9` was the present, and a language of `2**32` was Greek,
  as `NaN` was in Node.js; in WebAssembly the options `1n << 64n`, or the flags `2
  ** 32` of `analyzeCompat()`, were none. Python raises `TypeError` or
  `ValueError`, Node.js `TypeError` and WebAssembly `RangeError`. In Python, a
  number given as a string or a float is no longer accepted.
- A download that stops halfway says so in Python from 0.7.1, with
  `AcquisitionError`. It was a checksum mismatch, or `IncompleteRead`, which ended
  the commands with a traceback.

### Changed

- Node.js binding 0.7.0 (`docs/release-node-0.7.0.md`) and Python binding 0.7.0
  (`docs/release-python-0.7.0.md`) declare native release 0.9.0 instead of 0.8.0,
  and add `scan()` and the option `exhaustive` (see 0.9.0 below). Their commands
  acquire the Latin data with the corrections of `@libmorpheus/data` 0.5.0, which
  Node.js pins, and the Python command installs the Latin index with
  `--gener-index`. C ABI 2 does not change.

## [0.9.0] - 2026-12-21

Target project version: **0.9.0**. C ABI: **2**. Shared-library SONAME: **1**.

This native release scans Greek and Latin verse, and generates Latin. Greek
generation gives the homographs that the data number, and more of the forms
that texts have, while an exhaustive request returns all that analysis
recognizes. Analysis gives the same records over the same data, and the C ABI
is unchanged. It is the release WebAssembly binding 0.6.0 is compiled from and
declares. `@libmorpheus/data` 0.5.0 prepares the Latin generation index,
corrects more errors of the Latin data, and prepares a new Greek index
(`b3e0f813…`); the indexes prepared before stay valid. The binding releases
published since 0.8.0 (Node.js 0.6.0 and Python 0.6.0) are listed below; both
bindings declare this release in their next versions.

### Added

- `morpheus_scan()` judges the syllables of a Greek or Latin text: the quantity of
  each vowel and what tells it, the weight of the syllable, and the elisions,
  synizeses and shortenings. With a meter it scans a hexameter, a pentameter or an
  iambic trimeter, and gives the likeliest scansions with their penalties. It is
  experimental, and additive: the C ABI remains 2. `docs/scansion.md` explains how
  it works, how good it is and what it cannot do.
- `scando`, the scansion program of Morpheus, is installed beside `cruncher`. It is
  rewritten on `morpheus_scan()`: it reads lines and no longer single words.
  `-DMORPHEUS_BUILD_SCANDO=OFF` leaves it out.
- `scan()` in the Python, Node.js and WebAssembly bindings, on `morpheus_scan()`:
  `Meter` and `ScansionOptions` in Python, `MorpheusMeter` in JavaScript. Python and
  Node.js name the quantity, evidence, weight and flags of each syllable, and
  WebAssembly gives their numeric codes, with `MorpheusQuantity`,
  `MorpheusEvidence`, `MorpheusWeight` and `MorpheusSyllableFlag`. Each scansion
  also has its `pattern`: the signs of `scando`, without its separators. `scan()`
  needs a native library 0.9.0; with an earlier one, the bindings still open it
  and `scan()` alone fails. The Node.js addon
  must be rebuilt.

- `MORPHEUS_GENERATION_EXHAUSTIVE`, `exhaustive` in the bindings: all that analysis
  recognizes of a Greek lemma by a preverb, a stem and an ending. It adds the forms
  of mixed dialects, those of a rule that may be another verb's (νομίξω), and the
  preverb variants that the tables do not name (ἀπδίδωμι, but also ἐπιήνδανε). It
  serves to invert analysis, not to show a paradigm: most are forms that no Greek
  wrote. Nothing changes in Latin.
- `MORPHEUS_MORPH_FLAG_MIXED_DIALECTS` (84), `mixed-dialects` in the Node.js and
  Python bindings: a generated form whose parts name dialects with nothing in
  common, and which belongs to none of those that its record names. The layout
  of the records does not change, nor does C ABI 2.
- **Latin generation** (`docs/gener-latin.md`). `morpheus_generate()`, and
  `generate()` in the bindings, take a Latin lemma in a Latin context, and return
  the forms that the analyzer accepts for it: 5.4 million over the whole lexicon.
  Before, the call was an invalid argument, as it still is for Italian. The C ABI
  is unchanged.
  - It reads an index of its own, `Latin/gener.index`, prepared from the sources of
    Perseids: `@libmorpheus/data --dataset perseids --with-gener` prepares it, and
    the Python command installs it with `--gener-index`. The receipt names the
    language of the index (`generation.language`).
  - The data number the homographs, and a name without a number returns them all,
    with the lemma of that name if any: `dico` gives the forms of *dicare*
    (`dico#1`) and of *dicere* (`dico#2`), `amicus` those of the noun and of the
    adjective `amicus#1`.
  - A compound has the forms that its name spells (*affert*) and, as preverb
    variants, which a flag leaves out, the other spellings that the analyzer reads
    (*adfert*).
  - It is the inverse of analysis, like Greek generation: it also returns the active
    perfect of deponents (*causavi*, from *causor*), which late texts have, and, as
    other spellings, *abdedit* for *abdidit* or *traitum* for *transitum*.
  - Like Greek generation, it is experimental, and not a paradigm to learn from.

### Changed

- Node.js binding 0.6.0 (`docs/release-node-0.6.0.md`) and Python binding
  0.6.0 (`docs/release-python-0.6.0.md`) declare native release 0.8.0
  instead of 0.7.0, which finds words that a question mark, a quotation mark or
  inscription capitals hid (see 0.8.0 below). The data that their commands
  acquire are corrected, as by `@libmorpheus/data` 0.4.0, which Node.js pins.
  The generation index changes (`25ec6c82…`); C ABI 2 does not.
- **Greek generation gives more of the forms that texts have**
  (`docs/public-api.md`). Of the words of the Perseus treebank, 98.74 % are among the
  forms of the lemma that its annotators gave them, against 97.27 %, for a fifth
  more forms. It now has:
  - **the homographs that the data number**: a name without a number stands for
    all of them, each form under its own lemma. λέγω, ἀπορέω, ὁδός and ξένος gave
    nothing, since the data name them `le/gw2`, `o(do/s1`..., and ὥρα only the
    Ionic word, the season being `w(/ra2`. A numbered name gives that homograph
    alone;
  - every rule of a principal part that the tables give the verb, and not the first
    alone: πράττω beside πράσσω, τιμάσω beside τιμήσω, ἐθήρᾱσα;
  - Attic προὔ- (προὔβαλλον, προὔχω), and ξυ- in the nominals of σύν (ξύμμαχος) as in
    its verbs;
  - the apocopes that the table of preverbs does not spell (ἀνστάντες, παρθέμενοι),
    and the variants of the compounds of several preverbs (ξυνεπέθετο).
    `MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS` leaves them out, with προὔ- and
    ξυ-;
  - a few accents of the clitics: τινῶν, τινοῖν, σφίσι, ἕο, and ὥς as a conjunction.

### Fixed

- Greek generation applies the variants of a preverb to the irregular forms of a
  compound verb: ξύνθεσαν, ἔσθεσαν, κάτθεσαν. It took those with a personal
  ending for unchanged, and left them out.
- **Errors of the Latin data** (`docs/analysis-data-corrections.md`). The commands
  that acquire the Perseids data make three more corrections, which the paradigms
  of Latin generation brought to light. With them, the generator gives
  every form of the 58 reference paradigms, and the analyzer reads what it gives:
  - `latin-ending-tables`: the passive imperatives *amator*, *amantor*; *audire*
    for *audiere*; the supine, now an accusative and an ablative; the vocative of
    *consul*, *manus*, *res*; *audaci*, *audacia*; *acris*; the accusative *poema*;
    the gender of *acerrima*;
  - `latin-wrong-records`: *ferrem* is a subjunctive, *fiebam* an imperfect,
    *animalia* and *vectigalia* belong to *animal* and *vectigal*; *vi*, *pede*,
    *pedum*, *ossa*; *natus* is the participle of *nascor*; *pepulsi* and *ferreretur* are gone;
  - `latin-compound-verbs`: the list of compounds is in order, and names no nouns
    any more. *redeunt* is `redeo` and no longer `re-eo#1`, *reveretur* is
    `revereor`, and *senatat* no longer comes from *senator*.

  Over six annotated corpora, 388 more words have the lemma that the annotators
  chose, and 37 lose it, nearly all of them by the loss of a wrong reading. 75
  words, nearly all medieval spellings (*alie*, *iustitie*), lose their only
  reading, the vocative of a neuter that does not exist.
- **The compounds of ἵημι** (ἀφίημι, συνίημι, καθίημι and 67 others) receive all
  their forms from generation. The tool that prepares the generation index wrote
  the stems of ἵημι that occur only in compounds under a damaged name, where
  generation never found them. 70 lemmas gain 4,894 forms; no form is lost, and
  no other lemma changes. The generation index changes (`b3e0f813…`, with the
  rules above, instead of `25ec6c82…`): prepare it again with `--with-gener`. The library still reads the
  indexes prepared before; the Python command installs only the new one.
  Native 0.8.0 reads the new index, but takes the rules that it keeps for an
  exhaustive request for ordinary ones (νομίξω): keep the index of
  `@libmorpheus/data` 0.4.0 with it.

### Removed

- `src/scan/fullquantity.c` and the former `scando.c`, which were never compiled
  by the portable build.

## [0.8.0] - 2026-12-19

Target project version: **0.8.0**. C ABI: **2**. Shared-library SONAME: **1**.

This native release finds words that a question mark, a quotation mark, or
inscription capitals hid from the analyzer. It gives the late and poetic marks
of a Greek form dialect by dialect. Generation fails, instead of returning a
part of a paradigm, when a data file cannot be read. With the same data,
generation returns the same records, and the C ABI is unchanged. It is the
release WebAssembly binding 0.5.0 is compiled from and declares.
`@libmorpheus/data` 0.4.0 corrects errors in the data that it downloads, Greek
and Latin, and prepares a new generation index (`25ec6c82…`); the indexes
prepared before stay valid. The binding releases published since 0.7.0
(Node.js 0.5.0 and Python 0.5.0) are listed below; both bindings declare this
release in their next versions.

### Added

- `@libmorpheus/data` 0.4.0, and the next versions of the Python and Node.js
  commands that acquire the data, correct the Alpheios data before they write
  them (#197, `docs/analysis-data-corrections.md`). The first correction declares
  six inflection classes that the data use and do not declare. The analyzer and
  generation skipped their records, in 98 nouns, and so knew nothing of
  **Ἀπόλλων**, Βαραββᾶς, or Περπέννας. No word loses a reading; βασιλέα and
  βασιλέας gain late ones. The receipt, `MORPHEUS-DATA.json`, and the manifest
  name the corrections, and `--no-corrections`
  (`corrections: false`, `corrections=False`) writes the data as published. The
  revision of the data is unchanged.
- The same commands also correct:
  - **the list of compound verbs**, which was not in order, so that 38 verbs were
    never found under their name: ἐξέδειρε is now `e)kde/rw` and no longer
    `e)k-de/rw`, and παρεμβάλλω, ἐκδέω and ἀποκαίω are named too; two lines that
    gave a wrong paradigm are left out. 20 lines, such as that of ἐξαγίζω, had a
    misspelled key. Generation refused most of these verbs, and gives their
    paradigm;
  - **six records**: νεῶν is the Attic genitive plural of ναῦς, and νεών no longer
    is; καυχός is no longer χαλκός; ἄττα is Attic, and neither it nor ἄσσα and
    ἔασι is enclitic; subjunctives such as φανέωσι are Ionic and epic, and no
    longer ordinary Greek.
- The same commands correct the Latin data of Perseids
  (`latin-classes-without-endings`). Four inflection classes that the data
  declare had no table of endings, so that **obses**, **praeses**, *discors*,
  *concors*, *socors*, *vecors*, *Melas* and *semimas* had no analysis. Over the
  Latin words of the coverage corpora, 33 gain their first analysis and none loses one; over
  six annotated corpora, 103 more words have the lemma the annotators chose.
- A second Latin correction (`latin-unknown-classes`) gives 53 records the
  class that they mean: a misspelled class name, or a name that no table has for
  a declared class of the same paradigm. The 2018 indexer had dropped their
  class, so that *crater*, *stater*, *onager*, *character*, the adjectives in
  *-color* and *paterfamilias* had no analysis. These are the type substitutions
  of the production graph's staging corrections, but for seven that would
  give wrong forms or lose a mark. Over the coverage corpora, 10 more words have an analysis; none
  loses one.
- Two more Latin corrections: the impersonal passive of *eo* (*itur*, *eatur*,
  *ibitur*, *iretur*) was marked for compounds only (`latin-mislabeled-records`),
  and the record of *ens*, *entis* had an empty stem, which the indexer left out
  (`latin-empty-stem`). Over the coverage corpora, 21 more words have an
  analysis; over six annotated corpora, 494, most of them *ens* in Thomas
  Aquinas. None loses one.
- The generation index has the same Greek corrections, and a new digest
  (`25ec6c82…` instead of `8ba328ca…`): prepare it again with `--with-gener`.
  The next version of the Python command only takes the new one.

### Changed

- Node.js binding 0.5.0 (`docs/release-node-0.5.0.md`) and Python binding
  0.5.0 (`docs/release-python-0.5.0.md`) declare native release 0.7.0
  instead of 0.6.0, whose analyses are corrected for common words (see 0.7.0
  below). Node.js pins `@libmorpheus/data` 0.3.1. The generation index is
  unchanged (`8ba328ca…`), and so is C ABI 2.

### Fixed

- NOSSETQVE, COGNORAMQVE, COGNOROQVE and COGNOSSEMQVE are read as *nosset* and
  *cognoram* with *-que*, as their lowercase spellings are (#200): the search
  for contracted perfects took the V after a Q for a consonant.
- `morpheus_generate()` fails with `MORPHEUS_STEMLIB_ERROR` when it cannot
  open or read a data file, for example because the process has no file
  descriptor left, or when it finds one damaged, such as an ending table cut
  inside a record (#158). It returned a part of the paradigm, or nothing,
  with a status of success, and the context could then lack every compound
  verb, or their variants, until it was closed; a lack of memory could also
  cost it some variants. It also fails when the list of compound verbs,
  `stemsrc/vbs.cmp.ml`, is missing or empty.
- Python package: `libmorpheus-data --languages` keeps only the languages
  named in the `full` subset too, as `@libmorpheus/data` 0.3.1 does (#124).
- A context opened on a relative path keeps working when the process changes
  directory (#160). The words that needed a file not read yet gave an internal
  error, and **a generated paradigm could lack forms without an error**.
- Generation fails with `MORPHEUS_STEMLIB_ERROR` when the stem library is no
  longer where it was, instead of skipping the forms it cannot read.
- A stem library under a directory with a colon in its name can be read. The
  context opened, then every word gave an internal error, and every generation
  no form.
- A question mark is left out of a word, as a full stop is (#161): `nostra?`
  had no analysis. In Beta Code, `?` is the dot below an uncertain letter,
  and is left out too (`lo/?gos`).
- A Greek form that one entry gives to a dialect, and another marks late or
  poetic without a dialect, has a reading for each: γινώσκει is Ionic, and
  late; χρυσέοις is epic, and poetic. 0.7.0 kept only the late or poetic one,
  and the releases before it only the one found first. Nor is an ordinary form
  marked late or poetic any more because such a reading was found before it,
  as ἕλκει was.
- Nor does a late or poetic mark spread from one dialect to another (#187).
  χρυσέῃ, Ionic and epic, was poetic in both: it is now epic without a mark,
  and poetic in Ionic. ἕλκον, the Homeric imperfect, is no longer late. The
  marks and dialects of a form no longer depend on the order of the entries.
- Node.js binding: `generate()` refuses a filter that is not one of the
  numeric values; it took `NaN` for no filter (#148).
- A `raw_preverbs.table` that gives a preverb twice, or a short one before a
  longer one that begins with it, no longer makes the analysis loop forever
  (#162). The data as distributed have neither. The order of the table still
  decides which reading is kept.
- Nor does a damaged Greek one, whose preverbs of a letter or two can be put
  together into a longer one, stop the process: the engine took them apart and
  put them together again without end (#181). With one-letter preverbs, it also
  read a byte before a buffer, and took minutes for a word that repeats them:
  a word is no longer parted into more than eight preverbs. The longest in the
  Greek corpora have three. Made-up words can still take seconds with such a
  table.
- The preverbs read in a long word are no longer written past their buffer:
  some made-up words of 28 to 59 bytes, such as a preverb repeated many
  times, gave an internal error or took several seconds.
- Node.js binding: a second `close()` waits like the first (#149), and the
  types declare the methods that `using` needs (#152).
- A quotation mark or a bracket before a Greek word no longer changes its
  analyses. Before a capital, the word was read without it, and most proper
  names had no analysis (`"*)axilleu/s`). With
  `MORPHEUS_OPTION_IGNORE_ACCENTS`, a word beginning with a vowel had none.
- A Latin word in capitals whose V's are some consonants and some vowels has
  its analyses (#156): EQVITATV, QVAMDIV, EVACVATVR, EVANVIT, VOMVIT and
  INDIVIDVA had none, and VIDVA was not *vidua*. The V after a Q is always a
  *u*, and each of the other ones is tried as both letters when no simpler
  spelling is found, for words with no more than four such V's. With *-que*,
  *-ne* or *-ve*, a word in capitals is first read without it: TENVISNE is
  *tenuis*, no longer *tu*, and ROMAQVE, which had no analysis, is *Roma*.
- The analyses no longer depend on the locale of the process (#159). Under a
  Turkish or Azerbaijani one, which Python applies when the user has it, Latin
  words with a capital I had no analysis (*In*, *Inter*, and most words in
  capitals), or in a few cases lacked the right one: *Ibi* gave only *Ibes*,
  and *Ipsi* lost *ipse*.
- `MORPHEUS_OPTION_QUICK` leaves out every verb once it has found a noun or
  another word with the same spelling (#157). It still gave the verbs without
  augment: λίθου was λίθος, and an imperfect of λιθόω. A capitalized word is
  still looked up in lowercase too, where it can be a verb: Λῦσε is a name,
  Λῦσος, and λύω.
- Python package: a download that is not an archive raises `AcquisitionError`
  instead of `zlib.error` (#150).

## [0.7.0] - 2026-12-17

Target project version: **0.7.0**. C ABI: **2**. Shared-library SONAME: **1**.

This native release corrects the analyses of common words. A capitalized
Latin word is also read as the same word in lowercase. Ordinary Greek forms
are no longer given to one dialect, nor marked by the entry read before them.
A context can be used in several processes after a fork, no word keeps the
analyzer busy for hours, and the longest ones no longer overrun its buffers.
Generation returns the same
records, and the C ABI is unchanged. It is the release WebAssembly binding
0.4.0 is compiled from and declares. `@libmorpheus/data` 0.3.1 prepares the
same index as 0.3.0 (`8ba328ca…`). The binding releases published since 0.6.0
(Node.js 0.4.0 and Python 0.4.0) are listed below; the Node.js and Python
bindings declare this release in their next versions.

### Changed

- WebAssembly binding: without options, `analyze()` also reads a capitalized
  word in lowercase letters, as the Python and Node.js packages and the C
  library do. It required the capitalization given until now, so `*lo/gos`
  had no analysis (#126). **Results change for callers that give no option,
  or an object without `strictCase`**: pass `{ strictCase: true }` to keep the
  former ones. `analyzeCompat()` is unchanged.
- Node.js binding 0.4.0 (`docs/release-node-0.4.0.md`) and Python binding
  0.4.0 (`docs/release-python-0.4.0.md`) declare native release 0.6.0
  instead of 0.5.0, and pass `excludePreverbVariants` and
  `exclude_preverb_variants` (see 0.6.0 below). Node.js pins
  `@libmorpheus/data` 0.3.0, and Python's `--gener-index` verifies that
  package's index (`8ba328ca…`). C ABI 2 unchanged.

### Fixed

- `libmorpheus-data --languages` (`@libmorpheus/data`) keeps only the
  languages named in the `full` subset too. It wrote the whole dataset unless
  `--subset runtime` was given, while the receipt named the languages asked
  for (#124). The files written without `--languages` are unchanged.
- A context opened before a `fork()`, as with `multiprocessing` in Python, gives
  the same analyses in every process. The processes shared the positions of
  its open files, and silently lost or gained readings (#141).
- The longest words a request may hold, of 57 to 59 bytes, no longer write
  past the buffers of the engine, nor end in `MORPHEUS_INTERNAL_ERROR` for
  that reason. The engine spells a word longer than it was given; its buffers
  now leave room for it. The length accepted is unchanged (#135).
- A Greek word that begins with an accent (`/k`) no longer reads one byte
  before a buffer.
- Ordinary Greek forms that a dialect makes the same way are no longer given
  to that dialect alone: ὁρῶντες was only epic, and ἡμέραι only Ionic (#153).
- The flags of an irregular entry no longer mark the readings found after it.
  The regular ἄλλα of ἄλλος was `irregular-form`, and with the Doric dialect
  the article τοῦ was `enclitic` (#154).
- A Greek crasis is analyzed when capitalized: Κἀγώ, Τοὔνομα (#155).
- Latin words with a consonantal *V* are analyzed when capitalized: *Verbum*,
  *Vir*, *VIRTUS*, *DIVUS* (#130). The capital is read as a consonant where
  it can be one, and otherwise as the vowel it has always been taken for
  (*Vbi*, *VRBS*). A word all in capitals gets both readings, since VOLVIT is
  both *volvit* and *voluit*. A capital *U* written for the consonant is read
  the same way (*Uir*, *UIRTUS*). Lowercase words, and calls with
  `MORPHEUS_OPTION_STRICT_CASE`, are unchanged.
- A capitalized Latin word is also read as the same word in lowercase, with
  its consonants written *u* and *i* and its enclitics: *Iniuria*,
  *Conuersio*, *INIVRIA*, *VIRTUSQUE* had no analysis (#143). In capitals, a
  proper noun no longer hides the common word: *IAM* and *IUS* only gave *Ia*
  and *Ius*. A few rare words still lack some readings of the lowercase
  (*LATINE*, as a participle of *fero*).
- A Latin word made of many *i* no longer keeps the analyzer busy for hours.
  At most two of them are read as *j* at once (#142).
- The installed `cruncher` finds `libmorpheus` in the `lib` directory beside
  it, wherever the archive is unpacked. It needed `LD_LIBRARY_PATH` (#125).
- WebAssembly binding: `createMorpheus()` rejects when the module cannot be
  instantiated, instead of never settling (#145); `writeStemlib()` takes any
  iterable, and no longer ignores an iterator (#146); `mountDirectory()` says
  which directory it cannot mount, and why (#147); `fetchStemlib()` takes an
  address relative to the page; `@libmorpheus/wasm/module` has types (#152).
- WebAssembly binding: `generate()` refuses a filter that is not one of the
  numeric values. It ignored `{ tense: "present" }`, and returned every form
  (#148).

## [0.6.0] - 2026-11-17

Target project version: **0.6.0**. C ABI: **2**. Shared-library SONAME: **1**.

This native release brings experimental generation close to the inverse of
analysis. `morpheus_generate()` accepts the compound verbs analysis reports
and returns their preverb variants. It also returns the unaugmented
indicatives, movable ν and accented clitics that analysis reads, labels each
form with the dialects all its parts allow, and leaves out the verbal
adjectives that analysis gives to lemmas of their own. On the AGDT 2.1
treebank, the readings analysis gives that generation returns rise from
82.8 % to 95.2 %. The default generation limit becomes the maximum, 65,536
records, and one generation flag is added; the C ABI is unchanged.
Generation takes longer for a large verb, about twice as long for ἵημι.
Analysis results are unchanged except one reading of χρῆς. It is the release
WebAssembly binding 0.3.0 is compiled from and declares. `@libmorpheus/data`
0.3.0 prepares the index that keeps the compound-only stems apart
(`8ba328ca…`). The binding releases published since 0.5.0 (Node.js 0.3.0
and Python 0.3.0) are listed below; the Node.js and Python bindings declare
this release in their next versions.

### Added

- Experimental generation composes compound verbs as analysis finds them
  (#78, item 2). `morpheus_generate()` accepts the compound lemmas analysis
  reports: the names `stemsrc/vbs.cmp.ml` lists (`a)podi/dwmi`), the
  hyphenated names analysis gives preverbs and a verb the list does not join
  (`a)mfi/-lu/w`, canonically `a)mfi/lu/w`), and outer preverbs before a
  listed compound (`a)nti/-paradi/dwmi`). It generates them from the simple
  verb's verb records with the preverbs, and from the stems that occur only
  in compounds. A name analysis never reports returns no record. The C ABI
  is unchanged. See `docs/public-api.md#compound-verbs`.
- A compound of one preverb also returns the preverb variants analysis
  accepts, with their flags, as `rule_files/raw_preverbs.table` lists them:
  apocope (κάββαλε), ἐς for εἰς, ξυν- for συν-, ἐνι-, ποτι-, προτι-, πεδα-,
  παραι-, ὑπαι-, ὑπειρ-, the augment before the preverb (ἠφίει) and the
  unaspirated preverb, Ionic as analysis reads it (ἀπίκετο). A variant adds
  only the forms its flags change, with every reading of each. The
  dissimilated and elided variants and compounds of several preverbs are
  left out.
- `MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS` leaves those variants out
  and returns a compound's plain forms; earlier versions reject the flag.
  The Python (`exclude_preverb_variants`), Node.js and WebAssembly
  (`excludePreverbVariants`) bindings pass it. C ABI 2 unchanged.

- Unaugmented indicatives (#78, the gap in property (b)): analysis reads an
  imperfect, aorist or pluperfect without its augment as Homeric or Ionic,
  for every verb, and generation now returns these forms, flagged
  `unaugmented` (ἄγον, ἀγορήσατο, ἀπόλυον). It labels them as analysis
  does: the dialects their parts name, within Ionic and epic, or Homeric and
  Ionic when the parts name none. A pass after the others keeps only the
  forms and readings it adds: λῦον is an imperfect as well as a participle.

- Movable ν on irregular forms (#100): as the analysis index does,
  generation returns an irregular form (`:wd:`, `:vb:`) that can take a
  movable ν with it too, flagged `nu_movable` (ἀνδράσιν beside ἀνδράσι,
  εἰσίν). It follows the index's rule, which looks only at the ending, so it
  also returns forms that texts do not use, such as ἐσσίν or οὑτοσίν;
  analysis accepts them too. A form the data already spell with its ν comes
  once.
- Accented clitics (#100): analysis reads a clitic with an accent as it
  reads it without, and generation now returns the accented forms too,
  after the others and with the unaccented form's reading and flag. A
  proclitic is accented as the analysis index accents it (ὅ, οἵ, εἴς,
  οὔκ). An enclitic takes the accent that its record writes (ἄσσα, ἄττα),
  or else the acute that a following enclitic gives its ultima (ἐστί,
  εἰσίν, φησί, τινός, μοί; Smyth 185). A verb takes it only in an
  indicative of two syllables or fewer (Smyth 181, and φής): the
  infinitive ἐμεν, the epic ἐασι and the imperative φαθι, which the data
  mark enclitic, stay unaccented. ἐστί(ν) also comes as ἔστι(ν) (Smyth
  187). Where texts write an enclitic with its own accent (τινῶν) or in its
  emphatic form (σφίσι), generation does not return it.
- A verb no longer returns the verbal adjective in -τός that its derivation
  lists (`:aj:fert os_on reg_conj` under φέρω, #78 item 6). Analysis reads
  φερτός as a lemma of its own, which generation returns under that lemma,
  and never as a form of the verb: none of the 17,642 distinct adjective
  forms of these verbs analyzed back to the verb, and their recessive
  accent (λῦτος, φέρτος) and comparatives (λυτοτέραφι) were wrong. The
  index loses 20,860 forms in 156 verbs, and the forms of the 246 most
  frequent verbs that analyze back to the verb rise from 98.3 % to 99.4 %.
  The verbal adjective in -τέος, a `verb_adj2` record, stays with the verb.
  Nine pairs that analysis reads as verb forms came only from these records
  and are no longer generated: ἄνυτον and ἀνύτοισι(ν) under ἀνύω (ἄνυτον
  occurs three times in the treebank), the same forms of ἀρύω, and πάττα,
  πάττε, πάττω under πατέομαι. The 13 such records of deponent verbs, which
  the engine could not generate, are no longer counted as skipped: the
  index skips 345 records instead of 358.

### Changed

- The default generation limit (`MORPHEUS_GENERATION_DEFAULT_LIMIT`, used
  with `NULL` options or a zero `result_limit`) is now the maximum, 65,536
  records, instead of 4,096. 3,180 listed compound verbs exceed 4,096 records
  (ἀφίημι: 4,727) and failed by default; the largest, προσκρεμάννυμι,
  returns 28,200.
- Node.js binding 0.3.0 (`docs/release-node-0.3.0.md`) and Python binding
  0.3.0 (`docs/release-python-0.3.0.md`) declare native release 0.5.0
  instead of 0.4.6 and ship the skipped generation-record count (see
  0.5.0 below). Node.js pins `@libmorpheus/data` 0.2.0, and Python's
  `--gener-index` verifies that package's index (`a2f97677…`). The Python
  binding is qualified on Python 3.11, 3.14 and 3.15. C ABI 2 unchanged.
- The generation preparer moves the records whose stem occurs only in
  compounds (`comp_only`) to a reserved key, the lemma prefixed with a hyphen
  (`-dhme/w`), instead of dropping them, and recognises the key joined to a
  stem type by a comma (`aor2,comp_only`). The native and JavaScript index
  builders keep that leading hyphen; requests, canonicalised without
  hyphens, never reach it. The default index becomes `8ba328ca…` (prepared
  source `a618d41c…`); the data package's manifest and the Python
  binding's `--gener-index` pin it. With an earlier runtime the reserved
  keys are inert; with an earlier index, compounds are generated without
  the compound-only stems.
- A record that carries its own preverb (`pb:`) is generated under the lemma
  analysis names after that preverb: ἀμπέσχον under ἀμπέχω instead of ἔχω,
  the `pb:e)pi/` stems filed under μελέομαι under ἐπιμελέομαι.
- Analysis names compounds through a function it now shares with
  generation; its results are unchanged (42,052 words compared).
- The flags that change a preverb's shape (`short_eis`, `sig_to_ci`,
  `en_to_eni`, `pros_to_proti`…) belong to the preverb rather than the
  stem, so the generator applies them to regular stems too, not only to
  irregular forms. `iota_intens` stays on the stem, where it also marks the
  deictic iota (ἐκεινοσί). Analysis results (42,052 words compared) and the
  stemlib build output are unchanged.
- Generated surfaces no longer write the engine's hiatus mark after πρό,
  περί and προτί (`pro+e/hke`): it becomes the diaeresis of a following
  iota or upsilon that would otherwise form a diphthong (`proi/+sxw`) and
  is dropped elsewhere (`proe/hke`, `perie/xw`), as texts write these forms.

### Fixed

- The stem expansion that generation and analysis share leaked the buffer
  holding a record's unknown keys (`Ntest`, `laconian`) when none of the
  record's endings applied; the variant passes reach this case, since an
  augmented preverb leaves a participle record no ending. It also freed that
  buffer twice when a stem produced too many forms. Analysis results are
  unchanged.
- Generated dialects (#78, item 4). A form now has the dialects that its
  preverb, augment, stem and ending all allow, and a form whose parts share
  no dialect is left out (τιμήσωντι: an Attic-Ionic stem in -η- with a Doric
  ending), unless its record forces the ending (εὐτρίαινα keeps Aeolic and
  epic). Such a record keeps the union of its parts' dialects, which a
  pass's request still restricts: an unaspirated preverb stays Ionic. Such
  forms used to take the union of the dialects, as analysis labels them; an
  augment, preverb or request that excluded every dialect left the form
  dialect-neutral. The index loses 3.4 % of its forms (4,550 lemmas lose
  forms, 16,011 change, most in their labels only), the listed compounds
  7.6 % (58.3 to 53.8 million forms). The forms left out are nearly all
  misreadings of analysis, but a few are real: the lyric ἁλίοιο, a Doric
  stem with an epic ending.
- Generation reads a record's keys as the analysis index does when a comma
  joins them, in any key (#100); it read only the commas of the first one.
  χαλκός is suffix-accented again (it came out as χάλκος), υἱός and υἱόν
  are generated from `ui( irreg_decl3 masc os_ou,suff_acc,masc`, and
  records that name their dialects or voice after a comma keep to them
  (`ei)ru … epic,ionic`, `ai)n umi_pr numi epic,mid`). A preverb joined
  by a comma counts too: the `aor2,pb:e)pi/` stems filed under αὐρέω go to
  ἐπαυρέω, as analysis reads them, and αὐρέω, left with no record, returns
  nothing, like κουρέω. 115 lemmas change, 105 of them in their surfaces.
  All 401 surfaces they gain analyze back to their lemma. Of the 1,344 they
  lose, 740 did not: the 328 of αὐρέω and 412 others. The other 604 still
  do but are no longer generated: 547 hybrids of the dialects now read with
  endings of others, which generation leaves out (see dialects above), and
  57 recessive forms of suffix-accented lemmas (χάλκος, φείδου, Ἐρίνυς).
  The index skips 340 records instead of 345.
- After ρ, ε or ι, a first-declension ending in -η is Ionic and epic, not
  Attic: χώρην, χώρης and χώρῃ were labelled Attic, χώρη was not. The
  ending check cleared the stem's flag for this rule after the first ending
  in -η, so that the stem's later endings missed it. Analysis shares the
  check: of 858,532 words compared, one reading changes, the noun χρῆς
  (χρή) in -ης, now Ionic and epic instead of Doric and Aeolic, as
  generation labels it too.

## [0.5.0] - 2026-11-11

Target project version: **0.5.0**. C ABI: **2**. Shared-library SONAME: **1**.

This native release changes experimental generation: a lemma no longer fails
because of one record the engine cannot generate, that record is skipped and
counted through a new function (an ABI 2 addition), generated records carry
the degree and flags analysis reports, and surfaces lose their stem
hyphens. Contexts opened through the public API no longer print the engine's
diagnostics. Analysis results are unchanged. It is the release WebAssembly
binding 0.2.0 is compiled from and declares. `@libmorpheus/data` 0.2.0
prepares a new generation index: generation is now defined as the inverse of
analysis, every regular derivation is complete, seven source lines are
patched and two inherited stem alterations are corrected. The binding
releases published since 0.4.6 (Node.js 0.1.4 and 0.2.0, Python 0.2.1 and
0.2.2) are listed below; the Node.js and Python bindings ship the skipped
count and declare this release in their next versions.

### Added

- `morpheus_generation_result_skipped_records()` reports how many of a
  lemma's source records generation skipped because the engine could not
  generate them (#78). The function is an ABI 2 addition: existing callers
  are unaffected.
- The bindings expose that count on the generation result, which keeps
  its type: an array with a read-only, non-enumerable `skippedRecords`
  property from `generate()` in the WebAssembly facade and from
  `generate()` and `generateRaw()` in the Node.js binding, and a
  `Generations` tuple with a `skipped_records` attribute from `generate()`
  and `generate_raw()` in the Python binding. The Node.js addon's record
  encoding becomes 2. The Node.js and Python bindings still load an earlier
  native library, which fails the request instead of skipping a record:
  with it, the count is zero.

### Changed

- The generation source preparer completes regular derivations with every
  principal part they define, as analysis does (#78, item 3;
  `docs/gener-derivations.md`). The historical `do_conj` expansion emitted
  only the parts a `:de:` group requests with `;`, or the present alone,
  whereas analysis keeps the derivation whole and accepts every part:
  ποιέω had no active aorist, δηλόω no aorist, perfect or aorist passive,
  ἀγγέλλω neither ἤγγειλα nor ἠγγέλθην. Each `reg_deriv` group (`ew_denom`,
  `ow_denom`, `izw`, `ellw`...) now receives the present, future, aorist,
  perfect, perfect middle-passive, aorist passive and future perfect,
  whatever other records its lemma has; primary conjugations and verb stem
  classes (ἔχω, πάσχω, πίπτω, ὁράω...) keep their requests. A group whose
  keys fix a tense, a mood or a present formation keeps its requests, and a
  voice on the `:de:` line keeps the parts that can carry it. The preparer
  also drops the records whose stem only occurs in compounds (`comp_only`),
  since analysis accepts their forms only after a preverb: 347 lemmas such
  as δημέω leave the index. 8,511 lemmas gain forms, no added record fails
  at generation, and generated forms go from 12.5 to 22.1 million. The
  index has 106,081 lemmas and 177,676 records; its digest becomes
  `a2f97677…` (prepared source `62265bf6…`) in the tree's data package,
  Python manifest, runtime-data script and CI, so the next native, data and
  Python releases must ship together. The WebAssembly preparer of
  `@libmorpheus/data` is regenerated and produces the same index byte for
  byte. The preparer's `--historical` option still reproduces the
  historical index `5aa76d8c…`; the benchmark keeps using it so that
  generation rows stay comparable with the baselines.
  `tools/gener-default-parts-report.py` measures the change, and the corpus
  test checks the reviewed blocks of thirteen frequent verbs.
- The generation source preparer applies reviewed data patches
  (`--patches`, `tools/gener-corpus-patches.tsv`,
  `docs/gener-data-patches.md`). Seven correct the `:de:` lines of the
  Alpheios sources that no derivation type could read (#78, item 3): a
  comma joining a key to the type (ἔχω's `reg_conj,syll_aug`, φράσσω,
  βεβόλημαι), a truncated type (`ew`), a stray space, a stem type on a
  `:de:` line, a noun declension on a `:de:` line. Each patch is checked
  against the source line's fingerprint and supersedes its recorded
  exception. The document gives each patch's evidence and marks three as
  conjectural (δινεύω, μελιτόομαι, στείνω), because the Alpheios analysis
  index does not know their stems under those lemmas; the manifest and the
  document make the corrections available, as the sources' licence asks,
  with a report ready for Alpheios. The preparer rejects a manifest out of
  source order and a replacement with surrounding whitespace, accepts its
  options in any order, and refuses `--patches` with
  `--historical`, which reproduces the unpatched historical
  preparation. ἔχω regains its present system (ἔχω, εἶχον, ἔχεσκον); the
  patches add 16 records, βεβόλημαι and 3,365 forms, and nothing else.
  The data package embeds and applies the same manifest.
- The default expansion of the generation source preparer corrects two stem
  alterations of the historical one, which the default principal parts had
  extended to many more lemmas (`docs/gener-derivations.md`). Aspirate
  dissimilation no longer applies to regular derivations, whose stems keep
  the aspirates of their nouns (ἰχθυοφορέω, θεοφορέω, not ἰκθυοφορ-,
  τεοφορ-), nor to an aorist passive stem ending in its aspirate, as the
  1989 exception of `do_dissim` meant but never achieved (ἠληθεύθην,
  ᾐσθήθην, not ἠλητεύθην, ᾐστήθην); primary roots still dissimilate
  (τρέφω from θρεφ-). Consonant euphony applies only where the stem meets
  its suffix, so that γλωσσοχαριτέω and παλινστατέω keep their σσ and νσ.
  1,849 records in 1,249 lemmas change, 94 of them already in the
  historical index; no lemma gains or loses a form. The preparer's
  historical mode keeps the historical expansion and still reproduces
  `5aa76d8c…`; since it now also excludes the defaults and the patches,
  its option is named `--historical` (formerly `--requested-parts-only`,
  never released).
- The documentation defines generation as the inverse of analysis (README,
  `docs/public-api.md`, binding guides): it returns the forms that analysis
  accepts for a lemma, variants and unattested regular forms included, to
  find them in texts, precompute form-to-lemma tables or check the data, not
  a reference paradigm. The experimental qualification will be lifted once
  generation and analysis agree in both directions and both are measured.
- Experimental generation no longer fails a whole lemma on one bad record
  (#78). Over the Alpheios index (106,422 lemmas), 275 lemmas failed with
  `MORPHEUS_INTERNAL_ERROR` because of 346 records: stem classes without an
  ending table (`as_a`, `gc_ggos`, `irreg_decl3`…) or forced endings that
  match no cell. Those records are now skipped and counted, and the lemmas'
  other records are generated: δίδωμι returns 3,889 forms with one record
  skipped, ἵστημι 7,337, πόλις 166; 110 lemmas whose records all fail
  return no forms and a nonzero count. The other 106,147 lemmas return the
  same records as before, apart from the hyphen below. Allocation failures
  still fail the request.
- Generated records carry the morphology flags that analysis reports for
  the same form: the word's flags together with those of its preverb, stem
  and ending, as `checkgenwds.c` combines them (#78, item 5). Generation
  read only the word's flags and lost the stem's, among them the irregular
  comparative and superlative markers, so ἡδύτερος and ἥδιστος (`h(duter
  os_h_on irreg_comp`, `h(dist … irreg_superl`) came out positive. Over the
  Alpheios index, 11,964 adjective, 28 adverb and 4 noun records change
  degree, and 101,125 lemmas have records that gain flags; surfaces, other
  traits, counts and skipped records are unchanged. On 400 random lemmas, every generated
  record that matches an analysis of its surface now has the same degree
  (32,192 of 32,192, against 32,100) and 98.1 % the same flags (27.2 %
  before); the rest differ by flags that analysis derives on its own path,
  such as reduplication.
- Generated surfaces no longer carry the stem-boundary hyphen of the stem
  source (`a)nqr-w/pwn` becomes `a)nqrw/pwn`; 1,268,920 forms of 11,823
  lemmas in the Alpheios index).
- Contexts opened through the public API no longer print the inherited
  engine's diagnostics (`Something wrong with stemkeys […]`, `MorphFopen:
  could not open […]`…) on standard error or output; failures are reported
  by status only. The compatibility API, and so `cruncher`, keeps them, as
  do the historical tools.

- Node.js binding 0.2.0 (`docs/release-node-0.2.0.md`) and Python binding
  0.2.2 (`docs/release-python-0.2.2.md`), both published, ship the decoding
  changes below; both still declare native 0.4.6. Node.js takes the minor
  version for its frozen shared name arrays. The controlled-host comparisons
  of both bindings are retained as
  `bench/release-evidence/benchmark-0.4.6-bindings-{1,2}.json`.
- Python binding: generation no longer slows down with threads. The result
  accessors (count, copy, truncation mask, free), called once or twice per
  record, now keep the GIL (`ctypes.PyDLL`); through `CDLL` each released
  and reacquired it, and with several threads those thousands of
  reacquisitions per paradigm queued on the GIL (the controlled host
  measured 68, 69 and 42 maximal generations per second at one, two and
  four threads). `analyze()` and `generate()` also decode each record's
  bytes directly into the named object through one reused buffer. On a
  2-vCPU Linux host, maximal generation goes from 26, 12 and 10 to 41, 47
  and 43 per second at one, two and four threads; results, named and raw,
  are byte-identical over the benchmark corpora.
- The benchmark harness measures the Python binding next to the Node.js
  binding when `MORPHEUS_PYTHON` names an interpreter: `python` analysis
  rows and `python-generation-<lemma>-warm` rows at the same context counts,
  one thread per context, from the binding of the source tree. The rows are
  optional in baselines and release reports.
- Python binding: `analyze()` and `generate()` cache the name tuples of
  normalized records per code (morph flags keyed by their 11 bytes) instead
  of recomputing them for every record, where the morph flags alone took 84
  tests per record. Tuples being immutable, sharing them is invisible to
  callers; the records are equal to the previous ones over 34,267 generated
  forms and 2,667 Greek and Latin analyses. Generating the largest paradigm
  (`i(/hmi`, 2,918 forms) takes about 36 ms instead of 173 ms on a Linux
  test host, most of it now the per-record copy of `generate_raw()`; that
  normalization ran under the GIL and capped multithreaded generation.
- Node.js binding: `analyze()` and `generate()` decode the packed records
  straight into the named objects, and their name arrays (dialects, regions,
  genders, cases, voices, morph flags, truncated fields) are frozen and
  shared between records with the same values, as the `readonly` types
  already declared. The objects are otherwise identical (34,267 generated
  forms and 2,667 Greek and Latin analyses compared with the previous
  decoder). Generating the largest paradigm (`i(/hmi`, 2,918 forms) costs
  about 4 ms of main-thread work instead of 20 ms on a Linux test host,
  garbage collection included. On the controlled host
  (`bench/release-evidence/benchmark-0.4.6-node-decoding.json`) it takes
  3.17, 1.60 and 1.02 ms at one, two and four contexts instead of 5.73, 3.60
  and 3.75 ms: the ceiling near 270 operations per second is gone. An
  application that changes one of these arrays must now copy it first.
  `analyzeRaw()` and `generateRaw()` are unchanged.
- The error raised when a context cannot be opened names the stemlib path
  and the language instead of the language's number, in the WebAssembly
  facade (`opening /stemlib for Latin failed: stemlib is unavailable or
  incomplete`), and now also in the Node.js and Python bindings, whose
  message gave only the status text. The status is unchanged
  (`StemlibError`, 8). The usual cause is a stemlib without that language,
  such as the Greek-only Alpheios dataset opened for Latin; the WebAssembly
  README's example says so. Each binding ships the change in its next
  release.
- Node.js binding 0.1.4 (`docs/release-node-0.1.4.md`) and Python binding
  0.2.1 (`docs/release-python-0.2.1.md`), both published, declare native
  release 0.4.6 instead of 0.4.5: `libmorpheus-native` and
  `libmorpheus-setup` acquire the `v0.4.6` archives, so applications receive
  its faster analysis, and both carry the named context error above. C ABI
  2 unchanged.
- The N-API / WebAssembly comparison is concluded (`docs/wasm.md`): on the
  same runtime sources (native 0.4.6, module 0.1.4) the Node.js binding
  analyzes faster at every concurrency measured and starts and holds
  contexts more cheaply, so it stays; the pool remains ahead only for
  wide-parallel generation of large paradigms, a main-thread decoding cost
  of the binding. The WebAssembly README now says when to prefer
  `@libmorpheus/node`, and the two further comparison reports are retained.

### Fixed

- A generation record that failed after its keys were scanned (an ending
  table that cannot be opened, a forced ending that matches no cell) leaked
  the buffer holding its unknown keys. No test generated such a record; the
  whole Alpheios index now generates under AddressSanitizer without leaks.

## [0.4.6] - 2026-11-09

Target project version: **0.4.6**. C ABI: **2**. Shared-library SONAME: **1**.

This native release makes analysis about three times faster on the
controlled Apple Silicon host and about 2.8 times faster on Linux, with
results unchanged, and fixes a memory leak in the generation source
preparer. It is the release WebAssembly binding 0.1.4 is compiled from and
declares. The binding releases published since 0.4.5 (Node.js 0.1.3,
Python 0.1.1 and 0.2.0, and the final Deno 0.4.3) and the benchmark harness
migration are listed below.

### Changed

- Analysis is faster, with identical output over 4,176 Greek lemmas, the
  benchmark corpus and the Latin irregular forms (pull requests #61 and
  #62). On the controlled Apple Silicon host, `cruncher -T` analyzes 24,000
  words in 4.9 s instead of 14.8 s; on a 2-vCPU Linux host, 10.2 s instead
  of 28.5 s. Five hot paths, found by profiling, account for it:
  `xfer_prvbflags()`, called for every candidate key, tested 112 flag
  numbers through a thread-local lookup of the runtime context each (more
  than half of all instructions); it now tests the eight preverb flags
  directly. The stem and dictionary string comparisons use a fixed byte
  mapping instead of a per-context table; `MatchMorphKey()` reads the
  context once; a raw preverb whose first byte differs is rejected before it
  is compared; and each context keeps the stem index files it reads open,
  keyed by full path, until it is destroyed, where an analysis opened and
  closed `steminds/nomind` about five times per word. A context therefore
  holds up to four more open files.
- The benchmark harness compares the WebAssembly pool and the Node.js
  binding on equal terms (pull request #60): `bench/release.sh` sizes the
  libuv thread pool to the widest context count (`UV_THREADPOOL_SIZE`,
  recorded as `runtime.uvThreadpoolSize`; the validator rejects native rows
  wider than the pool), and the pool sends one request per operation and
  returns every result to the main thread (`wasmResultDelivery`), as the
  binding does. The first controlled-host comparison is retained as
  `bench/release-evidence/benchmark-0.4.5-wasm-comparison.json`.

- GitHub releases take their title from the tag (`v0.4.5`, `wasm-v0.1.3`…)
  and their body from `docs/release-notes/<tag>.md`, a short user-facing
  summary written one line per paragraph, instead of the whole release
  decision with its hard line breaks. Node.js and Python binding tags now
  publish GitHub releases too, carrying the npm tarballs or the wheel and
  source distribution served by their registry, verified against the
  registry's digests, with `SHA256SUMS`. A manual `Release notes` workflow
  applies the notes and titles to published releases, and
  `tools/backfill-binding-releases.sh` creates, from a maintainer's machine,
  the releases of the Node.js and Python tags published before; the
  `release_notes` test guards the notes, the workflows and the script.

- Node.js binding: the addon returns the records of one operation as a
  single packed buffer in the C ABI's layout, decoded in JavaScript, instead
  of building every result object on the main thread through Node-API calls
  (about thirty-five per form, plus an `ArrayBuffer` for its morph flags;
  issue #47). Analyses and generated forms are unchanged, raw and semantic
  alike, over 3,000 Greek headwords, the Latin fixtures and five paradigms;
  the maximal generation benchmark falls by about half per operation and
  scales with contexts again. The facade requires the addon's
  `recordEncoding`, so a rebuilt addon is needed with this facade (the npm
  platform packages are rebuilt by the binding's release).
- Node.js binding 0.1.3 (`docs/release-node-0.1.3.md`, published) ships that
  encoding and declares native release 0.4.5 instead of 0.3.2:
  `libmorpheus-native` and `libmorpheus-setup` acquire the `v0.4.5` archives,
  so applications receive the native changes since 0.3.2, the Latin
  stem-class resolution of 0.4.5 included. C ABI 2 unchanged.
- Python binding 0.1.1 (`docs/release-python-0.1.1.md`, published) declares
  native release 0.4.5 instead of 0.3.2 for the same reason; the binding has
  no acquisition command, so the declaration directs applications to the
  `v0.4.5` archives and is verified by the release workflow. Source
  unchanged.

### Fixed

- The generation source preparer no longer leaks the euphony forms
  `do_euph()` returns: its derivation expansion, like the `do_conj` stemlib
  tool, copied the first form and never freed the array (311,460 bytes in
  537 allocations over the generation corpus). Neither the library nor the
  WebAssembly module links that code; the preparer bundled with
  `@libmorpheus/data` is a short-lived process. The sanitizer CI job now
  runs with leak detection.

### Deprecated

- Deno binding 0.4.3 (`docs/release-deno-0.4.3.md`, published) is the final
  release of `@libmorpheus/deno`: it declares native 0.4.5 instead of 0.4.2
  and carries a deprecation notice in its README and module documentation,
  directing new code to `@libmorpheus/wasm` or `@libmorpheus/node`. The
  binding, its release workflow and the `deno-runtime` Docker target are
  removed from the repository after this release; the JSR package stays
  available, frozen.

### Removed

- The Deno binding (`bindings/js/deno/`), its release, JSR-recovery and
  JSR-smoke workflows, its standalone-archive packaging and checks, the
  `jsr_package_metadata` test, and the `deno-runtime` Docker target, after
  the final `deno-v0.4.3` release. libmorpheus no longer depends on Deno:
  CI no longer installs it, the Alpine image is qualified with `cruncher`,
  and `@libmorpheus/wasm` and `@libmorpheus/data` are checked and published
  to JSR with JSR's own `jsr` command-line tool (`npx jsr@0.14.3 publish`),
  their tests running under Node.js. The CMake option that builds the
  WebAssembly generation preparer is renamed
  `MORPHEUS_BUILD_JS_GENER_PREPARER` (formerly
  `MORPHEUS_BUILD_DENO_GENER_PREPARER`); its only consumer is the data
  package.

### Added

- Python binding 0.2.0 (`docs/release-python-0.2.0.md`, published) acquires
  the native runtime and the stem data at parity with the Node.js binding:
  `libmorpheus-native`, `libmorpheus-data` (`--subset`, `--languages`,
  `--manifest`) and `libmorpheus-setup`, as console scripts, `python -m`
  modules and functions, standard library only, with the same pinned sources,
  verification, receipts and rollback; the `python_package_metadata` guard
  keeps the pins identical with `@libmorpheus/data`. Experimental generation
  takes a prepared index through `--gener-index`, verified against the pinned
  digest, since the Python package cannot run the WebAssembly preparer.

- The runtime benchmark harness runs under Node.js and measures the
  Node.js binding (`bindings/js/node`, Node-API) instead of the Deno FFI
  binding: `bench/compare.mjs`, `bench/validate.mjs` and `bench/report.mjs`
  replace `bench/compare.ts` and `bench/validate.ts`, the WebAssembly pool
  runs on `worker_threads`, and `bench/release.sh` builds the addon with the
  release runtime (`MORPHEUS_NODE_ADDON`). Reports are schema 3 (`node`
  engine; Node.js, V8, libuv, kernel and binding versions recorded). The
  validator still accepts the retained schema 2 evidence; a schema 1 or 2
  baseline is compared on `cruncher-persistent` only (`comparisonScope`
  `cross-runtime`), the one row whose timing does not run through the
  harness's runtime, so the first schema 3 release report establishes the
  new baseline of the binding, generation and cold rows. Deno's maintainers
  announced the end of its development on 2026-10-09; the release gate no
  longer depends on it. The native library, its results and the Deno binding
  are unchanged.

## [0.4.5] - 2026-11-05

Target project version: **0.4.5**. C ABI: **2**. Shared-library SONAME: **1**.

This native release resolves the stem classes the stem-type tables name
(`pp_su`, `nounstem`) and refuses unknown ones, which restores every Latin
fourth-principal-part analysis to the WebAssembly build and reports the
perfect participles of deponent lemmas as deponent natively. It is the
release WebAssembly binding 0.1.3 is compiled from and declares. The data
acquisition package and the Node.js binding's dependency on it, released
in between, are listed below.

### Fixed

- Latin fourth-principal-part analyses on 32-bit targets, and the voice of
  deponent perfect participles everywhere (issue #37). The Perseids Latin
  `stemtypes.table` names the fourth-principal-part class `pp_su`, and both
  Greek tables name `nounstem` for `pers_pron`; neither was in the runtime's
  class table. `GetStemClass()` reports an unknown class as all ones, and
  that value, widened into a 64-bit `long`, is positive, so `AddMorphKey()`
  accepted the key with a stem type that has every bit set; on `wasm32` it
  is `-1`, the key was refused and every stem of the class was dropped: the
  WebAssembly module returned no analysis for `amatus`, and 108 of 1,517
  Latin headwords differed from the native library. The runtime now knows
  both names, and the loader refuses a stem-type table naming an unknown
  class with a diagnostic and an internal error, on every platform alike.
  Native results change in one respect: readings whose lemma is a deponent
  or semi-deponent verb of the stemlib (`cavillor`, `vador`, `audeo`, and
  the deponent doublets Perseids records next to active verbs, such as
  `juror`, `toleror`, `lupor`) report their perfect participle as deponent
  instead of passive; readings of active lemmas are unchanged. 12 of 1,517
  Latin headwords are affected (`ingressus` gains the deponent `ingredior`
  reading next to the passive one). Greek results are unchanged over 3,000
  headwords, and WebAssembly results now equal native ones in lemma, stem
  and ending over both samples.
  `public_fixtures` asserts `amatus`, `rosarum` and `ingressus` on both
  platforms. WebAssembly binding 0.1.3, compiled from this release, carries
  the repair; 0.1.2 and earlier drop those Latin analyses. The stemlib
  production tools share the class table: tables
  regenerated from the Perseids sources now carry `PP_SU|01` where the
  historical ones carry the all-ones value (the 144 `pp4.out` records and
  four derivation records, pinned as a second reviewed semantic exception;
  the runtime analyzes identically over both), and the Latin nominal ending
  index no longer lists `pp4`, which the table-build comparison reads out of
  the checked-in baseline. The checked-in generation preparer is rebuilt
  from the repaired tree.

### Added

- Data acquisition package `@libmorpheus/data` (`bindings/js/data/`),
  extracted from the Node.js binding's `libmorpheus-data` command so that
  WebAssembly, browser and Workers deployments can acquire a pinned dataset
  without installing a native binding. It contains no linguistic data: it
  downloads the pinned upstream archive, verifies the tree and the upstream
  license, and writes the result with a provenance receipt. New in this
  package: `--subset runtime` writes only the files the runtime reads (275
  files and 10 MiB for Perseids, 156 files and 19 MiB for Alpheios with
  `gener.index`), `--languages` keeps a subset of a dataset's languages, and
  `--manifest` writes `stemlib-manifest.json` (path, size, SHA-256 of every
  written file) for `fetchStemlib()`, bundlers and `writeStemlib()`.
  `data_package_metadata` guards the package contract, requires the files
  shared with the Node.js binding to stay byte-identical until that binding
  depends on this package, and forbids any stemlib artifact in the package
  tree. Linux CI acquires both datasets from upstream, rebuilds
  `gener.index` and analyzes one form per language over the runtime subset.
  The package is published on npm and JSR from the same directory and runs
  under Node.js, Deno and Bun (its tests pass under all three;
  `import.meta.main` lets `deno run jsr:@libmorpheus/data` run the
  command). `data-release.yml` publishes a `data-v*` tag to npm (OIDC with
  provenance) and JSR after testing the package under both runtimes and
  acquiring a dataset with the command installed from the `npm pack`
  tarball; Linux CI runs on those tags. First release:
  `docs/release-data-0.1.0.md`.
- Node.js binding 0.1.2 depends on `@libmorpheus/data` 0.1.0 (exact pin)
  instead of carrying its own copy of the acquisition code: `libmorpheus-data`
  and the `/data` export re-dispatch to and re-export from that package, so
  `--subset runtime`, `--languages` and `--manifest` are available from the
  binding too; `libmorpheus-setup` is unchanged. The binding no longer
  embeds the generation preparer, so its `LICENSES/` directory and the
  MPL/Emscripten notice move to the data package (`NOTICE` says so). The
  declared native release stays 0.3.2 with C ABI 2. `node_package_metadata`
  requires the pin to equal the tree's data package version; CI links the
  in-tree data package into the binding before testing it.

## [0.4.4] - 2026-11-04

Target project version: **0.4.4**. C ABI: **2**. Shared-library SONAME: **1**.

This native release carries no change to analysis or generation results. It
reads each index file in one request instead of thousands, which halves the
first analysis of a WebAssembly context, and it is the release WebAssembly
binding 0.1.2 is compiled from and declares; that binding also adopts the
stemlib bytes it is given instead of copying them. Both changes answer the
cold-start cost of a serverless deployment.

### Changed

- The WebAssembly facade's `writeStemlib()` (and so `fetchStemlib()`) adopts
  the arrays it is given instead of copying them, and creates each directory
  once per call instead of probing every path segment of every file. Placing
  the Greek runtime subset in memory on a fresh Node.js process falls from
  about 20 ms to 7 ms, the part of a serverless cold start the facade
  controls. Node.js callers already handed over views, since Emscripten's
  "copy" of a `Buffer` is a `Buffer.slice`, which is a view; the contract is
  now explicit for every input type: the bytes belong to the module and must
  not be modified afterwards. Analyses are unchanged. (WebAssembly binding
  change only; no native release is needed.)
- The index loaders read each file in one request. `init_endind` (verb
  stem, ending and derivation indices) asked `vax_fread` for `BUFSIZ` bytes
  at a time and `init_preind` read the pre-index sidecars one record at a
  time through the stdio buffer, so a context's first Greek analysis issued
  about 3,500 `read` calls for 1.8 MiB; under WebAssembly every call crosses
  into the JavaScript file system. Both now request the whole file, which
  the C library serves in a few calls (about 80 for the same analysis), and
  `init_preind` decodes the records from memory with the layout `WriteKey`
  produces. The first analysis of a WebAssembly context falls from 10–15 ms
  to about 6 ms with optimized code on a 2 vCPU host; analyses are identical
  (3,000 Greek headwords and the Latin fixtures compared against the
  previous module). Native builds issue fewer system calls; no result or
  ABI change.
- WebAssembly binding 0.1.2, compiled from this release, with the adoption
  of stemlib bytes above. 0.1.1 remains usable from both registries.

## [0.4.3] - 2026-10-21

Target project version: **0.4.3**. C ABI: **2**. Shared-library SONAME: **1**.

This native release carries no change to analysis or generation results.
It regularizes the provenance of the WebAssembly binding: `@libmorpheus/wasm`
0.1.0 was compiled from a `main` commit whose runtime sources differ from
`v0.4.2` by the two ILP32 corrections below. 0.4.3 is the native release
those sources belong to, and WebAssembly binding 0.1.1 is compiled from it.

### Fixed

- The WebAssembly facade instantiates a module whose import module names a
  registry rewrote into relative specifiers. JSR does this to every
  published `.wasm` (`env` becomes `./env`), so `@libmorpheus/wasm` 0.1.0
  from JSR failed in `WebAssembly.instantiate()` while the same version from
  npm and the GitHub release worked. The facade now maps such names back
  onto the loader's imports; a test exercises a rewritten module. The
  binding README links to repository documents by absolute URL, since JSR
  resolves relative links against its own pages.

### Added

- Experimental WebAssembly distribution. Configuring with Emscripten
  (`emcmake cmake`) builds the complete public C API (`morpheus.h` and
  `compat.h`) into `morpheus.mjs` plus `morpheus.wasm` through the new
  `MORPHEUS_BUILD_WASM` option, and compiles the native C test suite to
  WebAssembly so `ctest` runs it under Node.js against the same object code.
  A JavaScript facade under `bindings/js/wasm/` marshals the fixed-layout
  result structures for browsers, workers, Node.js, Deno and Bun. The module
  contains no linguistic data. See `docs/wasm.md`.
- `bench/compare.ts` measures the WebAssembly module next to the native FFI
  path when `MORPHEUS_WASM_MODULE` is set: warm analysis and generation over
  a pool of Deno workers sharing one compiled module, cold instantiation, and
  both data placements (`--wasm-data memfs,nodefs`). WebAssembly measurements
  are optional in baseline comparisons.
- The WebAssembly facade accepts a precompiled `wasmModule`, which is how a
  Cloudflare Worker (`.wasm` import) or a worker pool (one compile, shared by
  `postMessage`) instantiates it; the stamped `morpheus.mjs` no longer takes
  Emscripten's Node.js path on runtimes without `import.meta.url`. The binding
  README documents the recommended configuration for servers, browsers and
  Cloudflare Workers, the latter exercised with `wrangler dev`.
- WebAssembly binding 0.1.1, compiled from this release, with the JSR
  import-name mapping above. 0.1.0 remains usable from npm.
- WebAssembly binding release track. `bindings/js/wasm/` is packaged as
  `@libmorpheus/wasm` for npm (`package.json`) and JSR (`jsr.json`) from one
  directory; `internal/version.mjs` declares the binding version, the
  libmorpheus release and ABI compiled into the module, and the Emscripten
  release that reproduces it, which the module header now also records. The
  facade loads `morpheus.wasm` itself when the package is served from a
  registry, and the stamped loader takes Emscripten's Node.js path only for
  modules loaded from `file:` URLs. `wasm_package_metadata` checks both
  manifests, the version coupling to the tree, the closed file set and the
  absence of linguistic data; `wasm-release.yml` publishes on `wasm-v*` tags
  after rebuilding the module and requiring byte-for-byte reproduction of the
  qualified artifact. `bindings/js/wasm/tools/bootstrap-npm.mjs` stages the
  inert `0.0.0` placeholder that the one-time manual npm reservation needs
  before trusted publishing can be configured, as the Node.js track does.

### Changed

- The runtime now builds cleanly on ILP32 targets (32-bit `long`, as on
  wasm32): `morphkeys.c` casts the stem-type word explicitly and
  `retrentry.c` refuses a pre-index offset that `long` cannot represent
  instead of narrowing it silently. LP64 behaviour is unchanged.
- The internal Emscripten generation preparer honours an explicit `MORPHLIB`
  instead of overriding it, so the same program runs under the host file
  system in the WebAssembly test build. The checked-in Deno and Node.js
  preparer modules are regenerated from the updated sources.

## [0.4.2] - 2026-09-28

Target project version: **0.4.2**. C ABI: **2**. Shared-library SONAME: **1**.

### Fixed

- Analysis storage now shares its mutable pointer, count and capacity between
  copied `gk_word` values. This prevents a double `free` and process abort on
  forms such as `a)mfestan` after the 0.4.1 growth change. The 46 reported
  crashing forms and a sweep of the pinned Alpheios lemma list are regression
  tests, including in the sanitizer build.

## [0.4.1] - 2026-09-28

Target project version: **0.4.1**. C ABI: **2**. Shared-library SONAME: **1**.

**Known regression:** native 0.4.1 may abort the process while analyzing some
Greek forms when its analysis array grows. The Deno 0.4.1 binding acquires that
native version. Do not deploy either 0.4.1 release for untrusted searches.

### Fixed

- Greek analysis now grows its result storage on demand instead of failing
  with an internal error at 25 analyses. The legacy `cruncher` print buffer
  also grows for larger result sets. Allocation failures remain memory errors.

### Changed

- All 229 reviewed binary stem-table differences are now decoded and compared
  record by record with their checked-in Perseids baselines. Duplicate
  morphology registry names now resolve deterministically to their last
  definition, removing the six `illw.out` differences. Of the 229 files, 228
  are semantically identical; the twelve historical `er_eris.out` numeric-ID
  differences remain pinned separately. Any other decoded difference fails
  qualification. The checked-in Deno and Node WebAssembly preparers are
  regenerated from the same deterministic lookup implementation.
- Stemlib production no longer requires Perl. The sole active Perl transform,
  Greek nominal entity constraints, now has a byte-identical MPL-licensed
  Python implementation; the original script remains a checksum-pinned
  historical reference. The reference qualification profile now requires only
  GCC 14 and Python 3.12 in addition to its Ubuntu 24.04 x86-64 platform.
- Stemlib lexical qualification now runs with an empty executable search path,
  proving that no ambient Perl or shell utility is used. Two context tests use
  build-local named streams instead of relying on a writable system temporary
  directory, and the runtime-error fixture likewise falls back to its test
  working directory. Table and lexical qualification serialize access to their
  shared evidence workspace so concurrent CTest runs cannot corrupt a build.

## [0.4.0] - 2026-09-17

Target project version: **0.4.0**. C ABI: **2**. Shared-library SONAME: **1**.

### Added

- An opt-in `morpheus_stemlib_production` CMake target now builds fresh Greek
  and Latin distributions through the qualified table and lexical recipes.
- A deterministic stemlib qualification report now cross-checks both clean
  CTest builds, the production target and the reviewed Perseids/Alpheios
  comparisons. It also binds the required public runtime and generation tests
  from CTest's JUnit result; a dedicated fail-closed parser regression test is
  itself required by the report, and CI retains all supporting evidence.
- An initial `@libmorpheus/node` binding uses a stable Node-API addon to load
  the separately installed C runtime and performs analysis and experimental
  generation on Node's asynchronous worker pool.
- An initial pure-Python `libmorpheus` package targets the stable C ABI through
  `ctypes`, avoiding interpreter- and platform-specific extension wheels while
  exposing analysis and experimental generation with runtime and stem data kept
  separate.
- Dedicated `node-v<version>` tags qualify three optional native-addon packages,
  publish them before the `@libmorpheus/node` facade through npm trusted
  publishing, and trigger a clean public-package smoke test.
- Dedicated `python-v<version>` tags qualify the universal Python wheel and
  source distribution, publish them through PyPI trusted publishing, and
  trigger a clean public-wheel smoke test against the native runtime.
- Dedicated `deno-v<version>` tags now publish the standalone Deno archive and
  JSR package independently from native runtime releases.

### Changed

- Reference stemlib qualification now runs on an explicit Ubuntu 24.04 image
  and fails closed unless GCC 14, Python 3.12 and Perl 5.38 are selected. The
  applied profile is carried through table, lexical and aggregate provenance.
- Complete Greek builds now compare all 143 runtime artifacts shared with the
  pinned Alpheios distribution and emit both digests and their classification.
  Three additional generated tables are reported as unavailable in that
  reference. This comparison remains distinct from the Perseids baseline.
- Stemlib production now declares a single-pass explicit dependency graph in
  its provenance and final receipt. Duplicate producer labels are rejected,
  making the inherited undocumented second make pass unnecessary.
- Successful full stemlib builds now emit one deterministic production receipt
  containing the source revision, environment, toolchain, ordered table and
  lexical input digests, all table and lexical output digests, and provenance
  record digests.
- Stemlib table provenance schema 4 now records the qualification profile and
  top-level production recipe, configured Git revision, dirty tracked state,
  compiler identity/version/executable digest, and target system. Lexical
  provenance verifies and carries this identity forward.
- The lexical recipe now rebuilds Greek and Latin `nom.irreg` and `vbs.irreg`
  from their checksum-pinned irregular-word sources before indexing. Three
  malformed Greek expansions are disabled only in staging; the Greek verbal
  snapshot is byte-identical, both Latin snapshots have identical notice
  records in producer order, and the reviewed Greek nominal divergence is
  pinned. Complete-corpus receipts now cover eight outputs per language.
- The complete Greek verbal corpus now passes the restored `do_conj` and
  `indexvbs` chain. Six historically non-producing derivation requests are
  disabled in the verified staging copy, and two empty-stem derivations are
  replaced by their explicit historical stems; clean builds emit identical
  eight-output receipts and pinned baseline differences.
- The complete Greek nominal corpus now passes the restored fail-closed
  indexer. Eight malformed stem types use existing registered paradigms, two
  source defects are repaired, and fourteen entries that require absent or
  unusable paradigms are explicitly marked `#noanalysis` rather than retained
  as untyped index entries.
- The complete Latin nominal corpus now also passes the restored indexer. Its
  verified staging corrections apply 62 evidence-backed type substitutions,
  quarantine 90 records without a qualified Latin paradigm, and repair two
  malformed notice boundaries without changing the historical source files.
  Two independent full Greek and Latin lexical builds now emit identical
  eight-output receipts and pinned baseline comparisons.
- Five inherited ending-table producers are restored as non-installed,
  default-disabled CMake targets with C17 entry points and fail-closed command
  handling. CI builds them explicitly and verifies that missing registries or
  compiled tables cannot produce a partial index, beginning the reproducible
  stemlib-production work.
- A checksum-pinned source manifest now classifies every Greek and Latin rule,
  ending macro, ending, and derivation input as active or explicitly excluded
  and rejects unreviewed input or compiled-baseline selection drift.
- Active table sources can be materialized into a fresh, language-scoped
  staging tree with ordered producer lists; existing or source-tree
  destinations are rejected and independent stagings are compared in CI.
- The ending and derivation producers can execute entirely inside that staging
  tree under a fixed locale and timezone. List-driven indexers reject implicit
  omissions, and successful builds emit sorted SHA-256 output receipts.
- CI performs two clean Greek and Latin table builds, requires byte-identical
  receipts and outputs, and compares all regenerated table artifacts with the
  checked-in baselines.
- JavaScript-family bindings now live under `bindings/js/`; the Deno package
  moves to the dedicated `@libmorpheus/deno` JSR namespace at version `0.4.0`,
  while retaining native runtime `0.3.2` and C ABI `2` compatibility.
- Native runtime and Deno binding versions are now independent. The binding
  declares the exact native release and ABI it supports, and native acquisition
  receipts record both the binding and runtime versions.
- Deno implementation modules and tests now live under `internal/` and `test/`,
  leaving only public entrypoints and package metadata at the binding root.
- The Alpine `deno-runtime` image now provides only Deno, the native runtime,
  and prepared data; applications consume the binding as a normal JSR
  dependency and use the preconfigured runtime environment variables.

## [0.3.2] - 2026-08-29

Target project version: **0.3.2**. C ABI: **2**. Shared-library SONAME: **1**.

### Changed

- The accepted schema 2 benchmark compares the unchanged analysis and
  generation paths with the 0.3.1 baseline on the same controlled Apple
  Silicon host.

### Fixed

- The Deno native installer now materializes verified shared-library aliases
  as regular files, allowing `/native` and `/setup` to retain path-scoped read
  and write permissions on Deno versions that forbid scoped `Deno.symlink()`.

## [0.3.1] - 2026-08-28

Target project version: **0.3.1**. C ABI: **2**. Shared-library SONAME: **1**.

### Added

- The JSR package now exports a combined `/setup` command that installs the
  matching verified native archive and either Alpheios or Perseids stem data;
  Alpheios setup can also prepare the experimental generation index without a
  native toolchain.
- A public-package smoke workflow now installs a freshly published JSR version
  in an empty Deno application and qualifies Greek and Latin analysis plus
  experimental Greek generation from public download endpoints.
- Exported Deno symbols and the `/data`, `/native`, and `/setup` entrypoints now
  carry JSR API documentation.

### Changed

- Deno installation documentation now presents the published JSR package and
  combined setup path first, while retaining the permission-scoped `/native`
  and `/data` commands for independent automation.
- The JSR license field now identifies the package's AGPL license; the package
  notice continues to document the MPL and MIT licenses of separately covered
  components.
- Release `0.3.1` rebuilds the native, standalone Deno, benchmark, and JSR
  assets under one version even though its runtime changes are confined to the
  Deno distribution. The C ABI and SONAME remain unchanged.
- The accepted schema 2 benchmark now compares the unchanged native execution
  paths with the 0.3.0 baseline on the same controlled Apple Silicon host.

### Fixed

- The bundled Emscripten generation preparer now loads correctly from its
  remote JSR module URL instead of passing an HTTPS URL to Node's
  `createRequire()`.
- Fresh-package CI disables Deno's default minimum dependency age for the
  exact version under test, so a just-published package can be qualified
  immediately.
- The Deno README archive notice now resolves to the binding's repository
  notice.

## [0.3.0] - 2026-08-28

Target project version: **0.3.0**. C ABI: **2**. Shared-library SONAME: **1**.

### Added

- The public C ABI now exposes owned Greek lemma-generation results, typed
  request filters, explicit result limits, and normalized morphology accessors.
- The Deno binding now exposes nonblocking `generate()` and `generateRaw()`
  methods with typed morphology filters, owned results, stable failures, and
  parallel execution through distinct contexts.
- Benchmark schema 2 now qualifies small and maximal generation paradigms,
  cold and warm index use, context scaling, returned records, and process RSS
  against a checksummed complete generation index.
- A differential fixture test now freezes representative regular and irregular
  Greek generation behavior, including the dual forms omitted by the historical
  text formatter.
- A deterministic offline builder and documented binary format now prepare
  duplicate-preserving lemma-to-generation-record indexes from expanded stem
  sources.
- A checksummed manifest now freezes the 49 ordered Alpheios stem-source inputs
  required to prepare the complete Greek generation corpus.
- A bounded offline source preparer now expands direct `@` continuations with
  the same base-record rule as the historical generator and rejects orphaned
  or still-derived input.
- A checksummed derivation-rule manifest and `do_conj full` differential
  fixture now freeze the inputs and representative behavior required to expand
  `:de:`/`;` records safely.
- The JSR `/data` command acquires pinned Alpheios or Perseids-Tools stem data
  without Git or a C toolchain and can prepare the validated experimental Greek
  generation index locally.
- The JSR `/native` command acquires the matching data-free GitHub Release
  archive, verifies its SHA-256 sidecar, safely extracts it, and records a
  machine-readable receipt.

### Changed

- Greek generation in the C API and Deno binding is now explicitly documented
  as experimental until representative real-world use complements its current
  automated qualification.
- Native and Deno release archives now carry self-contained licensing and
  provenance information without relying on paths outside the archives.
- Docker qualification images now include the canonical Alpheios generation
  index and exercise real Deno analysis and generation on Alpine x86-64 and
  aarch64; they remain non-published while data redistribution is unresolved.
- Version-tag automation now publishes verified native and standalone Deno
  assets before the JSR package, including the accepted benchmark evidence.

### Fixed

- The internal generation service now applies the historical first-key comma
  expansion to call-local input, allowing qualified corpus records such as
  `aor_pass,syll_augment` without changing the immutable index.

## [0.2.0] - 2026-08-25

Target project version: **0.2.0**. C ABI: **2**. Shared-library SONAME: **1**.

### Changed

- The structured ABI now uses independently assigned public morphology values;
  historical encodings are translated in an MPL-covered bridge.
- Opaque `stem_type` and `derivation_type` values were removed from
  `morpheus_analysis`.
- Morphology traits now use a complete 84-trait public bitset with zero-based,
  alphabetically ordered indices instead of exposing historical storage.
- Historical formatter declarations moved to `<morpheus/compat.h>` and their
  implementation moved to `src/compat/`.
- The normalized public API, Deno binding, and independently written project
  support files are explicitly AGPL-3.0-or-later; inherited engine, bridge,
  compatibility, fixtures, and derived internal headers remain MPL-2.0.

### Removed

- `morpheus_result_all_morph_flags()`, made redundant by the complete public
  trait bitset embedded in every structured analysis.

### Fixed

- Apple Silicon qualification now validates the current versioned Mach-O
  install name instead of assuming the previous SONAME.

## [0.1.3] - 2026-08-24

Target project version: **0.1.3**. C ABI: **1**. Shared-library SONAME: **0**.

### Added

- The Deno binding is now explicitly licensed under
  `AGPL-3.0-or-later`, independently of the MPL-2.0 native library.
- Linux CI now builds and verifies the standalone Deno binding archive,
  including its license and notice files.

### Changed

- Behavioral fixture tests now use CMake directly and no longer require Ruby.
- Obsolete inherited repository metadata and Ruby configuration were removed.
- Project documentation now describes the library independently of any
  particular downstream application.

### Fixed

- The CMake fixture runner detects optional JSON members without depending on
  version-specific diagnostic text.
- License references in the standalone Deno archive remain valid after
  extraction.

## [0.1.2] - 2026-08-24

Target project version: **0.1.2**. C ABI: **1**. Shared-library SONAME: **0**.

### Added

- A standalone, checksummed Deno binding source archive for each release.

### Fixed

- `hasMorpheusMorphFlag()` now accepts the analysis arrays returned by the Deno
  binding's `analyze()` and `analyzeRaw()` methods, as well as one
  individual analysis.

## [0.1.1] - 2026-08-24

Target project version: **0.1.1**. C ABI: **1**. Shared-library SONAME: **0**.

### Added

- Verified native release packages for Linux x86-64 glibc, Linux aarch64
  glibc, and macOS arm64, each with a SHA-256 integrity file.
- Extracted-package qualification that compiles and runs independent CMake and
  `pkg-config` consumers against every native archive.

### Changed

- Ordinary pull requests use the lower-cost Linux validation tier, while
  manual, weekly, and version-tag runs own the architecture qualification.
- Weekly platform qualification skips the costly matrix when `main` is
  unchanged and the preceding scheduled run succeeded; failed and changed
  revisions are still retried.
- Native package names state the operating system, architecture, and Linux libc
  contract explicitly.
- Linux package checks inspect ELF architecture and runtime dependencies.
  macOS checks inspect the arm64 Mach-O contract, install name, relocatability,
  and macOS 11.0 deployment target.

### Compatibility and data notes

- This release changes packaging and qualification only. The public C ABI
  remains version 1, the shared-library SONAME remains 0, and no runtime source
  or public symbol changed after 0.1.0.
- The Alpheios stemlib remains pinned at
  `4632415fe93c85e9fdca47a0c5a13f31385f0023`; native archives continue to
  exclude stem data.

## [0.1.0] - 2026-08-24

Target project version: **0.1.0**. C ABI: **1**. Shared-library SONAME: **0**.

### Added

- A C17 shared library with a versioned opaque ABI, caller-owned structured
  results, explicit status values, per-request options, and truncation flags.
- A typed Deno 2 FFI binding and a compatibility API used by `cruncher`.
- CMake and relocatable `pkg-config` packages, installed-consumer tests, and
  Alpine multiarchitecture runtime images.
- Native fixture coverage for the inherited Perseids data and the pinned
  Alpheios Greek stemlib.
- Release-comparable JSON benchmarks carrying code, stemlib, compiler, target,
  and runtime metadata.

### Changed

- The Deno `analyze()` result uses named grammatical values, named flag and
  truncation lists, and explicit nullable fields; `analyzeRaw()` preserves the
  numeric ABI representation for low-level consumers.
- Part-of-speech results now distinguish the stemlib's adverbs, articles,
  pronouns, numerals, prepositions, conjunctions, particles, and interjections
  instead of treating all indeclinables as adjectives. The Deno semantic
  result makes degree contextual, honors irregular degree flags, and
  canonicalizes epic submasks in combined dialect values.
- Requests for the optional HQ dictionary now fail once and silently with the
  public stemlib status when its dedicated indices are unavailable, instead of
  repeatedly writing diagnostics and returning an empty successful result.
- `cruncher` is now a client of the public library rather than an independent
  owner of the analyzer runtime.
- Mutable analyzer, dictionary, ending-table, conversion, collation, option,
  statistics, and output state is owned by explicit runtime contexts.
- Active string assembly and result conversion are bounded and transactional;
  capacity failures return errors without publishing partial output.
- The active runtime closure builds as strict ISO C17 with `-fno-common`, strict
  prototypes, conversion diagnostics, and either signed or unsigned `char`.
- Internal static archives remain build-only implementation details. The
  installed surface contains only the shared library, public header, discovery
  metadata, and optional `cruncher` executable.

### Removed from the supported contract

- Historical indexers, generators, converters, GUI programs, and other
  standalone utilities are retained only as classified reference source. They
  are not built, installed, or release-qualified.
- The shared library no longer imports process-terminating `exit()` or
  `abort()` paths; failures propagate through the public status contract.

### Compatibility and data notes

- ABI version 1 is the first published native interface. The pre-1.0 SONAME is
  0; incompatible layout or symbol changes require an explicit ABI review.
- The C implementation derives from Perseids commit
  `ab6898ffed335fc6169fa02c9940657a9b5a78e0`.
- The initially qualified Alpheios stemlib is pinned at
  `4632415fe93c85e9fdca47a0c5a13f31385f0023`. Updating that submodule is a data
  release change and must be reported independently from library code changes.
