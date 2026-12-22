---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Performance"
description: "How fast the library analyzes and generates, in each language and with several contexts, what costs time, and how to measure it."
keywords: "speed, benchmark, fast, throughput, latency"
---

# Performance

One context analyzes about 12,500 Greek words a second, and four contexts about 38,000, on a recent computer. This page gives the measurements, and what to do with them.

## Analysis

Words a second, warm, on the same computer with an Apple Silicon processor of 12 cores, over the 24 Greek words of the test corpus and the Alpheios stem library:

| | 1 context | 2 contexts | 4 contexts |
| --- | ---: | ---: | ---: |
| Node.js, native library 0.10.0 | 12,752 | 21,124 | 38,348 |
| Python, native library 0.4.6 | 4,675 | 7,606 | 10,988 |
| WebAssembly, module of 0.4.6 | 3,798 | 6,693 | 10,949 |

**The rows are of different versions, and do not compare the languages.** The last two were measured before 0.10.0, which made the analysis of Greek about three times as fast, in every package. Even between two runs of one version, a few percent are noise. On a small Linux server, one context analyzes about 5,000 distinct forms of Greek texts a second.

## Since the first release

Native 0.10.0 analyzes Greek eight to eleven times as fast as 0.1.0, of August 2026, on the computer above, and five to six times as fast on a small Linux server. Words a second:

| | 0.1.0 | 0.10.0 | Gain |
| --- | ---: | ---: | ---: |
| Apple Silicon, the 24 words, 1 context | 1,510 | 12,752 | × 8.4 |
| Apple Silicon, the 24 words, 4 contexts | 3,522 | 38,348 | × 10.9 |
| Linux server with 2 processors, Thucydides 1, 1 context | 1,019 | 5,908 | × 5.8 |
| Linux server with 2 processors, Thucydides 1, 2 contexts | 1,829 | 11,208 | × 6.1 |

The 22,581 distinct forms of Thucydides took 28 seconds on this server, and now take 5. Most of the gain comes from two versions, 0.4.6 and 0.10.0: to go from an older one, see [Upgrading](/guide/upgrading). The speed costs no analysis: with the same data, both versions leave the same number of these forms without one, 21.

## Generation

The whole paradigm of two lemmas, with the native library 0.10.0 through Node.js, on the same computer:

| | Forms | 1 context | 4 contexts |
| --- | ---: | ---: | ---: |
| λόγος | 18 | 0.05 ms | 0.01 ms |
| ἵημι, the largest of the corpus | about 2,900 | 4.0 ms | 1.2 ms |

The time of four contexts is the mean time for each request. Python takes longer for a large paradigm, since it makes an object for each form. Filters reduce the number of forms returned, and so the time taken to make them.

## What the first call costs

| | Time |
| --- | ---: |
| Open a context, native | a few milliseconds |
| First generation of a context, index included | 20 to 30 ms |
| Create WebAssembly instances, with their data | 12 to 24 ms |

A context that stays open pays this once. Its memory, measured on Linux with the Greek data and the index:

| | After an analysis | After a generation |
| --- | ---: | ---: |
| A native context | about 2 MiB | about 18 MiB |
| A WebAssembly instance, with a mounted directory | about 2 MiB | about 18 MiB |
| A WebAssembly instance, with its data in memory | about 23 MiB | about 39 MiB |

## What to do

- **Keep the contexts open**: a program that opens one for each word spends its time opening.
- **Do not analyze the same form twice**: a text repeats its words, and a dictionary of those already seen spares most of the work.
- **Open several contexts** for a corpus, up to the number of cores: [Contexts and threads](/guide/contexts).
- **On a server, choose the native package** where it exists: it is faster than WebAssembly, and takes less memory.
- **In WebAssembly, choose between speed and memory**: with several instances, `writeStemlib()`, which keeps the data in memory, is 6 to 8 % faster than a mounted directory, which takes 20 MiB less.

## Measure

The [benchmarks](https://github.com/defense-humanites/libmorpheus/blob/main/docs/benchmarks.md) of the repository made these figures, and say how to run them on your machine, and how to compare two versions on whole texts. Their reports are kept, for each release, in [`bench/release-evidence`](https://github.com/defense-humanites/libmorpheus/tree/main/bench/release-evidence).
