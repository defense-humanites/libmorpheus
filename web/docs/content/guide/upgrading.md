---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Upgrading"
description: "Go from one version to the next: what the last releases change in your results, how to keep the library, the package, and the data together, and how to compare the analyses before and after."
keywords: "upgrade, update, migration, migrate, breaking changes, what's new, new version, pin, lock, regression, reproducible"
---

# Upgrading

A new version may correct an analysis, and so change your results without an error. This page says what the last one changes, how to go to it, and how to compare what it gives with what you had.

## Go to a new version

**A minor version may change your results, and a patch version is not meant to**. From 0.10.0, for example, go to 0.10.1 as soon as it is out, and to 0.11.0 when you can compare your results.:in[python node wasm]{ These commands install the last patch of a minor version.}:in[python node]{ Then acquire the native library that the package declares:}:in[c]{ Extract the archive in a new directory:}

```sh [python]
pip install --upgrade "libmorpheus~=0.10.0"
libmorpheus-native --output morpheus-native-0.11.0
```

```sh [node]
npm install @libmorpheus/node@0.10
npx libmorpheus-native --output morpheus-native-0.11.0
```

```sh [wasm]
npm install @libmorpheus/wasm@0.8
```

```sh [c]
# As in Getting started, with the archive of the new release
mkdir morpheus-native-0.11.0
tar -xzf libmorpheus-0.11.0-Linux-x86_64-glibc.tar.gz \
  --strip-components=1 -C morpheus-native-0.11.0
```

::: for node wasm
npm writes `^0.10.0`, for example, in `package.json`. Before 1.0.0, this stands for the patches of 0.10 alone, which `npm update` then installs: you need no option to stay clear of 0.11.0.
:::

- **The library.**:in[python node]{ Upgrading the package, even to a patch, does not replace it, and the package loads an older one without complaint, as long as its [ABI](/reference/versions#what-a-binding-declares) is the same: you would keep the former analyses. The command never writes over a directory, so give it a new one, and change the path in your program.}:in[wasm]{ It is compiled in the package, and changes with it: there is nothing else to acquire. Copy the module again where you serve it.}:in[c]{ A program linked to the shared library works with the new one without being compiled again, as long as the ABI is the same. But one linked with `-rpath`, as [Install and link](/c/install-and-link#with-pkg-config) does, looks in the directory that it was given: put the new library there, in place of the old one, or link the program again.}
- **The data.** Those that you have still work, but **acquire them again** to have the [corrections](/guide/stem-data#corrections) of [data 0.7.0](#the-data-of-libmorpheus-data-0-7-0), in another new directory. `MORPHEUS-DATA.json`, beside them, gives the revision and the corrections that you have.

**To obtain the same results again**, for a publication or a test, keep the exact versions, patches included:in[python]{: `pip freeze` lists them for a `requirements.txt`}:in[node wasm]{: `package-lock.json` has them, and `npm ci` installs them}, with [the receipts](/guide/publish-your-results) of the library and of the data.

## The data of `@libmorpheus/data` 0.7.0

:in[python]{Python 0.10.0 makes the [corrections](/guide/stem-data#corrections) of this version. }:in[node]{Node.js 0.10.0 installs this version. }The library does not change. Acquire the data again:

```sh
npx @libmorpheus/data@0.7.0 --dataset alpheios --with-gener \
  --output ./greek-data-0.7.0
npx @libmorpheus/data@0.7.0 --dataset perseids --languages lat \
  --with-gener --output ./latin-data-0.7.0
```

:in[python]{`libmorpheus-data` does the same, but does not prepare the index of generation. }:in[node]{`npx libmorpheus-data` does the same. }:in[wasm]{Add `--subset runtime --manifest` if you serve the files to a browser. }

**The Greek data of Alpheios need the library 0.11.0**:in[python node]{, that of the packages from 0.9.0}:in[wasm]{, which WebAssembly 0.8.0 has}. An earlier one reads them, but gives a few words a flag that belongs to another: τρίχα, “in three”, the `dissimilation` of θρίξ. With an earlier library, keep the Greek data of 0.6.0, which `npx @libmorpheus/data@0.6.0` acquires.

Of the 1,228,287 Greek words that [Coverage](/guide/coverage) describes, 204 change, and 63 of the 272,029 Latin ones. No word that had an analysis is left without one.

- **Greek flags.** 57 entries have `apocope`, `dissimilation`, or `unaspirated-preverb`, which generation alone gave: κάδ, ἀμβολή, τριχός. When you ask for [Homeric forms](/guide/analysis-options#dialects), a reading with `apocope` and no other dialect is now `homeric`.
- **Lemmas of Latin.** *comedit* is under `comedo`, and no longer `con-edo#1`; it keeps its second reading, `con-edo#2`. *exesa* is under `exedo`, which was `ex-edo#1`, and *ambesa* under `ambedo`, which was `amb-edo#1`. *interfudit* is under `interfundo` alone, and no longer `inter-fundo#1` too. Generation gives the forms of `comedo`, and none for the former names, nor for `exedo#1`, `ambedo#1`, and `interfundo#1`. `con-edo` now gives only the forms of `con-edo#2`. If you store lemmas, [compare them](#compare-your-results).
- **Quantities.** The *e* of *abiete*, *ariete*, and *pariete* is short, and stays long in the nominative. *aries* is masculine.

Keep the Latin data and their index of the same version together: the index changes, and that of Greek does not.:in[python]{ The option `--gener-index` of the package 0.10.0 takes the Latin index of data 0.7.0 alone, and that of 0.9.0 the index of 0.6.0.}

## From 0.10.0 to 0.11.0

Native 0.11.0 comes with Python 0.9.0, Node.js 0.9.0, and WebAssembly 0.8.0.:in[python]{ Python 0.9.0 acquires [the data of 0.6.0](#the-data-of-libmorpheus-data-0-6-0), and Python 0.10.0 [those of 0.7.0](#the-data-of-libmorpheus-data-0-7-0).}:in[node]{ Node.js 0.9.0 acquires [the data of 0.6.0](#the-data-of-libmorpheus-data-0-6-0), and Node.js 0.10.0 [those of 0.7.0](#the-data-of-libmorpheus-data-0-7-0).} The speed is the same, but for Greek words without a breathing when the accents are ignored, which take about a quarter more time. The results change in these cases:

- **Greek without accents.** When you [ignore the accents](/guide/analysis-options#accents), a word without its breathing is read with both: `*aqhnai`, `*ellas`, and `rhtwr` had no analysis, and `en` was not ἐν. The short words have more lemmas than before.
- **Latin spellings.** *u* is read for *v* in more words (*ceruical*, *uua*), and *ex-* for *exs-* (*exultate*). `'rosa`, after a quotation mark, is *rosa*. *comedit* is read, and *conedit*, which no text of [our corpora](/guide/coverage) has, no longer is.
- **Rare Greek compounds** are read: those of three preverbs, or with a preverb cut short.
- **The scansion** of *pariete*, *parietibus* tries their *i* as a consonant, as in *abiete*: two more verses of the *Aeneid* are sure.
- **The flags are more complete.** Of 147,068 forms of the Greek corpora, 3,960 change, nearly all by a flag, a region, or the text of the stem: only 4 gain or lose a reading. A reading that unites several entries of the data now has the flags that are true in all its dialects, whatever the order of the entries. If you filter by a flag, read [what the flags do not say](/reference/morphology-flags#limits).
- **The regions** of a form, such as `laconia`, are given: the field was always empty.
- **Generation** gives the compounds of ἀμφί their elided forms, ἀμφέβαλε beside ἀμφιέβαλε, and no longer gives what analysis does not read: compounds of several preverbs, as προεπαρελάμβανον, and the nouns and adjectives that were under a verb. In Latin, most of the repeated forms are gone, with their flag `has-preverb`: do not use this flag to find the compounds.

**A stem library without `stemsrc/vbs.cmp.ml`**, the list of compound verbs, is refused when it is opened. The data that the commands acquire have it.:in[wasm]{ If you choose the files that you load, add this one to [the others](/wasm/module-and-data#the-files).}

:in[python]{**The options of an analysis** are the members of `AnalysisOption`. The former name, `Option`, still works, but an earlier version of the package cannot load the options that this one pickles.}:in[node wasm]{**The options of an analysis** are the members of `MorpheusAnalysisOption`. The former name, `MorpheusOption`, still works.}:in[wasm]{ `analyzeCompat()` is deprecated: use `analyze()`.}:in[c]{**[The compatibility API](/c/cruncher)** and the program `cruncher` are deprecated, and do not change: they stay in all the versions of ABI 2.}

## The data of `@libmorpheus/data` 0.6.0

Those of 0.7.0 have the same [corrections](/guide/stem-data#corrections), and more. Those of 0.6.0 work with native 0.10.0 too.:in[python node]{ The packages 0.9.0 acquire them.} Of the 1,228,287 words of the Greek corpus that [Coverage](/guide/coverage) describes, 1,713 change, and 184 of the 272,029 Latin ones:

- **Most of these changes are of a gender or a dialect**: ναῦς is feminine in all its readings. The lemmas stay the same.
- **More words are read**: ἀλάλυγξ, ἀγλαόπαις, *Antagoras*, *progener*. They are rare.
- **Readings that the sources of the data do not have disappear**: λιπεῖν is only a form of λείπω, and no longer of λιπάω; ὄμβρος is no longer read twice. Three words lose every analysis: their editions write them without a breathing, or with a misplaced one.
- **ἑστήξουσα** and the like are participles, and no longer indicatives.
- **Some lemmas change their name**: *revertit* is under `reverto`, and no longer `revorto`, and 37 Greek names without a right breathing are corrected or taken out. `iso/domos` is now `i)so/domos`, and `*euripi/dhs` gives way to `*eu)ripi/dhs`. If you store lemmas, [compare them](#compare-your-results).
- **Generation** gives Σάτυρος, Καῖσαρ, and *Cyclops* their singular, which was missing, and no longer the forms of λιπάω that came from a wrong dialect.

Keep the data and the index of the same version together. The subset `runtime` no longer has `Greek/stemsrc/lemlist`, which the library does not read: take the whole data if you read this file yourself.

## From 0.9.1 to 0.10.0

Native 0.10.0 comes with Python 0.8.0, Node.js 0.8.0, and WebAssembly 0.7.0. The data do not change. Greek is analyzed about three times as fast, Latin nearly twice, and generating the paradigms of many Greek lemmas takes a little less than half the time. The results change in these cases:

- **Generation by dialect** no longer misses forms. With Ionic, there was no ἔχον or γράψα without augment, which came as epic alone. Such a form now comes again, in its other dialects, without a filter too: καταβάλλω had 6,605 records, and has 6,673. If you count or list the forms of a lemma, unite those that are the same, or that differ by their dialects alone. No form disappears.
- **The exhaustive option** gives every form of the default again. It had lost some, as the Ionic ἐνεικέατο of φέρω.
- **The dialects of some Greek analyses** are corrected: ἐπανίσταται and other compounds of several preverbs are no longer Ionic, and κατελεῖν, under καθαιρέω, is Ionic where it was of every dialect. Of 63,492 forms of the treebanks, 440 change, in their dialects or in the flag `unaspirated-preverb`. No analysis is added or lost, unless you give an option of dialect: `attic` no longer lets a few Ionic readings through, as one of ἀπαντήσει.
- **In Latin**, some forms of a few compounds, such as *eripio*, lose the flag `no-comparison`, which the variants of the preverb gave them by mistake. A request without these variants gives what it gave.

:in[node]{`libmorpheus-setup --dataset perseids` takes `--with-gener`, for the index of Latin.}:in[wasm]{The package has the names of the codes, in [`@libmorpheus/wasm/names`](/wasm/module-and-data#names-for-the-codes). If you copied `names.mjs` from this site, import it from there.}

::: for wasm
WebAssembly 0.7.1 corrects the module for bundlers, and changes no result: `createMorpheus()` finds `morpheus.wasm` in the production build of Vite, webpack, or Rollup, where it failed with a 404. If you copied the module among your static files for this reason, you can remove it, and `moduleUrl` with it: see [Browsers](/wasm/browsers#with-a-bundler).
:::

## From 0.9.0 to 0.9.1

Native 0.9.1 comes with Python 0.7.1, Node.js 0.7.1, and WebAssembly 0.6.1. The analyses of real words and the generated forms do not change, nor do the data. **Upgrade if you analyze Latin words from anyone**, or on an x86-64 computer without AVX2:

- **A short made-up Latin word** could keep the analyzer busy for seconds, or minutes. The library now tries 1,000 spellings of a word at most, and gives the analyses that it has found by then, usually none. Still limit the length of the texts that you scan: 4,096 bytes of such words take about half a minute.
- **The Linux x86-64 library** runs on every x86-64 processor again. From 0.4.4 to 0.9.0, it stopped with an illegal instruction on those without AVX2.
- **The Python and Node.js packages** know the native archives that they install by their SHA-256, and no longer trust the checksum published beside them.
- **Values that no code can be**, as `2**32` for a tense in Python, or flags of `1n << 64n` in WebAssembly, are refused. They were ignored, or read as another value.

## From 0.8.0 to 0.9.0

Native 0.9.0 comes with Python 0.7.0, Node.js 0.7.0, WebAssembly 0.6.0, and the data tool 0.5.0. It adds [scansion](/guide/scansion), and [generation](/guide/generation#latin) for Latin. Analysis gives the same results over the same data. Greek generation changes in these cases:

- **A name without a number** stands for all the homographs that the data number, each form under its own lemma, in both languages. `le/gw` and `o(do/s` gave nothing, since the data call them `le/gw2` and `o(do/s1`; `w(/ra` gave the Ionic word alone, and now gives the season, `w(/ra2`, too. To keep one word, ask for its number, or keep the forms of its lemma, as [Search a text by lemma](/guide/recipes/search-by-lemma#a-name-and-its-homographs) does.
- **More forms by default**: every rule that the tables give a principal part (πράττω beside πράσσω, τιμάσω beside τιμήσω), Attic προὔ- (προὔβαλλον), ξυ- in the nouns and adjectives of σύν (ξύμμαχος), the apocopes that the table of preverbs does not spell (ἀνστάντες), the variants of the compounds of several preverbs (ξυνεπέθετο), the irregular forms of compounds (ξύνθεσαν), and the accents of a few clitics (τινῶν, σφίσι). καταβάλλω had 5,825 forms, and has 6,605. Of the words of the Perseus treebank, 98.7 % are among the forms of their lemma, against 97.3 %.
- **The [exhaustive option](/guide/generation#all-that-analysis-recognizes)** is new, and adds all that analysis recognizes, with the flag `mixed-dialects`. An earlier native library refuses it.

**The data are corrected** when you acquire them again. In Latin, *amator* and *amantor* are read as imperatives, *ferrem* as a subjunctive, *natus* as the participle of *nascor*, and *divisa* is no longer a form of *divisor*. Some Latin compounds change their name, as *redeunt*, which was under `re-eo#1` and is under `redeo`: if you store lemmas, [compare them](#compare-your-results). The Greek generation index changes too, and gives the compounds of ἵημι all their forms: prepare it again with `--with-gener`. The Python command takes only the new one.

## From 0.7.0 to 0.8.0

Native 0.8.0 comes with Python 0.6.0, Node.js 0.6.0, and WebAssembly 0.5.0. The library changes these analyses:

- **Punctuation** hides fewer words. Every word followed by a question mark had no analysis, and most Greek words with a capital had none after a straight quotation mark or a bracket. If you left these marks in the words, run the analysis again.
- **Greek flags**: `late` and `poetic` are given dialect by dialect. χρυσέῃ is epic, and poetic in Ionic, in two readings; ἕλκει is no longer late.
- **Latin capitals**: *EQVITATV*, *QVAMDIV*, *EVACVATVR*, and some others are read.
- **The `quick` [option](/guide/analysis-options)** leaves out the verbs without augment too, once the form is found as another word: λίθου is only λίθος.

**Generation** returns the same forms, over the same data. It now fails when a file of the data cannot be read: it could return a part of the paradigm, without an error.

**The data are corrected** when you acquire them again: Ἀπόλλων, *obses*, or *itur* are read. Some compound verbs change their name, as ἐκδέρω, `e)kde/rw`, which was `e)k-de/rw`: if you store lemmas, [compare them](#compare-your-results). The generation index changes too, and the Python command takes only the new one.

## From 0.6.0 to 0.7.0

Native 0.7.0 comes with Python 0.5.0, Node.js 0.5.0, and WebAssembly 0.4.0. Generation returns the same forms, and the analyses change in these cases:

- **Latin words with a capital** are [also read in lowercase](/guide/latin#how-latin-is-written): *Verbum*, *Iniuria*, *VIRTVS* had no analysis, and *IAM* gave only the name `Ia`.
- **Greek dialects**: an ordinary form is no longer given to one dialect alone, as ὁρῶντες was to the epic, and ἡμέραι to the Ionic.
- **Flags**: a form no longer has those of another entry. The ἄλλα of ἄλλος was `irregular-form`.
- **Crasis** is undone under a capital too: Κἀγώ had no analysis.
- **WebAssembly without options** also reads in lowercase a word that has a capital, as the other packages do: Λόγος had no analysis. Pass `{ strictCase: true }` for the former results.

**If you analyzed texts in several processes**, as with `multiprocessing` in Python, with a context opened before they started, run the analysis again: until 0.7.0, the processes could lose or gain readings, without an error.

The [changelog](https://github.com/defense-humanites/libmorpheus/blob/main/CHANGELOG.md) has the rest, and the earlier versions.

## Compare your results

Before you upgrade, save the analyses of words that matter to you, some hundreds taken from your texts, with the results that you have checked by hand. :in[c]{The programs below are in Python: in C, write the readings to a file, one on each line, sort it, and compare the two files with `diff`. }Compare sets of readings, and not lists: the order of the analyses, and how many differ by a quantity alone, mean nothing.

```python
import json
from pathlib import Path


def readings(form):
    return {
        " ".join(map(str, (
            a.lemma, a.part_of_speech, a.person, a.grammatical_number,
            *a.genders, *a.grammatical_cases, a.tense, a.mood, *a.voices,
        )))
        for a in greek.analyze(form)
    }


forms = ["e)/lusa", "lo/gou", "o(rw=ntes"]
saved = {form: sorted(readings(form)) for form in forms}
Path("before.json").write_text(json.dumps(saved))
```

```js [node]
import { readFile, writeFile } from "node:fs/promises";

async function readings(form) {
  return new Set((await greek.analyze(form)).map((a) =>
    [
      a.lemma, a.partOfSpeech, a.person, a.grammaticalNumber,
      ...a.genders, ...a.grammaticalCases, a.tense, a.mood, ...a.voices,
    ].join(" ")
  ));
}

const saved = {};
for (const form of ["e)/lusa", "lo/gou", "o(rw=ntes"]) {
  saved[form] = [...await readings(form)];
}
await writeFile("before.json", JSON.stringify(saved));
```

```js [wasm]
import { readFile, writeFile } from "node:fs/promises";

const readings = (form) =>
  new Set(greek.analyze(form).map((a) =>
    [
      a.lemma, a.partOfSpeech, a.person, a.number, a.gender,
      a.grammaticalCase, a.tense, a.mood, a.voice,
    ].join(" ")
  ));

const saved = {};
for (const form of ["e)/lusa", "lo/gou", "o(rw=ntes"]) {
  saved[form] = [...readings(form)];
}
await writeFile("before.json", JSON.stringify(saved));
```

With the new version, the same function says what is lost and what is gained:

```python goes-on
before = json.loads(Path("before.json").read_text())
for form, old in before.items():
    new = readings(form)
    for reading in sorted(set(old) - new):
        print("lost", form, reading)
    for reading in sorted(new - set(old)):
        print("gained", form, reading)
print(len(before), "forms compared")
# → 3 forms compared
```

```js [node] goes-on
const before = JSON.parse(await readFile("before.json", "utf8"));
for (const [form, old] of Object.entries(before)) {
  const now = await readings(form);
  for (const reading of old) {
    if (!now.has(reading)) console.log("lost", form, reading);
  }
  for (const reading of now) {
    if (!old.includes(reading)) console.log("gained", form, reading);
  }
}
console.log(Object.keys(before).length, "forms compared");
// → 3 forms compared
```

```js [wasm] goes-on
const before = JSON.parse(await readFile("before.json", "utf8"));
for (const [form, old] of Object.entries(before)) {
  const now = readings(form);
  for (const reading of old) {
    if (!now.has(reading)) console.log("lost", form, reading);
  }
  for (const reading of now) {
    if (!old.includes(reading)) console.log("gained", form, reading);
  }
}
console.log(Object.keys(before).length, "forms compared");
// → 3 forms compared
```

**A lost reading deserves a stop**: look at each, and [report](https://github.com/defense-humanites/libmorpheus/issues) those that were right. Compare the dialects and the flags apart, if you use them: corrections change them more often than the lemmas, and a label that goes was often wrong. A result that stays the same is stable, which does not make it right: only the words that you have checked by hand tell you that.
