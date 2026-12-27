---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Stem data"
description: "The two stem libraries that the packages acquire, how to choose between them, the options of the command, the generation index, and why no package contains the data."
---

# Stem data

The code contains no vocabulary: the lemmas, stems, and endings are in a stem library, which you acquire separately. This page presents the two datasets that the packages know, each with its stem libraries, and the command that acquires them.

## Two datasets

| | `alpheios` | `perseids` |
| --- | --- | --- |
| Published by | [Alpheios](https://github.com/alpheios-project/morpheus) | [Perseids](https://github.com/perseids-tools/morpheus) |
| Ancient Greek | yes | yes |
| Latin | no | yes |
| Generation, with the index | yes | Latin only |
| Files that the runtime reads | 6 MiB | 3 MiB for Latin, 7 MiB for Greek |
| Generation index | 16 MiB | 6 MiB |

**For Greek, take `alpheios`**, the reference of this project: it is the one that is still maintained. **For Latin, take `perseids`.** An application for both acquires both, each in its directory, and opens a context on each.

Their analyses differ. Perseids also finds ἔλυσα under a verb ἐλύω, which Alpheios does not have: compare results only between applications that use the same dataset, at the same revision.

## The command

:n[libmorpheus-data / npx libmorpheus-data / npx @libmorpheus/data / npx @libmorpheus/data] downloads the dataset from its publisher, at the revision that the package pins, checks every file and the license against known digests, [corrects some errors](#corrections), and writes the result in a new directory. It never writes over an existing one.

| Option | Effect |
| --- | --- |
| `--dataset <alpheios\|perseids>` | The dataset. |
| `--output <directory>` | The directory to create. |
| `--subset runtime` | Writes only the files that the library reads, without the sources from which they were made. |
| `--languages <grc,lat>` | Keeps only these languages. |
| `--manifest` | Also writes `stemlib-manifest.json`, the list of the files with their sizes and digests, for [WebAssembly](/wasm/module-and-data). |
| `--no-corrections` | Writes the data exactly as their publisher has them. |
| `--with-gener` | Prepares the generation index: Greek with `alpheios`, Latin with `perseids`. Not in the Python command. |
| `--gener-index <path>` | Installs an index already prepared, once its digest is verified. Only in the Python command. |

Beside the data, it writes the license of the publisher, `UPSTREAM-LICENSE`, and a receipt, `MORPHEUS-DATA.json`, with the origin, the revision, the corrections, and the digests: keep them with the data.

:in[python node]{The package also has `libmorpheus-setup`, which acquires the native library and a dataset together, and `libmorpheus-native`, for the library alone. }Nothing is acquired but by these commands: installing a package runs no script, and the library downloads nothing when it runs.

## Corrections

The commands correct a few errors of the stem libraries that can be proved from their own sources, so that these words have their analyses:

| Language | Correction | What it brings |
| --- | --- | --- |
| Greek, of Alpheios | `undeclared-classes` | Ἀπόλλων, Βαραββᾶς, and the other nouns of six classes |
| | `compound-verbs` | The right name of about fifty compound verbs: ἐξέδειρε is `e)kde/rw` |
| | `mislabeled-records` | νεῶν, ships, in Attic; ἔασι, and four other records |
| | `unread-entries` (0.6.0) | ἀλάλυγξ, ἀγλαόπαις, Βεθήλ, and other entries that were never found |
| | `lost-labels` (0.6.0) | The gender, the dialect, or the person that the source gives: λιπεῖν is only a form of λείπω. Since 0.7.0, the flags `apocope`, `dissimilation`, and `unaspirated-preverb`: κάδ, ἀμβολή, τριχός |
| | `wrong-headwords` (0.6.0) | The breathing of ἰσόδομος, Ἱεραπολίτης, and other headwords |
| | `future-perfect-participles` (0.6.0) | ἑστήξουσα as a participle |
| Latin | `latin-classes-without-endings` | *obses*, *praeses*, *concors*, *discors*, and the like |
| | `latin-unknown-classes` | *crater*, *onager*, *character*, *paterfamilias* |
| | `latin-mislabeled-records` | *itur*, *eatur*, *ibitur*, *iretur* |
| | `latin-empty-stem` | *ens*, *entis* |
| | `latin-ending-tables` | The imperatives *amator*, *amantor*, the supine, *audaci*, *acris* |
| | `latin-wrong-records` | *ferrem* as a subjunctive, *natus* under *nascor*, *animalia* under *animal* |
| | `latin-compound-verbs` | The right name of some compounds: *redeunt* is `redeo`, and *senatat* no form of *senator*. Since 0.6.0, *revertit* is `reverto`, and no longer `revorto`; since 0.7.0, *comedit* is `comedo` |
| | `latin-unread-entries` (0.6.0) | *Antagoras* and 56 other names in *-as*, *Adiatorix*, *progener* |
| | `latin-lost-labels` (0.6.0) | The gender of *lis*, *compos*, and some others |
| | `latin-short-cases` (0.7.0) | The short *e* of *abiete*, *ariete*, *pariete*, and the gender of *aries* |

The corrections marked 0.6.0 or 0.7.0 come with that version of `@libmorpheus/data`, and the later ones.:in[python node]{ The commands of the Python and Node.js packages make the first ones from version 0.9.0, and the others from 0.10.0.} Those of 0.7.0 for Greek [need the library 0.11.0](/guide/upgrading#the-data-of-libmorpheus-data-0-7-0).

They add words, repair names, and remove a few wrong readings; the rest of the data is as its publisher has it. The Greek data of Perseids are not corrected. [The rules and their evidence](https://github.com/defense-humanites/libmorpheus/blob/main/docs/analysis-data-corrections.md) are in the repository, with the errors of the sources that they let show. The receipt and the manifest name the corrections, and you [cite them](/reference/versions#cite-and-report) with the revision.

## The generation index

`gener.index` lists the stems of each lemma, as generation needs them. It is made from the sources of the dataset, Alpheios for Greek and Perseids for Latin, whose index is `Latin/gener.index`. The Greek one also needs the derivation rules of Perseids, which Alpheios does not have: the receipt names their revision, under `supportSource`. The indexes are published nowhere: `--with-gener` prepares it, and checks that it obtains the index with which the release was qualified. It always has its corrections, even with `--no-corrections`. Use the index that the same version of the packages prepared: the Python command refuses an index that it does not know.

## Open a directory

Give a context the directory that holds `Greek` or `Latin`, not these themselves. It checks the files it needs as it opens, and fails when one is missing.:in[python node wasm]{ The message says which language and which directory failed:}:in[c]{ The status is `MORPHEUS_STEMLIB_ERROR`, whatever the language or the file:}

```python
from libmorpheus import Language, MorpheusError

try:
    library.context("morpheus-data", Language.LATIN)
except MorpheusError as error:
    print(str(error).partition(": ")[0])
# → opening morpheus-data for Latin failed
```

```js [node]
try {
  library.createContext("morpheus-data", MorpheusLanguage.Latin);
} catch (error) {
  console.log(error.message.split(": ")[0]);
}
// → opening morpheus-data for Latin failed
```

```js [wasm]
const stemlib = morpheus.mountDirectory("morpheus-data", "/greek-data");
try {
  morpheus.open({ stemlib, language: MorpheusLanguage.Latin });
} catch (error) {
  console.log(error.message.split(": ")[0]);
}
// → opening /greek-data for Latin failed
```

```c
const char *path = "morpheus-data";
morpheus_context *none = NULL;
morpheus_status status = morpheus_open_path(
  MORPHEUS_ABI_VERSION, (const uint8_t *)path, strlen(path),
  MORPHEUS_LANGUAGE_LATIN, &none);
printf("%s\n", morpheus_status_message(status));
// → stemlib is unavailable or incomplete
```

## Redistribution

The packages contain no data because the rights over them are not settled. The files derive from dictionaries and from the work of several projects, whose notices do not say clearly what may be done with them. Each user obtains them from their publisher, under its terms.

This concerns you if your application ships the data, as a web page or a container image does: read [Licensing](/reference/licensing#the-stem-data) first.
