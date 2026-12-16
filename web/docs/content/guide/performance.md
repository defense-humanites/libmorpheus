---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Performance"
description: "How fast the library analyzes and generates, in each language and with several contexts, what costs time, and how to measure it."
---

# Performance

One context analyzes some 4,700 Greek words a second, and four contexts 12,000, on a recent computer. The Python and Node.js packages analyze at the speed of the C library. This page gives the measures, and what to do with them.

## Analysis

Words a second, warm, on the same computer with an Apple Silicon processor of 12 cores, over the 24 Greek words of the test corpus and the Alpheios stem library:

| | 1 context | 2 contexts | 4 contexts |
| --- | ---: | ---: | ---: |
| Node.js, native library 0.6.0 | 4,672 | 7,603 | 12,056 |
| Node.js, native library 0.4.6 | 4,183 | 7,064 | 10,636 |
| Python, native library 0.4.6 | 4,675 | 7,606 | 10,988 |
| WebAssembly, module of 0.4.6 | 3,798 | 6,693 | 10,949 |

The measures come from different runs, and the differences of a few percent between the rows are noise. `cruncher`, the historical program, analyzes 4,964 words a second in one process with 0.6.0, and 1,500 with the first release of the library.

## Generation

The whole paradigm of two lemmas, with the native library 0.6.0 through Node.js, on the same computer:

| | Forms | 1 context | 4 contexts |
| --- | ---: | ---: | ---: |
| λόγος | 18 | 0.04 ms | 0.01 ms |
| ἵημι, the largest of the corpus | some 2,900 | 6.0 ms | 1.7 ms |

The time of four contexts is the mean time for each request. Python takes longer for a large paradigm, since it makes an object for each form. Filters reduce the number of forms returned, and so the time taken to make them.

## What the first call costs

| | Time |
| --- | ---: |
| Open a context, native | some milliseconds |
| First generation of a context, index included | 20 to 30 ms |
| Create WebAssembly instances, with their data | 12 to 24 ms |

A context that stays open pays this once. In memory, a native context takes a few MiB, and some 13 MiB more with the index; a WebAssembly instance some 25 MiB, data included.

## What to do

- **Keep the contexts open**: a program that opens one for each word spends its time opening.
- **Do not analyze the same form twice**: a text repeats its words, and a dictionary of those already seen spares most of the work.
- **Open several contexts** for a corpus, up to the number of cores: [Contexts and threads](/guide/contexts).
- **On a server, choose the native package** where it exists: it is faster than WebAssembly, and takes less memory.
- **In WebAssembly, keep the data in memory**, with `writeStemlib()`: a mounted directory is slower.

## Measure

The [benchmarks](https://github.com/defense-humanites/libmorpheus/blob/main/docs/benchmarks.md) of the repository made these figures, and say how to run them on your machine. Their reports are kept, for each release, in [`bench/release-evidence`](https://github.com/defense-humanites/libmorpheus/tree/main/bench/release-evidence).
