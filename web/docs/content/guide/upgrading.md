---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Upgrading"
description: "Go from one version to the next: what the last releases change in your results, how to keep the library, the package, and the data together, and how to compare the analyses before and after."
keywords: "upgrade, update, migration, migrate, breaking changes, what's new, new version, pin, lock, regression, reproducible"
---

# Upgrading

A new version may correct an analysis, and so change your results without an error. This page says what the last one changes, how to go to it, and how to compare what it gives with what you had.

## Go to a new version

Ask for an exact version, so that your results change only when you decide it.:in[python node]{ Then acquire the native library that this version declares:}:in[c]{ Extract its archive in a new directory:}

```sh [python]
pip install libmorpheus==0.5.0
libmorpheus-native --output morpheus-native-0.7.0
```

```sh [node]
npm install --save-exact @libmorpheus/node@0.5.0
npx libmorpheus-native --output morpheus-native-0.7.0
```

```sh [wasm]
npm install --save-exact @libmorpheus/wasm@0.4.0
```

```sh [c]
# As in Getting started, with the archive of the new release
mkdir morpheus-native-0.7.0
tar -xzf libmorpheus-0.7.0-Linux-x86_64-glibc.tar.gz \
  --strip-components=1 -C morpheus-native-0.7.0
```

- **The library.**:in[python node]{ Upgrading the package does not replace it, and the package loads an older one without complaint, as long as its [ABI](/reference/versions#what-a-binding-declares) is the same: you would keep the former analyses. The command never writes over a directory, so give it a new one, and change the path in your program.}:in[wasm]{ It is compiled in the package, and changes with it: there is nothing else to acquire. Copy the module again where you serve it.}:in[c]{ A program linked to the shared library takes the new one without being compiled again, as long as the ABI is the same.}
- **The data.** Keep them when their revision has not changed, as from 0.6.0 to 0.7.0. `MORPHEUS-DATA.json`, beside them, gives the revision that you have, and the notes of each [release](https://github.com/defense-humanites/libmorpheus/releases) say when a package moves it.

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

Before you upgrade, save the analyses of words that matter to you, some hundreds taken from your texts, with the results that you have checked by hand. Compare sets of readings, and not lists: the order of the analyses, and how many differ by a quantity alone, mean nothing.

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
