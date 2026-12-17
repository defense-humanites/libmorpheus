<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# libmorpheus 0.7.0

This native release corrects the analyses of common words: capitalized Latin
words, ordinary Greek forms given to one dialect, and flags that one reading
left on the next. It also makes a context safe to use after a `fork()`,
bounds the time that one word can take, and gives the longest words the room
they lacked. Generation and the public header are unchanged. It is the
release WebAssembly binding 0.4.0 is compiled from and declares
([release-wasm-0.4.0.md](release-wasm-0.4.0.md)).

## Why a new version

Most of these defects were found by running what the documentation promises,
for the site of #122, then by an audit of `main`. All of them are in 0.6.0.

- **Capitalized Latin words** (#130, #143). They are also read as the same
  word in lowercase. *Verbum*, *Iniuria*, *Conuersio*, VIRTUSQUE, and INIVRIA
  had no analysis, and IUS only gave the proper noun *Ius*, not *jus*. In a
  word all in capitals, V is read both as the consonant and as the vowel:
  VOLVIT is *volvit* and *voluit*.
- **Greek dialects** (#153). A form that is both ordinary and dialectal has
  no dialect. ὁρῶντες was only epic, and ἡμέραι only Ionic.
- **Flags** (#154). An irregular entry no longer marks the readings found
  after it. The regular ἄλλα was `irregular-form`, and τοῦ was `enclitic`
  with the Doric dialect.
- **Greek crasis** (#155). It is found in a capitalized word: Κἀγώ, Τοὔνομα.
- **Fork** (#141). The processes that share a context after a `fork()` shared
  the positions of its files too, and silently lost or gained readings. With
  four processes of Python's `multiprocessing`, 36 to 74 of 8,000 Latin
  words were wrong.
- **Search time** (#142). Thirteen letters *i* in a row took 3.4 seconds, and
  each further one five times longer. The worst word found now takes about
  two seconds.
- **Long words** (#135). Words of 57 to 59 bytes wrote past the buffers of
  the engine, or ended in an internal error. A Greek word that begins with
  an accent also read one byte before a buffer.
- **`cruncher`** (#125). The program finds the library beside it, wherever
  the archive is unpacked.

The version is a minor one: analysis returns different records for common
words.

## Results and compatibility

**Analysis**, over the words of the Universal Dependencies treebanks as they
are written there, against a `v0.6.0` library built with the same compiler:

| | Greek (Perseus, PROIEL) | Latin (Perseus, PROIEL, ITTB, LLCT) |
| --- | ---: | ---: |
| Distinct forms | 63,492 | 54,274 |
| Forms that lose every analysis, or a lemma | 0 | 0 |
| Forms that gain their first analysis | 1 | 58 |
| Forms with more readings or lemmas | 0 | 50 |
| Forms whose dialects or flags alone change | 1,335 | 526 |
| Share of the text that these make | 4.42 % | 3.69 % |

Greek uses the Alpheios stem library, and Latin that of Perseids. No Latin
word in lowercase changes but for its flags. The gains are small here because
these texts capitalize few words. The 42,263 lowercase Latin forms that have
an analysis show them better, once capitalized:

| Forms left without analysis | 0.6.0 | 0.7.0 |
| --- | ---: | ---: |
| First letter (*Verbum*) | 1,692 | 0 |
| All capitals (VERBUM) | 5,631 | 0 |
| All capitals, V for *u* (VERBVM) | 5,811 | 23 |

A few forms still lack a lemma of the lowercase word: 4 with one capital, 8 in
capitals, and 62 in capitals with V for *u*, such as EQVITATV. None is common,
except SIVE, which gives *sive* where the lowercase `siue` only gives *si*.

Calls with `MORPHEUS_OPTION_STRICT_CASE` do not look for the lowercase word,
as before.

**Generation.** The 1,504 lemmas compared give the same 1,840,332 records
with both libraries, in the same order. The index is unchanged
(`8ba328ca…`), and so are the prepared indexes of earlier releases.

**ABI.** The C ABI stays **2** and the SONAME **1**. The public header does
not change. The longest word accepted stays 59 bytes.

**`cruncher`.** Its options do not change. With `-LS`, it counts three lemmas
instead of two for a word such as VOLVIT, because it compares neighbors only.

**Bindings.** The native archives contain no stemlib data. The Node.js and
Python bindings keep declaring native 0.6.0 until their next releases, 0.5.0.

## Measured effect

On the 2-vCPU Linux sandbox, over 20,000 forms of each language, with the two
versions alternated twice, an analysis takes 411 to 413 µs in Greek, against
406 to 419, and 81 µs in Latin, against 78. A capitalized Latin word takes
longer than before, about 150 µs instead of 100, since it is now read in full.

## Known limits

Found by the same audit, and left for later: #156 to #162. Among them:
EVACVATVR and 22 other forms in inscription capitals have no analysis, nor
has a word followed by a question mark; a relative path to the stem library
stops working after a change of directory; and Latin words in I are lost
under a Turkish locale.

## Release record

- Project version: **0.7.0**
- C ABI: **2**
- SONAME major: **1**
- Previous release tag: `v0.6.0`
- Benchmark evidence: pending (maintainer's schema 3 report from the
  controlled Apple Silicon host, on the candidate commit)
- Pre-release Linux CI: pending (the tagged commit's run)
- Pre-release platform qualification: pending (manual dispatch with
  `package_artifacts` on the exact candidate commit)

## Expected benchmark outcome

The release report is compared with
[`benchmark-0.6.0.json`](../bench/release-evidence/benchmark-0.6.0.json),
the accepted 0.6.0 report (`complete` scope):

```sh
sh bench/release.sh benchmark-0.7.0.json \
  bench/release-evidence/benchmark-0.6.0.json
```

All thirteen result counts must equal the baseline's: the 24 words of the
benchmark are Greek and give the same number of analyses, and generation is
unchanged. Every row should stay within noise.

## Remaining authorization

Before publication, a maintainer must:

1. run `bench/release.sh` on the candidate commit on the controlled host,
   have the report reviewed against the baseline and committed with its
   sidecar as `bench/release-evidence/benchmark-0.7.0.json`;
2. dispatch the platform workflow with `package_artifacts` for the candidate
   commit and inspect the three native archives;
3. confirm the final tagged Linux CI and platform runs and record their links
   above;
4. explicitly authorize creation of `v0.7.0`, then of `wasm-v0.4.0` on the
   same commit or a descendant with an unchanged runtime, and of
   `data-v0.3.1`.
