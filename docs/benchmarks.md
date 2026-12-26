<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Runtime benchmarks

`bench/compare.mjs` measures the native library through the Node.js binding
(`bindings/js/node`, a Node-API addon) for analysis and generation and
compares analysis with the compatibility `cruncher` client on the same Beta
Code corpus. It is a manual benchmark rather than a CI performance gate:
shared runners execute only one-iteration protocol smoke tests.

The harness is plain Node.js (20 or later, ECMAScript modules, no
dependencies): `bench/compare.mjs` runs the measurements, `bench/report.mjs`
holds the report schema, the comparison and the release validation,
`bench/validate.mjs` is the validator's command line, and
`bench/wasm-runtime.mjs`, `bench/wasm-pool.mjs` and `bench/wasm-worker.mjs`
drive the optional WebAssembly models. Reports up to 0.4.5 (schema 2) were
produced by a Deno harness measuring the Deno FFI binding; the Node.js
harness produces schema 3 and establishes a new baseline, since the
measured binding changed (see [Comparing reports](#comparing-reports)).

Build the runtime and the addon first, then run:

```sh
cmake --preset dev -DMORPHEUS_BUILD_NODE_BINDING=ON
cmake --build --preset dev

MORPHEUS_LIBRARY="$PWD/build/dev/libmorpheus.so" \
MORPHEUS_NODE_ADDON="$PWD/build/dev/node/libmorpheus_node.node" \
MORPHEUS_STEMLIB="$PWD/stemlib" \
MORPHEUS_CRUNCHER="$PWD/build/dev/cruncher" \
node bench/compare.mjs \
  --iterations 20 \
  --warmup 2 \
  --contexts 1,2,4 \
  --cold-samples 10 \
  --generation-small 'lo/gos' \
  --generation-maximal 'i(/hmi'
```

Use `libmorpheus.dylib` on macOS. The addon opens the library named by
`MORPHEUS_LIBRARY`; it is built against the Node-API headers of the `node`
on `PATH` (`-DMORPHEUS_NODE_INCLUDE_DIR` names another installation). Pass
`--json` to produce a machine-readable report suitable for archiving with a
release or deployment evaluation.

Release reports should identify the exact code, data, and compiler inputs:

```sh
MORPHEUS_LIBRARY="$PWD/build/release/libmorpheus.so" \
MORPHEUS_NODE_ADDON="$PWD/build/release/node/libmorpheus_node.node" \
MORPHEUS_STEMLIB="$PWD/vendor/alpheios-morpheus/dist/stemlib" \
MORPHEUS_CRUNCHER="$PWD/build/release/cruncher" \
node bench/compare.mjs --json \
  --label release-candidate \
  --revision "$(git rev-parse HEAD)" \
  --stemlib-revision "$(git -C vendor/alpheios-morpheus rev-parse HEAD)" \
  --compiler "$(cc --version | head -n 1)" \
  > benchmark.json
```

On the controlled Linux or macOS host selected for release qualification, the
complete configure, build, CTest, benchmark, and validation sequence is wrapped
by:

```sh
sh bench/release.sh benchmark-0.4.0.json \
  bench/release-evidence/benchmark-0.3.2.json
```

The wrapper uses a checksummed complete index produced by the `gener_corpus`
CTest and exposes it through a temporary stemlib root. It never writes
`gener.index` into the tracked stemlib or the pinned Alpheios submodule.

That index is the historical one (`historical.mgi`, SHA-256 `5aa76d8c…`):
the source prepared with `--historical`, without the changes that the
default preparation makes: default principal parts, compound-only records
dropped, data patches and stem corrections (see
[gener-derivations.md](gener-derivations.md)). Generation rows therefore keep
measuring the same records as the retained baselines, and a change of data
does not pass for a change of speed. Adopting the complete index in the
benchmark takes a new baseline.

The release reports keep a noun and a simple verb (`lo/gos`, `i(/hmi`), so that
they stay comparable. A compound costs far more, for the variants of its
preverb. To measure one, on the index that applications use, run
`bench/compare.mjs` with
`--generation-small 'lo/gos' --generation-maximal 'pari/sthmi'`.

## Comparing releases on whole texts

`compare.mjs` measures the build of its tree, on 24 words. To know what a user
gains from one release to another, [`bench/compare-releases.py`](../bench/compare-releases.py)
measures the published libraries, on the first books of the *Iliad* (4,519 words)
and of Thucydides (22,307), and on the 22,581 distinct forms of all Thucydides:

```sh
npx --package @libmorpheus/data libmorpheus-data --dataset alpheios \
  --output morpheus-data
python3 bench/compare-releases.py --stemlib morpheus-data \
  --releases 0.1.0,0.4.6,0.10.0 --rounds 5 --output comparison.json
```

It needs Python 3.11 or later, and nothing else. It downloads the archives of the
releases for this Linux machine and checks them against their SHA-256 files; it
downloads the texts from the Perseus Digital Library (CC BY-SA 4.0) at a pinned
revision, and checks them against the digests that it holds. On macOS, or for a
build that is not published, name an installation prefix:
`--releases 0.10.0=/path/to/prefix`.

- **Every release has the same words, the same stem library and the same calls.**
  The script calls the C interface through `ctypes`: the functions that it uses
  have not changed since 0.1.0, so no binding comes between. It reads the analyses
  of no word, and only counts them. The words are converted to Beta Code before
  the clock starts, and each context analyzes 300 of them first.
- **Each measure has its own process, and the releases alternate**, so that a
  slower moment of the machine touches them all. A row is the median of the
  rounds; the report keeps every sample.
- `cruncher -T` is timed as a whole, with its start.
- `analyses` and `unanalyzed` tell whether the releases do the same work.

The report from 0.1.0 to 0.10.0 is retained at
[`bench/comparisons/comparison-0.1.0-0.10.0-linux-x86_64.json`](../bench/comparisons/comparison-0.1.0-0.10.0-linux-x86_64.json).
It was made on 2026-12-22 on a virtual Linux server with two processors, five
rounds, with the corrected Alpheios data of `@libmorpheus/data` 0.5.0. Words per second:

| | 0.1.0 | 0.4.6 | 0.10.0 | Gain |
| --- | ---: | ---: | ---: | ---: |
| Iliad 1, running text, 1 context | 783 | 1,331 | 4,463 | 5.7 |
| Iliad 1, running text, 2 contexts | 1,876 | 2,986 | 9,146 | 4.9 |
| Iliad 1, running text, cruncher | 1,006 | 1,999 | 4,926 | 4.9 |
| Thucydides 1, running text, 1 context | 1,019 | 2,067 | 5,908 | 5.8 |
| Thucydides 1, running text, 2 contexts | 1,829 | 3,872 | 11,208 | 6.1 |
| Thucydides 1, running text, cruncher | 1,065 | 2,271 | 6,082 | 5.7 |
| Thucydides, each distinct form once, 1 context | 820 | 1,448 | 4,586 | 5.6 |
| Thucydides, each distinct form once, 2 contexts | 1,729 | 3,159 | 8,816 | 5.1 |
| Thucydides, each distinct form once, cruncher | 980 | 1,589 | 4,833 | 4.9 |

The server is shared, and the slowest round of a row takes up to 1.9 times as
long as the fastest: read the gain as five to six times, and not to the decimal.
The same comparison over the 24 words of the controlled Apple Silicon host, from `benchmark-0.1.0.json` to
`benchmark-0.10.0.json`, gives 10.1 times for `cruncher-persistent`, which both
harnesses time in the same way. It gives 8.4, 9.1 and 10.9 times for the library
with one, two and four contexts, but through the Deno binding in 0.1.0 and the
Node.js one in 0.10.0. From 0.1.0 to 0.10.0, the analyses of Thucydides 1 go from
38,012 to 38,150, and the words without analysis stay the same number.

This comparison is no release evidence, and no threshold depends on it.

## Comparing the bindings

The Python and WebAssembly rows of `compare.mjs`, described below, are optional, and
the release reports do not have them.
[`bench/compare-bindings.py`](../bench/compare-bindings.py) measures the three
packages of one version together, on Linux or on an Apple Silicon Mac:

```sh
python3 bench/compare-bindings.py --rounds 5 --output bindings.json
```

It needs Node.js with npm, and Python 3.11 or later, the one that runs it being the
one that is measured. From npm, it installs the packages of the versions that this
tree declares, which acquire the native library and the corrected Alpheios data; it
then runs `compare.mjs` on the 24 words, a hundred times over, and on the distinct
forms of Thucydides, once after a warm-up. The JavaScript and Python sources of the
bindings are those of this tree: run it from a commit where they are the published
ones. The report has the median of the rounds, and every sample.

**It stops if one engine returns more records than another**, since they would not do
the same work. This happened: the harness asks for `StrictCase` in Node.js and Python,
and left the default in WebAssembly, which was the same until version 0.4.0 of the
package. Capitalized words were then read once more in WebAssembly alone. The harness
now asks for it everywhere. No retained report is concerned, since those with
WebAssembly rows are of 0.4.5 and 0.4.6, whose counts are equal.

Two reports of 0.10.0 are retained, both of 2026-12-22, with native 0.10.0, Node.js and
Python 0.8.0, and WebAssembly 0.7.0. On the controlled Apple Silicon host,
[`bench/comparisons/bindings-0.10.0-macos-arm64.json`](../bench/comparisons/bindings-0.10.0-macos-arm64.json):

| 24 words of the test corpus, words a second | 1 context | 2 contexts | 4 contexts |
| --- | ---: | ---: | ---: |
| Node.js | 13,546 | 22,311 | 39,485 |
| Python | 14,235 | 23,943 | 38,969 |
| WebAssembly, data in memory | 9,872 | 17,394 | 31,400 |
| WebAssembly, mounted directory | 9,593 | 15,672 | 28,355 |
| `cruncher` | 16,248 |  |  |

| Generation of `lo/gos`, ms | 1 context | 2 contexts | 4 contexts |
| --- | ---: | ---: | ---: |
| Node.js | 0.04 | 0.02 | 0.01 |
| Python | 0.07 | 0.06 | 0.06 |
| WebAssembly, data in memory | 0.09 | 0.05 | 0.02 |
| WebAssembly, mounted directory | 0.08 | 0.04 | 0.02 |

| Generation of `i(/hmi`, ms | 1 context | 2 contexts | 4 contexts |
| --- | ---: | ---: | ---: |
| Node.js | 3.97 | 2.03 | 1.06 |
| Python | 10.62 | 7.75 | 7.78 |
| WebAssembly, data in memory | 8.56 | 4.39 | 2.39 |
| WebAssembly, mounted directory | 8.53 | 4.40 | 2.37 |

| Thucydides, each distinct form once, words a second | 1 context | 2 contexts | 4 contexts |
| --- | ---: | ---: | ---: |
| Node.js | 8,902 | 16,226 | 30,883 |
| Python | 8,889 | 16,657 | 29,909 |
| WebAssembly, data in memory | 7,516 | 14,189 | 27,488 |
| WebAssembly, mounted directory | 7,128 | 13,426 | 25,982 |
| `cruncher` | 9,994 |  |  |

On a virtual Linux server with two processors,
[`bench/comparisons/bindings-0.10.0-linux-x86_64.json`](../bench/comparisons/bindings-0.10.0-linux-x86_64.json):

| 24 words of the test corpus, words a second | 1 context | 2 contexts |
| --- | ---: | ---: |
| Node.js | 6,117 | 8,733 |
| Python | 7,184 | 11,125 |
| WebAssembly, data in memory | 3,589 | 6,240 |
| WebAssembly, mounted directory | 3,519 | 5,849 |
| `cruncher` | 9,005 |  |

| Generation of `lo/gos`, ms | 1 context | 2 contexts |
| --- | ---: | ---: |
| Node.js | 0.10 | 0.06 |
| Python | 0.15 | 0.13 |
| WebAssembly, data in memory | 0.30 | 0.13 |
| WebAssembly, mounted directory | 0.20 | 0.13 |

| Generation of `i(/hmi`, ms | 1 context | 2 contexts |
| --- | ---: | ---: |
| Node.js | 8.26 | 5.21 |
| Python | 19.37 | 15.00 |
| WebAssembly, data in memory | 19.07 | 10.90 |
| WebAssembly, mounted directory | 17.09 | 10.73 |

| Thucydides, each distinct form once, words a second | 1 context | 2 contexts |
| --- | ---: | ---: |
| Node.js | 3,865 | 5,747 |
| Python | 4,592 | 8,395 |
| WebAssembly, data in memory | 2,837 | 5,505 |
| WebAssembly, mounted directory | 2,709 | 5,282 |
| `cruncher` | 5,334 |  |

## Python binding rows

Setting `MORPHEUS_PYTHON` to a Python 3.11 or later interpreter adds the
Python binding to the same run: `compare.mjs` starts
[`bench/python-bench.py`](../bench/python-bench.py) in isolated mode
(`-I -B`), which imports the binding of this source tree
(`bindings/python/src`) and opens the same library and stemlib. It measures
the same workloads with the same assignment of operations as the Node.js
rows: `python` analyzes the corpus words round-robin over each context
count, and `python-generation-<lemma>-warm` generates `iterations` times
per context. Each context runs in its own thread, as a Python application
would use them; `ctypes` releases the GIL during each native call, and the
binding's normalization runs under it. `startupMs` covers opening the
contexts.

Memory comes from `getrusage` in the Python process: `peakRssBytes` is that
process's peak resident set and `rssGrowthBytes` the growth of the peak during
the measurement, so they describe the Python process alone and are not
comparable with the Node.js rows' figures. The report records
`python: { version, implementation, binding }`. Python rows are optional:
`--baseline` compares them only when the baseline has the same engine and
context count, the release validation does not require them (but requires
the `python` record when they are present), and the libuv thread-pool bound
does not apply to them. `bench/release.sh` passes the variable through:

```sh
MORPHEUS_PYTHON="$(command -v python3)" sh bench/release.sh benchmark.json
```

The run stops at once if the interpreter is older than Python 3.11. On macOS,
`python3` is often the Xcode interpreter (3.9); name a newer one, such as
Homebrew's (`MORPHEUS_PYTHON="$(brew --prefix)/bin/python3.13"`).

## WebAssembly execution models

Setting `MORPHEUS_WASM_MODULE` to a built `morpheus.mjs` (see
[wasm.md](wasm.md)) adds the WebAssembly module to the same run, on the same
corpus, context counts and generation lemmas, so the native and WebAssembly
numbers in one report are directly comparable:

```sh
MORPHEUS_LIBRARY="$PWD/build/release/libmorpheus.so" \
MORPHEUS_NODE_ADDON="$PWD/build/release/node/libmorpheus_node.node" \
MORPHEUS_STEMLIB="$PWD/stemlib" \
MORPHEUS_CRUNCHER="$PWD/build/release/cruncher" \
MORPHEUS_WASM_MODULE="$PWD/build/wasm/wasm/morpheus.mjs" \
node bench/compare.mjs --iterations 20 --warmup 2 --contexts 1,2,4
```

The module is measured under both data placements the facade offers, selected
with `--wasm-data memfs,nodefs` (default both):

- `memfs`: the Greek runtime subset of the stemlib (`rule_files/`, the stem
  and ending indices, `endtables/out/`, `derivs/indices/derivind`,
  `stemsrc/vbs.cmp.ml`, and `gener.index` when present) is read once
  by the main thread and written into each instance's memory. Every `read()`
  the runtime makes is a copy inside the module; no system call is involved.
  This is the placement a server deployment should use.
- `nodefs`: each language directory is mounted from the host, so every
  `open`/`seek`/`read`/`close` of the historical lookup pattern is a real
  system call reached through Emscripten's JavaScript file system layer.

Warm measurements (`wasm-<mode>`, `wasm-<mode>-generation-<lemma>-warm`) run
over a pool of worker threads, one WebAssembly instance and one Greek context
per worker, with the `WebAssembly.Module` compiled once and shared through
structured cloning (`bench/wasm-pool.mjs`, `bench/wasm-worker.mjs`); word
assignment is identical to the native model operation for operation. Each
operation is one request to a worker, and its results are structured-cloned
back to the main thread, where the harness counts them: the pool pays what a
native binding call pays, a dispatch off the main thread and the results
materialized on it. Such reports record `wasmResultDelivery: "main-thread"`.
Reports without the field come from the first pool, which ran each worker's
batch inside the worker and returned only a count; `--baseline` does not
compare WebAssembly rows across the two deliveries. Their
`startup_ms` covers worker spawn, instantiation, data placement and context
creation. Cold measurements (`wasm-<mode>-cold`,
`wasm-<mode>-generation-<lemma>-cold`) compile and instantiate the module from
its bytes, place the data, open one context and run one operation per sample
in the main thread, the counterpart of `cruncher-cold`.

The report records `wasmModule`, `wasmModuleSha256` and `wasmRuntimeBytes` (the
MEMFS payload per instance). WebAssembly measurements are optional additions:
`--baseline` compares them only when the baseline contains the same engine and
context count, and the release validation does not require them.
`bench/release.sh` passes the variable through unchanged, so exporting
`MORPHEUS_WASM_MODULE` before running it adds the models to a release report.

The Node.js binding runs every asynchronous call on the libuv thread pool,
four threads unless `UV_THREADPOOL_SIZE` is set, so native rows wider than the
pool measure the pool rather than the contexts. `bench/release.sh` sets the
variable to the widest context count (at least four) unless it is already
set; `compare.mjs` records the size as `runtime.uvThreadpoolSize` and warns
when a context count exceeds it, and the release validator rejects native
rows wider than the recorded pool. Reports that predate the field were taken
with the default four threads.

The first comparison on the controlled host, from the harness before both
corrections, is retained at
[`bench/release-evidence/benchmark-0.4.5-wasm-comparison.json`](../bench/release-evidence/benchmark-0.4.5-wasm-comparison.json);
[wasm.md](wasm.md#controlled-host-2026-11-09) reads it. It is not a
release baseline. Two further comparisons are retained beside it:
[`benchmark-0.4.5-wasm-comparison-2.json`](../bench/release-evidence/benchmark-0.4.5-wasm-comparison-2.json),
the same sources measured with both corrections, and
[`benchmark-0.4.6-wasm-comparison.json`](../bench/release-evidence/benchmark-0.4.6-wasm-comparison.json),
native 0.4.6 through binding 0.1.4 against module 0.1.4, on which
[wasm.md](wasm.md#outcome-the-nodejs-binding-stays) bases the outcome.

Pass a previous report as the second argument to add the normalized comparison:

```sh
sh bench/release.sh benchmark-0.4.0.json \
  bench/release-evidence/benchmark-0.3.2.json
```

The schema 1 reports published with the first five native releases,
`v0.1.0` to `v0.2.0`, are retained under
[`bench/release-evidence/`](../bench/release-evidence/) with the SHA-256
sidecars published next to them; the retained files are byte for byte the
release assets. Each was produced on the controlled Apple Silicon host from
the exact commit its tag selects, with the Alpheios stemlib at
`4632415fe93c85e9fdca47a0c5a13f31385f0023`, and measures the five
historical analysis configurations only. The accepted 0.2.0 baseline is
[`benchmark-0.2.0.json`](../bench/release-evidence/benchmark-0.2.0.json)
with SHA-256
`d877dadd080a31ae75c8f970fb179a6638b54a2db0afd11c336eb9b2e33cf977`.
Generation was introduced in schema 2; the first accepted 0.3.0 report
establishes its performance baseline instead of fabricating a comparison
with 0.2.0. The release validator accepts schemas 2 and 3 only, so the
schema 1 reports are checked for integrity, not revalidated, by the
`release_metadata` test, which verifies every retained sidecar.

The accepted 0.3.0 preparation report is retained at
[`bench/release-evidence/benchmark-0.3.0.json`](../bench/release-evidence/benchmark-0.3.0.json)
with its companion SHA-256 file. The version-tag workflow verifies that
sidecar and publishes both files with the release assets.

The accepted 0.3.1 report is retained at
[`bench/release-evidence/benchmark-0.3.1.json`](../bench/release-evidence/benchmark-0.3.1.json)
with its companion SHA-256 file. It measures the Deno distribution candidate
against the accepted 0.3.0 evidence on the same controlled Apple Silicon host.
The native analysis and generation implementation, corpus, stemlib revision,
and generation-index digest are unchanged; the release decision records the
accepted comparison.

The accepted 0.3.2 report is retained at
[`bench/release-evidence/benchmark-0.3.2.json`](../bench/release-evidence/benchmark-0.3.2.json)
with its companion SHA-256 file. It compares the corrected Deno distribution
candidate with 0.3.1 on the same controlled Apple Silicon host. The measured
analysis and generation paths, corpus, stemlib revision, and generation-index
digest are unchanged; the release decision records the accepted comparison.

The accepted 0.4.0 report is retained at
[`bench/release-evidence/benchmark-0.4.0.json`](../bench/release-evidence/benchmark-0.4.0.json)
with its companion SHA-256 file. It measures the finalized stemlib-production
candidate against 0.3.2 on the same controlled Apple Silicon host. The release
decision records the reviewed timing and process-memory comparison.

The accepted 0.4.1 report is retained at
[`bench/release-evidence/benchmark-0.4.1.json`](../bench/release-evidence/benchmark-0.4.1.json)
with its companion SHA-256 file. Its release decision records the measured
comparison with 0.4.0.

The accepted 0.4.2 report is retained at
[`bench/release-evidence/benchmark-0.4.2.json`](../bench/release-evidence/benchmark-0.4.2.json)
with its companion SHA-256 file. It compares the corrected allocation path
against 0.4.1 on the same controlled Apple Silicon host; see the 0.4.2 release
decision for the reviewed results and the short warm-generation measurement.

The accepted 0.4.3 report is retained at
[`bench/release-evidence/benchmark-0.4.3.json`](../bench/release-evidence/benchmark-0.4.3.json)
with its companion SHA-256 file. It measures the provenance release against
0.4.2 on the same controlled Apple Silicon host; the native paths are
unchanged and the 0.4.3 release decision records the within-noise comparison
and identical result counts.

The accepted 0.4.4 report is retained at
[`bench/release-evidence/benchmark-0.4.4.json`](../bench/release-evidence/benchmark-0.4.4.json)
with its companion SHA-256 file. It measures the single-request index
loaders against 0.4.3 on the same host; result counts are identical, warm
latencies are within noise, the cold `cruncher` falls 15 %, and the 0.4.4
release decision explains the Deno-version-dependent RSS growth of the
four-context maximal generation.

The accepted 0.4.5 report is retained at
[`bench/release-evidence/benchmark-0.4.5.json`](../bench/release-evidence/benchmark-0.4.5.json)
with its companion SHA-256 file. It measures the stem-class release against
0.4.4 on the same host and toolchain; result counts are identical,
latencies are within noise, and the 0.4.5 release decision revises the
reading of the four-context maximal generation's RSS growth, which the
report shows to vary between runs under one Deno version.

The first schema 3 report, from the Node.js harness, is retained at
[`bench/release-evidence/benchmark-0.4.5-node.json`](../bench/release-evidence/benchmark-0.4.5-node.json)
with its companion SHA-256 file. It was produced on 2026-11-06 on the same
controlled Apple Silicon host and toolchain as the 0.4.5 report (Apple
Clang 2100.4.1.1; Node.js 26.13.0, binding 0.1.2), from the merge of the
harness migration, whose native sources are those of `v0.4.5`. It is the
baseline of the native binding, generation and cold rows for the next
release; its `cruncher-persistent` row, the one compared with the 0.4.5
report, differs by +0.1 %. The addendum of the
[0.4.5 release decision](release-0.4.5.md#addendum-nodejs-harness-baseline)
records what the two harnesses measure differently on an unchanged
library.

The second schema 3 report on the same sources,
[`bench/release-evidence/benchmark-0.4.5-node-packed.json`](../bench/release-evidence/benchmark-0.4.5-node-packed.json)
with its companion SHA-256 file, was produced on 2026-11-06 on the same
host from `2e8ebe63c6d0f915390c06e351e77efe3a8d25d8`, the merge of the
Node.js binding's packed result encoding (issue #47, pull request #48),
with the native sources still those of `v0.4.5`. Compared with the first
report (`complete` scope), the thirteen result counts are identical,
analysis and the `cruncher` rows are within noise, and generation falls by
44 to 58 % per warm operation (maximal paradigm: 6.3, 3.7 and 3.8 ms at
one, two and four contexts against 11.2, 8.7 and 8.7 ms) and 15 % cold,
now below the Deno-harness figures. It was the baseline of 0.4.6: the
harness measures through the binding, and a comparison with the earlier
report would attribute the binding's change to the library.

The accepted 0.4.6 report is retained at
[`bench/release-evidence/benchmark-0.4.6.json`](../bench/release-evidence/benchmark-0.4.6.json)
with its companion SHA-256 file. It was produced on 2026-11-09 on the same
host and toolchain (Node.js 26.13.0, binding 0.1.3) from
`f1bfad784df8af7cea1e0a05c5fcb506c0c22161`, the merge of the 0.4.6
preparation. Compared with `benchmark-0.4.5-node-packed.json` (`complete`
scope), the thirteen result counts are identical, analysis throughput
triples (mean latency −67 to −69 % for `node` and `cruncher-persistent`),
`cruncher-cold` falls by 16 % and generation stays within noise; the
[0.4.6 release decision](release-0.4.6.md#benchmark-evidence) reads it. It
was the baseline of 0.5.0.

The Node.js binding's direct decoding with shared frozen name arrays (pull
request #71) was measured on the same host, toolchain and native runtime
from `4b12528696cf9420401d5dcce76ee32f1c69828a` and is retained as
[`benchmark-0.4.6-node-decoding.json`](../bench/release-evidence/benchmark-0.4.6-node-decoding.json).
Compared with `benchmark-0.4.6.json` (`complete` scope, every result count
identical): maximal warm generation 3.17, 1.60 and 1.02 ms at one, two and
four contexts against 5.73, 3.60 and 3.75 ms, so 315, 624 and 985
operations per second where the binding had stayed near 270; small warm
generation −31 to −71 %; peak RSS of the generation rows −52 to −59 %;
analysis within noise (−0.8 to −3.7 %). The native runtime is unchanged, so
this is the binding's own cost removed.

Two comparisons of the Node.js and Python bindings on that host, with
`MORPHEUS_PYTHON` set, are retained as
[`benchmark-0.4.6-bindings-1.json`](../bench/release-evidence/benchmark-0.4.6-bindings-1.json)
(`fdfd576`, Python with cached name tuples) and
[`benchmark-0.4.6-bindings-2.json`](../bench/release-evidence/benchmark-0.4.6-bindings-2.json)
(`53c6db9`, Python accessors keeping the GIL). Both bindings analyze at the
runtime's speed; maximal warm generation reaches 274 / 560 / 933 operations
per second through Node.js and 102 / 136 / 136 through Python at one, two
and four contexts, against 68 / 69 / 42 for Python in the first run. The
[Python 0.2.2 decision](release-python-0.2.2.md) reads them.

The accepted 0.5.0 report is retained at
[`bench/release-evidence/benchmark-0.5.0.json`](../bench/release-evidence/benchmark-0.5.0.json)
with its companion SHA-256 file. It was produced on 2026-11-11 on the same
host and toolchain, through the tree's Node.js binding 0.2.0, from
`fa7f0a6ad7adae09e17cefa46df0119d1d080399`, the merge of the 0.5.0
preparation. Compared with `benchmark-0.4.6.json` (`complete` scope), the
thirteen result counts are identical and analysis is within noise. Warm
generation falls by 23 to 71 %, but from the binding's direct decoding, which
the baseline did not have. Against the bindings reports of the same decoding
on native 0.4.6, generation is within their own spread. The
[0.5.0 release decision](release-0.5.0.md#benchmark-evidence) reads it. It
was the baseline of 0.6.0.

The accepted 0.6.0 report is retained at
[`bench/release-evidence/benchmark-0.6.0.json`](../bench/release-evidence/benchmark-0.6.0.json)
with its companion SHA-256 file. It was produced on 2026-11-17 on the same
host and toolchain, through the tree's Node.js binding 0.3.0, from
`b00ee435eb1ec96b425df74a8aa40a9dc6c4271d`, the merge of the 0.6.0
preparation. Compared with `benchmark-0.5.0.json` (`complete` scope), nine
result counts are identical. The four maximal generation rows change as the
release decision predicted, since ἵημι returns 2,949 records instead of
2,918. Analysis is within noise. Generation is slower, by 51 to 78 % warm
for the maximal lemma and 35 to 42 % cold: the passes that 0.6.0 adds
cost this time. The
[0.6.0 release decision](release-0.6.0.md#benchmark-evidence) reads it. It
was the baseline of 0.7.0.

The accepted 0.7.0 report is retained at
[`bench/release-evidence/benchmark-0.7.0.json`](../bench/release-evidence/benchmark-0.7.0.json)
with its companion SHA-256 file. It was produced on 2026-12-17 on the same
host, through the tree's Node.js binding 0.4.0, from
`dad19fb9ec6575e3cd7ccb93e09c7665fe828784`, the merge of the 0.7.0
preparation. The compiler, Node.js, and macOS are newer than for the baseline
(Apple Clang build 2100.5.3.3, Node.js 26.15.0, macOS kernel 27.3.0).
Compared with `benchmark-0.6.0.json` (`complete` scope), the thirteen result
counts are identical, and every row is within 8 %. The
[0.7.0 release decision](release-0.7.0.md#benchmark-evidence) reads it. It
was the baseline of 0.8.0.

The accepted 0.8.0 report is retained at
[`bench/release-evidence/benchmark-0.8.0.json`](../bench/release-evidence/benchmark-0.8.0.json)
with its companion SHA-256 file. It was produced on 2026-12-19 on the same
host, through the tree's Node.js binding 0.5.0, from
`41de2586b5871535b48e16ba74d9bc8ee2f6466d`, the merge of the 0.8.0
preparation, with the same compiler as the baseline, and Node.js 26.15.1
instead of 26.15.0. Compared with `benchmark-0.7.0.json` (`complete` scope),
the thirteen result counts are identical. Every row is within 5 %, but for two
short ones, which differ by 8 µs and 0.2 ms, and the small paradigm at two and
four contexts, 6 % faster. The
[0.8.0 release decision](release-0.8.0.md#benchmark-evidence) reads it. It
was the baseline of 0.9.0.

The accepted 0.9.0 report is retained at
[`bench/release-evidence/benchmark-0.9.0.json`](../bench/release-evidence/benchmark-0.9.0.json)
with its companion SHA-256 file. It was produced on 2026-12-21 on the same
host, through the tree's Node.js binding 0.6.0, from
`7cdb169211dfab02ac24d4aa5dd1ffb45ddb6c48`, the merge of the 0.9.0
preparation, with the compiler, the system and the Node.js of the baseline.
Compared with `benchmark-0.8.0.json` (`complete` scope), the thirteen result
counts are identical. Every row is within 5 %, but for the small paradigm at
two contexts, 8 µs slower, which the lookup of the numbered homographs explains.
The [0.9.0 release decision](release-0.9.0.md#benchmark-evidence) reads it. It
was the baseline of 0.9.1.

The accepted 0.9.1 report is retained at
[`bench/release-evidence/benchmark-0.9.1.json`](../bench/release-evidence/benchmark-0.9.1.json)
with its companion SHA-256 file. It was produced on 2026-12-22 on the same
host, through the tree's Node.js binding 0.7.0, from
`4247fc1d5221b6fc32dfb7a68a8e0faf410aaaa8`, the merge of the 0.9.1
preparation, with the compiler, the system and the Node.js of the baseline.
Compared with `benchmark-0.9.0.json` (`complete` scope), the result counts are
identical. No row is more than 1 % slower. The
[0.9.1 release decision](release-0.9.1.md#benchmark-evidence) reads it. It
was the baseline of 0.10.0.

The accepted 0.10.0 report is retained at
[`bench/release-evidence/benchmark-0.10.0.json`](../bench/release-evidence/benchmark-0.10.0.json)
with its companion SHA-256 file. It was produced on 2026-12-22 on the same
host, through the tree's Node.js binding 0.7.1, from
`924bbee874461c24498aa2fb26e54c66f6e4f0c1`, the commit that the 0.10.0
preparation starts from, with the compiler, the system and the Node.js of the
baseline. Compared with `benchmark-0.9.1.json` (`complete` scope), seven result
counts are identical. The four maximal generation rows change as expected, since
ἵημι returns 2,959 records instead of 2,949. Warm analysis takes 60 to 68 % less time,
and the maximal paradigm 33 to 36 % less. The
[0.10.0 release decision](release-0.10.0.md#benchmark-evidence) reads it. It
was the baseline of 0.11.0.

The accepted 0.11.0 report is retained at
[`bench/release-evidence/benchmark-0.11.0.json`](../bench/release-evidence/benchmark-0.11.0.json)
with its companion SHA-256 file. It was produced on 2026-12-26 on the same
host, through the tree's Node.js binding 0.8.0, from
`80920a69462b105f3018b96c2bf8f1caa3999f49`, the commit that the 0.11.0
preparation starts from, with the compiler, the system and the Node.js of the
baseline. Compared with `benchmark-0.10.0.json` (`complete` scope), the result
counts are identical, and no row differs by more than 9.1 %, as between two runs
of the same commit. The
[0.11.0 release decision](release-0.11.0.md#benchmark-evidence) reads it.
**This report is the baseline of the next native release.**

The wrapper refuses a dirty tracked worktree or submodule, an uninitialized or
displaced Alpheios submodule, and an existing output path. Its label, stemlib
path, iteration counts, warmup, context list, and cold-sample count can be
overridden through the environment variables documented in the script without
weakening the release-report validator.

Before accepting the file as release evidence, validate both its completeness
and the revisions it claims:

```sh
node bench/validate.mjs benchmark.json \
  --label release-candidate \
  --revision "$(git rev-parse HEAD)" \
  --stemlib-revision "$(git -C vendor/alpheios-morpheus rev-parse HEAD)" \
  --compiler "$(cc --version | head -n 1)"
```

The validator requires full 40-character Git object IDs, compiler and platform
metadata, SHA-256 identities for both the analysis corpus and complete
generation index, native analysis with 1, 2, and 4 contexts, persistent and
cold `cruncher`, and both generation workloads with 1, 2, and 4 warm contexts
plus cold samples. It does not impose timing thresholds; accepting or
rejecting a measured regression remains an explicit release decision. It
accepts schema 3 (native engine `node`, Node.js runtime and binding version
recorded) and the retained schema 2 reports (native engine `ffi`, Deno
runtime recorded).

Benchmark schema 3 records the Node.js, V8 and libuv versions, the operating
system, architecture and kernel release, the binding package and version,
hardware concurrency, corpus path and SHA-256 digest, generation lemmas and
index digest, source and stemlib revisions, compiler label, run parameters,
and raw measurements. The revision and compiler values may instead be
supplied through `MORPHEUS_BENCHMARK_REVISION`, `MORPHEUS_STEMLIB_REVISION`,
and `MORPHEUS_BENCHMARK_COMPILER`.

## Measurements

The runner reports seven execution models:

- `node`: structured analysis through the Node.js binding, including the
  copy of native results into JavaScript objects (`ffi` in schema 2 reports:
  the same measurement through the Deno binding). Each configured context
  count is measured; work is distributed evenly and each context retains its
  required serial queue. Its `startup_ms` for the first context count
  includes loading the library and binding its symbols.
- `cruncher-persistent`: all measured words are sent through one `cruncher`
  process. Its one-time startup is amortized over the corpus, approximating the
  throughput behavior of a retained process worker. The measurement includes
  the compatibility formatter and pipe writes; standard output is discarded
  only after those costs have been paid.
- `cruncher-cold`: one process is started for each sample. This quantifies the
  startup cost but does not represent a persistent production process pool.
- `generation-small-warm` and `generation-maximal-warm`: the complete index is
  loaded before timing, then one lemma is generated repeatedly through each
  configured context count. `lo/gos` is the representative small paradigm;
  `i(/hmi`, whose qualified source block contains 544 explicit records, is the
  maximal workload.
- `generation-small-cold` and `generation-maximal-cold`: every sample creates a
  new context and performs its first generation lookup. This includes index
  validation and per-context service initialization. Operating-system file
  caches are not flushed, so it is a cold-context measurement, not a cold-disk
  benchmark.

For each model the report includes elapsed time, operations per second, mean
time per operation, returned result records where available, and startup time
where it can be isolated. Native binding measurements also sample the
process RSS, which includes the loaded native library, contexts, caches,
native results, and copied JavaScript objects.

The persistent-process startup is included in its elapsed time and amortized
over every measured word; it is not reported separately. The cold-process
startup value is the mean end-to-end duration per sample. RSS for child
`cruncher` processes is not currently sampled, so memory columns are reported
only for in-process measurements.

The default corpus is the set of unique `input` values from the option-free
Greek fixtures in `test/fixture.json`. This keeps both engines in their shared
strict-case mode; Latin, `-n`, and `-S` variants are excluded instead of being
measured under mismatched settings. Fixture output is deliberately not
compared: this benchmark measures analysis execution, not differential
correctness. Those contracts remain covered by the fixture tests.

## Interpreting results

Run benchmarks on otherwise idle native hardware, use a release build for
deployment decisions, and retain the JSON report with compiler, Node.js,
stemlib, CPU, and operating-system metadata. Compare at least:

1. single-context analysis latency against persistent-`cruncher` throughput;
2. analysis and warm generation scaling across context counts;
3. small versus maximal generation latency and returned record counts;
4. RSS growth per additional warmed context and workload;
5. cold context/index initialization and cold process startup as diagnostics.

Do not infer a production context count from shared CI results. Increase the
context count only while throughput improves without unacceptable RSS growth or
tail latency in the calling application.

## Comparing reports

Pass a prior JSON report with `--baseline` to compare matching engine/context
configurations:

```sh
node bench/compare.mjs --baseline previous.json --json > current.json
```

The output adds percentage changes for throughput, mean latency, peak RSS, and
RSS growth, with `comparisonBaselineSchemaVersion` and `comparisonScope`.
Positive throughput is an improvement; positive latency or memory is an
increase. A schema 3 baseline (`complete` scope) requires matching corpus and
generation-index digests, generation lemmas, and every native engine/context
pair; WebAssembly rows absent from the baseline are skipped.

A schema 1 or 2 baseline was measured by the retired Deno harness: its `ffi`
and generation rows timed the Deno FFI binding and its cold rows include
Deno's process spawning, so none of them is comparable with the Node.js
binding's rows, however close the native work is. With such a baseline the
scope is `cross-runtime` and only `cruncher-persistent` is compared: that row
times one `cruncher` process over the whole measured corpus, where the
harness's spawn and pipe costs are amortized over hundreds of operations.
The first schema 3 report accepted as release evidence therefore
establishes the baseline of the native binding, generation and cold rows;
the release decision records the `cruncher-persistent` continuity with the
schema 2 evidence instead of fabricating the other comparisons.

No timing threshold is enforced in CI because shared-runner variance would make
it unstable. CI tests report comparison, corpus validation and the
release-evidence validator deterministically (`node --test bench/test`),
validates the accepted 0.4.5 evidence, and executes a one-iteration
end-to-end smoke run against the retained schema 3 baseline, checking
that every measured row is compared. Release decisions use repeated
measurements on controlled hardware.
