---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Performance"
description: "How fast the library analyzes and generates, in each language and with several contexts, what costs time, and how to measure it."
keywords: "speed, benchmark, fast, throughput, latency"
---

# Performance

One context analyzes about 12,800 Greek words a second, and four contexts about 38,000, on a recent computer, through Node.js. This page compares the languages, gives the other measurements, and says what to do with them.

## Analysis

Words a second, warm, with the native library 0.10.0 and the WebAssembly module of the same version, on a small Linux server with 2 processors, over the 22,581 distinct forms of Thucydides and the Alpheios stem library:

| | 1 context | 2 contexts |
| --- | ---: | ---: |
| Python | 4,592 | 8,395 |
| Node.js | 3,865 | 5,747 |
| WebAssembly, data in memory | 2,837 | 5,505 |
| WebAssembly, mounted directory | 2,709 | 5,282 |

**The three packages do the same work here, and return the same number of analyses.** What differs is the way to the engine:

- **Python** calls the library directly.
- **Node.js** sends each word to another thread, so as not to block the program, and waits for it. The cost is the same for a short word and for a long one.
- **WebAssembly** runs the engine itself more slowly. Each instance has its own worker thread here, and the time to send the word and the analyses is included.

These are medians of five runs, which differ by up to 16 % on this server: a small difference between two rows may be noise. A faster computer changes the figures, and may change the distance between the rows.

## Since the first release

Native 0.10.0 analyzes Greek eight to eleven times as fast as 0.1.0, of August 2026, on a computer with an Apple Silicon processor of 12 cores, and five to six times as fast on a small Linux server. Words a second: on the first, through the JavaScript package of each version, over the 24 Greek words of the test corpus; on the second, through the C interface.

| | 0.1.0 | 0.10.0 | Gain |
| --- | ---: | ---: | ---: |
| Apple Silicon, the 24 words, 1 context | 1,510 | 12,752 | × 8.4 |
| Apple Silicon, the 24 words, 4 contexts | 3,522 | 38,348 | × 10.9 |
| Linux server with 2 processors, Thucydides 1, 1 context | 1,019 | 5,908 | × 5.8 |
| Linux server with 2 processors, Thucydides 1, 2 contexts | 1,829 | 11,208 | × 6.1 |

The 22,581 distinct forms of Thucydides took 28 seconds on this server, and now take 5. Most of the gain comes from two versions, 0.4.6 and 0.10.0: to go from an older one, see [Upgrading](/guide/upgrading). The speed costs no analysis: with the same data, both versions leave the same number of these forms without one, 21.

## Generation

The whole paradigm of two lemmas, with the native library 0.10.0 through Node.js, on the Apple Silicon computer:

| | Forms | 1 context | 4 contexts |
| --- | ---: | ---: | ---: |
| λόγος | 18 | 0.05 ms | 0.01 ms |
| ἵημι, the largest of the corpus | about 2,900 | 4.0 ms | 1.2 ms |

The time of four contexts is the mean time for each request. Python and WebAssembly take about twice as long for a large paradigm: on the Linux server, ἵημι takes 8 ms through Node.js, and 17 to 19 ms through the two others, with one context. Python makes an object for each form, one context at a time, and so gains little from a second one: 15 ms, against 5 ms for Node.js and 11 ms for WebAssembly. Filters reduce the number of forms returned, and so the time taken to make them.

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
- **In WebAssembly, choose between speed and memory**: with several instances, `writeStemlib()`, which keeps the data in memory, is 4 to 8 % faster than a mounted directory, which takes 20 MiB less.

## Measure

The [benchmarks](https://github.com/defense-humanites/libmorpheus/blob/main/docs/benchmarks.md) of the repository made these figures, and say how to run them on your machine, and how to compare two versions, or the languages, on whole texts. Their reports are kept, for each release, in [`bench/release-evidence`](https://github.com/defense-humanites/libmorpheus/tree/main/bench/release-evidence).
