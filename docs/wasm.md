<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# WebAssembly build

The runtime compiles to WebAssembly with Emscripten. The result is one ES
module, `morpheus.mjs`, that loads a side file `morpheus.wasm` and exports the
complete public C API: every function of `morpheus.h` and `compat.h`, plus
`malloc`/`free` and a version probe. The module is a library (no `main`), is
single-threaded, and carries no linguistic data. The JavaScript facade in
[`bindings/js/wasm/`](../bindings/js/wasm/README.md) sits on top of it.

This page records why the port is small, how it is built, and how it is
qualified.

## Why the runtime ports cleanly

- **The disk format is width-independent.** Stemlib records use explicit
  8/16/32-bit little-endian words decoded byte by byte; neither pointers nor
  `long` reach the files. `wasm32` is a little-endian ILP32 target and reads
  the same stemlibs as native LP64 builds.
- **The public structures are fixed-layout.** `morpheus_analysis` (852 bytes)
  and `morpheus_generation` (188 bytes) contain only `uint32_t` words,
  fixed-capacity `char` arrays and a `uint8_t` bit set, so their offsets are
  identical on `wasm32` and `x86-64`; the decoders of the JavaScript
  bindings apply unchanged.
- **I/O goes through `stdio`.** The runtime opens stemlib files with
  `fopen`/`fread`/`fseek` and the compatibility layer writes through
  `open_memstream`, all of which Emscripten's musl provides. No `mmap`, no
  sockets, no `fork`.
- **Thread-local state is harmless without threads.** The runtime context uses
  `_Thread_local`; in a single-threaded module that is ordinary static
  storage.

Two source sites needed attention for ILP32, where `long` is 32 bits:
`morphkeys.c` now casts the 32-bit stem-type word explicitly when storing it in
a `Morph_flags` (`long`), and `retrentry.c` refuses a pre-index offset above
`LONG_MAX` instead of narrowing it. Both are no-ops on LP64.

A third site hid a result difference rather than a build error. The stem
type tables name classes the runtime did not know (`pp_su`, the Latin fourth
principal part, and `nounstem`); `GetStemClass()` reports an unknown class as
all ones, and that value, widened into a 64-bit `long`, is positive and was
accepted with a stem type that has every bit set, while on `wasm32` it is
`-1` and the key was refused, dropping every Latin participle and supine
built on the fourth principal part (`amatus` had no analysis; 108 of 1,517
Latin headwords differed; issue #37). The runtime now knows both names and
refuses a stem-type table that names an unknown class, on every platform
alike. Since that fix, a differential of the Node.js binding against the
module over 3,000 Greek headwords and 1,517 Latin headwords plus participles
shows no difference in lemma, stem or ending; `public_fixtures` asserts the
Latin forms on both platforms.

## Build

Emscripten **4.0.15**, the version the project already pins for its internal
generation preparer, is the qualified toolchain. From an `emsdk_env.sh` shell:

```sh
emcmake cmake -S . -B build/wasm -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build/wasm --target morpheus_wasm
ls build/wasm/wasm/   # morpheus.mjs morpheus.wasm
```

Under Emscripten the `morpheus` target is a static archive that feeds the
module link, and the native install and export rules are skipped. The module
is produced by the `morpheus_wasm` target, enabled by `MORPHEUS_BUILD_WASM`
(default `ON` under Emscripten, refused elsewhere). Its link policy:

| Flag | Purpose |
| --- | --- |
| `-sMODULARIZE=1 -sEXPORT_ES6=1 -sEXPORT_NAME=createMorpheusModule` | ES module exporting an async factory |
| `-sENVIRONMENT=web,worker,node` | One build for browsers, workers and Node.js-compatible runtimes |
| `-sFORCE_FILESYSTEM=1 -lnodefs.js` | Virtual file system (MEMFS) plus host-directory mounts under Node.js |
| `-sALLOW_MEMORY_GROWTH=1 -sSTACK_SIZE=4194304` | Growable heap; a 4 MiB stack for the analyzer's automatic buffers |
| `-sWASM_BIGINT=1` | `uint64_t` option masks cross the boundary as `BigInt` |
| `-sEXIT_RUNTIME=0 --no-entry` | Library semantics, no `main` |
| `-sEXPORTED_FUNCTIONS=…` | The public API, `_malloc`, `_free`, `_morpheus_wasm_module_version` |
| `-sEXPORTED_RUNTIME_METHODS=FS,HEAPU8,UTF8ToString,stringToUTF8,lengthBytesUTF8,getValue,setValue` | What the facade needs; nothing else is reachable |

`cmake/stamp-wasm-module.cmake` prefixes the generated `morpheus.mjs` with its
SPDX expression (`AGPL-3.0-or-later AND MPL-2.0 AND MIT`) and the libmorpheus
release that produced it, and narrows Emscripten's Node.js detection to
runtimes that expose `import.meta.url`: edge runtimes with Node compatibility
(Cloudflare Workers) present a Node-like `process` but no module URL, and the
unpatched loader throws in `createRequire(undefined)` before a precompiled
module can be instantiated. The stamp refuses to run if the expected
detection line changes in a future Emscripten. `MORPHEUS_WASM_OUTPUT_DIRECTORY` (default
`build/wasm/wasm`) chooses where both files land. In the Release
configuration `morpheus.wasm` is about 163 KiB and `morpheus.mjs` about
70 KiB.

## Qualification: the native suite under Node.js

Configuring with `-DBUILD_TESTING=ON` compiles the C test programs with
Emscripten as well. `emcmake` registers Node.js as
`CMAKE_CROSSCOMPILING_EMULATOR`, so `ctest` runs each `.js` program under
Node.js without further changes. `cmake/EmscriptenTesting.cmake` applies the
test link policy: `-sNODERAWFS=1` reads stemlibs and fixtures straight from
the host file system, `-sEXIT_RUNTIME=1` propagates exit codes, and
`cmake/emscripten-test-env.js` copies the host environment into the module so
`getenv("MORPHLIB")` works. The CMake test scripts that launch compiled
programs themselves receive the emulator as `MORPHEUS_TEST_LAUNCHER`, which is
empty for native builds.

```sh
emcmake cmake -S . -B build/wasm -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DMORPHEUS_BUILD_CRUNCHER=OFF
cmake --build build/wasm
ctest --test-dir build/wasm --output-on-failure -j 4
```

With Emscripten 4.0.15 the suite passes **64 of 64** enabled tests, including
the public-API tests, the Greek and Latin fixtures, the stemlib binary
equivalence checks, the generation index builder and the generation service.
Compared with the native suite:

| Test | Under Emscripten | Reason |
| --- | --- | --- |
| `public_parallel_contexts` | disabled | Uses `pthread_create`; the module is single-threaded. Contexts stay independent, so concurrency means one module instance per worker. |
| `gener_service_isolation` | disabled | Same pthread dependency (the other three service modes run). |
| `public_symbols` | not generated | Inspects the shared object with `nm`; the module's export list is fixed by the linker instead. |
| `installed_package_consumer`, `installed_surface`, `installed_pkg_config` | not generated | Exercise the native install tree, which Emscripten builds do not produce. |

The facade's own tests (`bindings/js/wasm/test/`) load the module as an
application would, mount or write the Perseids stemlib, and check Latin and
Greek analysis, the compatibility text output, stemlib validation errors,
context independence and Greek and Latin generation from prepared indices.

The `WebAssembly` workflow (`.github/workflows/wasm.yml`) runs the three steps
above in the `emscripten/emsdk:4.0.15` container and uploads `morpheus.mjs`,
`morpheus.wasm` and their SHA-256 digests as a build artifact.

## Data at run time

The module validates the same required files as the native library when a
context is opened (`rule_files/*.table`, `steminds/{nomind,vbind}{,.lindex}`,
`endtables/indices/{nendind,vbendind}`, plus `rule_files/ppasslist.table` for
Greek) and then reads lazily, by stem class and analysis path,
`endtables/out/*.out`, `derivs/indices/derivind`, `stemsrc/vbs.cmp.ml`
(compound verbs) and `stemsrc/lemlist` (dictionary entries), plus
the index for generation, `gener.index` at the stemlib root for Greek and in
`Latin/` for Latin. A missing lazy file surfaces
as an internal error on the forms that need it. Generation fails with a
stemlib error when `stemsrc/vbs.cmp.ml` or `gener.index` is missing, but only
skips, and counts, the records whose ending table is. Applications therefore
ship the whole set. Measured on the Perseids stemlib, that is about 3 MiB for
Latin and 7 MiB for Greek. Under Node.js the facade mounts a host directory
(NODEFS) or places host bytes in MEMFS; in a browser it fetches the files
into MEMFS from a manifest of paths. In both MEMFS cases the facade hands
Emscripten the caller's arrays with `canOwn` rather than copying them (the
copy into the module's heap happens at each `read()` either way), and
creates each directory once per call: placing the 7 MiB Greek subset went
from about 20 ms to 7 ms on a fresh Node.js process, which is the cost a
serverless isolate pays at every cold start. The arrays become the module's
and must not be modified afterwards; the runtime only reads them. The distribution boundary is unchanged: neither the module nor the
facade package embeds a stemlib, and the [redistribution
policy](stemlib-redistribution.md) applies to any application that serves one.

<!-- Anchor of this section before 2026-11, linked from the README published
with @libmorpheus/wasm 0.1.3 and earlier. -->
<a id="performance-against-the-native-ffi-path"></a>

## Performance against the native binding

`bench/compare.mjs` measures the module next to the native binding on the
same corpus when `MORPHEUS_WASM_MODULE` is set; [benchmarks.md](benchmarks.md)
describes the execution models.

### Controlled host, 2026-11-09

The first comparison on the controlled host is retained at
[`bench/release-evidence/benchmark-0.4.5-wasm-comparison.json`](../bench/release-evidence/benchmark-0.4.5-wasm-comparison.json)
(SHA-256 `7a13105332a7a7f3141ed1ce187e5fcd5d45d561fd3298a0553dd9ae71167999`).
It was produced with `bench/release.sh` on the Apple Silicon host of the
release reports (12 cores, Apple Clang 2100.4.1.1, Node.js 26.13.0, binding
0.1.3) from `6017445d3c08ce9f8ed6755a990b08d69932f743`, whose native sources
are those of `v0.4.5`, with the published `wasm-v0.1.3` module
(`morpheus.wasm` SHA-256 `09a8841a…`), 20 iterations and 1, 2, 4 and 8
contexts. Throughput in operations per second:

| Workload | Engine | 1 | 2 | 4 | 8 |
| --- | --- | --- | --- | --- | --- |
| Analysis | `node` | 1533 | 2475 | 3676 | 3656 |
| Analysis | `wasm-memfs` | 2477 | 4181 | 6273 | 6977 |
| Analysis | `wasm-nodefs` | 2084 | 3511 | 5228 | 6019 |
| Maximal generation (`i(/hmi`) | native | 166 | 276 | 267 | 271 |
| Maximal generation | `wasm-memfs` | 162 | 311 | 576 | 1002 |
| Maximal generation | `wasm-nodefs` | 162 | 307 | 577 | 1042 |

Read with the limits of the next section:

- **Analysis.** MEMFS runs 1.6 to 1.9 times the native throughput at every
  width, NODEFS 1.4 to 1.65 times. At one context the native library itself
  is the slower one: `cruncher-persistent`, which makes no Node.js call,
  takes 630 µs per word against 404 µs for MEMFS, whereas the 2-vCPU Linux
  sandbox below showed native ahead. That is consistent with the I/O-bound
  lookup pattern described below, which MEMFS reduces to copies, on a host
  where system calls cost more; a profile of `cruncher` should confirm it
  before any change to the C runtime.
- **Generation.** At one context the two are at parity (6.0 against 6.2 ms
  for the maximal paradigm). The native rows then stay near 270 operations
  per second from two contexts on, while the pool keeps scaling.
- **Start-up.** 11 to 20 ms for a pool against 0.5 to 3.4 ms for native
  contexts; the cold rows remain slower (analysis 4.0–4.5 ms against 3.1 ms
  for a `cruncher` process; generation 21 and 28 ms against 14.7 and
  21.4 ms).
- **Memory.** MEMFS costs about 25 MiB per instance (206 MiB of RSS growth
  for eight analysis workers), NODEFS about 3.5 MiB, native contexts under
  7 MiB for eight. These are process-wide figures taken one model after
  another, hence orders of magnitude only.

### What that run could not decide

The harness at `6017445` measured the two models asymmetrically, in two
ways the next run corrects:

1. **The libuv thread pool.** Every asynchronous call of the Node.js
   binding runs on libuv's pool, four threads unless `UV_THREADPOOL_SIZE`
   says otherwise, so the eight-context native rows ran on four threads
   (3676 against 3656 operations per second). `bench/release.sh` now sizes
   the pool to the widest context count, the report records
   `runtime.uvThreadpoolSize`, and the release validator rejects native rows
   wider than the pool.
2. **Where results land.** The native binding decodes every result into
   JavaScript objects on the main thread, one call at a time across all
   contexts; the pool ran each worker's batch inside the worker and returned
   only a count. The maximal paradigm returns 2918 forms per call, and serial
   decoding on the main thread would explain the native ceiling near 270
   operations per second (3.7 ms per call). The pool now sends one request
   per operation and posts every result back to the main thread, as an
   application consuming them there would receive them; such reports record
   `wasmResultDelivery: "main-thread"`, and `--baseline` does not compare
   WebAssembly rows across deliveries.

### Second run, with the corrected harness

[`benchmark-0.4.5-wasm-comparison-2.json`](../bench/release-evidence/benchmark-0.4.5-wasm-comparison-2.json)
(SHA-256 `426c9e66a7e93a42ab2aec7a4215f6cf0fbac80f774507257127d2314f7e2c85`)
repeats the measurement from `8f99d0f7499e91d939285114094f4f79e0cf3f93`
(same native sources, binding 0.1.3, module `wasm-v0.1.3`), with a libuv
pool of eight threads and every WebAssembly result delivered to the main
thread. Throughput in operations per second:

| Workload | Engine | 1 | 2 | 4 | 8 |
| --- | --- | --- | --- | --- | --- |
| Analysis | `node` | 1532 | 2355 | 3544 | 3845 |
| Analysis | `wasm-memfs` | 2379 | 3840 | 5943 | 6777 |
| Maximal generation | native | 163 | 276 | 264 | 268 |
| Maximal generation | `wasm-memfs` | 107 | 207 | 381 | 522 |

Delivery to the main thread cost the pool 3 to 8 % in analysis and about
3 ms per maximal paradigm (9.3 against 6.2 ms at one context); eight libuv
threads added 5 % to the native rows. The native generation ceiling did not
move: it is the binding's main-thread decoding, about 3.7 ms per call of
2,918 forms, which applications pay as well. The analysis gap remained,
and profiling `cruncher` traced it to the runtime itself, which native
0.4.6 corrects ([release-0.4.6.md](release-0.4.6.md)).

### Third run: native 0.4.6 and module 0.1.4

[`benchmark-0.4.6-wasm-comparison.json`](../bench/release-evidence/benchmark-0.4.6-wasm-comparison.json)
(SHA-256 `e1d2841e7b8541fb05d3b2cc9cdb3b388be1332a58c769e842bd165a38d97e19`),
taken on 2026-11-10 from `52c636972a04c37fb48e9c451300d9fd9b3784c7` with
binding 0.1.4 on native 0.4.6 and the published `wasm-v0.1.4` module
(`morpheus.wasm` SHA-256 `6b8c1937…`), compares both models on the same
runtime sources, with the corrected harness:

| Workload | Engine | 1 | 2 | 4 | 8 |
| --- | --- | --- | --- | --- | --- |
| Analysis | `node` | 4395 | 7551 | 11871 | 13800 |
| Analysis | `wasm-memfs` | 3798 | 6693 | 10949 | 12770 |
| Analysis | `wasm-nodefs` | 3879 | 6262 | 10116 | 11423 |
| Maximal generation | native | 176 | 277 | 264 | 269 |
| Maximal generation | `wasm-memfs` | 110 | 204 | 380 | 536 |
| Maximal generation | `wasm-nodefs` | 111 | 208 | 381 | 508 |

Every result count is identical across engines and with the second run.

- **Analysis.** The native binding now leads at every width: MEMFS reaches
  86, 89, 92 and 93 % of its throughput, NODEFS 88, 83, 85 and 83 %. From
  the second run, native per-operation latency fell by 65 to 72 % and the
  module's by 37 to 50 %, the module having paid little of the
  thread-local cost removed in 0.4.6. At one context the binding adds
  about 20 µs to the runtime (228 against 208 µs for
  `cruncher-persistent`).
- **Generation.** Unchanged by 0.4.6, as expected. The binding is faster at
  one and two contexts (5.7 against 9.1 ms for the maximal paradigm at
  one); the pool is faster from four, where its decoding runs in parallel
  in the workers and only the structured clone reaches the main thread (536
  against 269 operations per second at eight).
- **Start-up and memory.** Unchanged: 12 to 24 ms per pool against under
  3.5 ms for native contexts; cold analysis 4.0–4.5 ms against 2.6 ms for a
  `cruncher` process, cold generation 22 and 29 ms against 16 and 22 ms;
  about 25 MiB of RSS growth per MEMFS instance (204 MiB for eight analysis
  workers) against 2 to 12 MiB for all the native contexts of a row.

### Outcome: the Node.js binding stays

The comparison was to decide whether the WebAssembly pool should replace
the Node.js binding. On the same runtime sources it does not: the binding
analyzes faster at every width, opens a context in a few milliseconds where
a pool needs 12 to 24, uses a fraction of the memory per context, and
decodes named values that the facade does not yet provide. The pool keeps one measured advantage, wide-parallel
generation of large paradigms, which comes from the binding decoding every
form on the main thread; that cost belongs to the binding and can be
reduced there (lighter or lazy decoding of generation records).

The two packages therefore keep distinct roles. `@libmorpheus/node` is the
choice for Node.js on its prebuilt platforms (Linux x86-64 and aarch64
glibc, macOS arm64). `@libmorpheus/wasm` is the choice wherever a native
addon cannot go: browsers, Deno, edge runtimes, and Node.js on platforms
without a prebuilt addon (Windows, macOS x86-64, musl).

### Earlier sandbox run (Deno harness)

The run below was taken with the Deno
harness retired after 0.4.5 (`ffi` is the Deno FFI binding; the Node.js
harness measures the Node-API binding as `node`, in the same process as the
worker pool). It is **indicative only**: a shared
2-vCPU Linux sandbox, the 24 Greek fixture words, native Release build with
GCC, Emscripten 4.0.15 at `-O2`, Deno 2.9.6, Alpheios stemlib with the
complete qualified `gener.index` (17.8 MiB runtime subset per MEMFS instance,
of which the index is 11.2 MiB). Two runs (20 and 50 iterations) are shown
because run-to-run noise on that host is around ±20 %.

| Engine | Contexts | Mean µs (run 1 / run 2) | Startup ms |
| --- | --- | --- | --- |
| `ffi` | 1 | 1316 / 1237 | 4 / 3 |
| `wasm-memfs` | 1 | 1166 / 939 | 130 / 118 |
| `wasm-nodefs` | 1 | 1081 / 1189 | 75 / 76 |
| `ffi` | 2 | 837 / 828 | 3 / 2 |
| `wasm-memfs` | 2 | 728 / 762 | 151 / 123 |
| `wasm-nodefs` | 2 | 972 / 867 | 133 / 140 |
| `cruncher-cold` | 0 | 6028 / 5280 | 6 / 5 |
| `wasm-memfs-cold` | 0 | 33181 / 37699 | 33 / 38 |
| `generation-small-warm` (`lo/gos`) | 1 | 689 / 624 | 2 / 2 |
| `wasm-memfs-generation-small-warm` | 1 | 148 / 114 | 77 / 111 |
| `generation-maximal-warm` (`i(/hmi`) | 1 | 27815 / 26887 | 3 / 2 |
| `wasm-memfs-generation-maximal-warm` | 1 | 26722 / 20400 | 97 / 108 |
| `generation-maximal-warm` | 2 | 32688 / 39327 | 3 / 2 |
| `wasm-memfs-generation-maximal-warm` | 2 | 13070 / 13158 | 157 / 158 |
| `generation-maximal-cold` | 0 | 53420 / 53062 | 53 / 53 |
| `wasm-memfs-generation-maximal-cold` | 0 | 76834 / 82104 | 77 / 82 |

What the numbers say, within that noise:

- **Warm analysis is at parity.** Per word, the module in a worker with MEMFS
  is as fast as the native library behind Deno's FFI, and it scales with a
  second worker the way a second native context does. The historical lookup
  pattern (`MorphFopen` → `fseek` → `fgets` loop → `fclose` per stem lookup)
  makes analysis I/O-bound rather than compute-bound: with MEMFS each of those
  calls is a copy inside the module, cheaper than a system call, which offsets
  the slower scalar code. NODEFS pays the system call *and* the JavaScript
  layer; it is slower and scales worse, as expected, and is not a deployment
  option.
- **Warm generation is at parity or better.** The FFI model dispatches each
  call to Deno's blocking pool; the module runs synchronously inside its
  worker. With two workers the maximal lemma generates in less than half the
  FFI time on this host.
- **Start-up is the cost.** Instantiating the module, placing 18 MiB of data
  and opening a context takes 30–40 ms cold against 5–6 ms for a `cruncher`
  process, and a worker pool adds 100–150 ms before its first answer. A
  server should keep instances alive; a browser pays it once per page.
- **The first analysis loads the indices.** A context reads the verb stem
  index (1.5 MiB for Greek), the two pre-index sidecars and the ending and
  derivation indices on its first analysis, and each ending table on the
  first word of its stem class; the ending-table cache holds 45 tables for
  139 Greek ones, so varied vocabulary keeps reloading a table every dozen
  words, at a few per cent of the per-word cost. Each index is read in one
  request (the loaders once asked for `BUFSIZ` at a time, about 3,500 reads
  through the JavaScript file system for the first Greek analysis; it is
  now about 80), so the first analysis costs about 6 ms with optimized code
  on a 2 vCPU host, against 10–15 ms before, and more while V8 still runs
  the module's baseline tier.
- **Memory is per instance.** Each worker is a V8 isolate plus its own MEMFS
  copy of the runtime subset; the process-wide peak RSS during the pool
  measurements was 350–500 MiB against about 60 MiB for the FFI model. The
  figure is order-dependent within a run (RSS does not shrink between
  models), so use `rss_growth` per measurement rather than `peak_rss` for
  attribution.

The controlled-host runs above took up the decisive comparison. The
per-context file cache this section anticipated is part of native 0.4.6,
together with the removal of the thread-local hot path that the first
controlled-host run exposed.

## Known limits and follow-ups

- Single-threaded by design. A `-pthread` build would require shared memory
  and cross-origin isolation in browsers; nothing in the runtime needs it.
- The facade returns the numeric codes of the C structures. The named decoding
  (part-of-speech, dialect and morph-flag names) exists in the Node.js binding,
  which decodes the same fixed layout since #48, and can be shared with the
  WebAssembly facade in a later change.
- Publication follows the `wasm-v<version>` track described in
  [releasing.md](releasing.md): `bindings/js/wasm/` is one package for npm
  and JSR, `wasm_package_metadata` guards its manifests, and
  `wasm-release.yml` publishes only a module that reproduces the qualified
  CI artifact byte for byte. The first publication still needs the registry
  side set up (JSR link, npm trusted publisher).
- The facade has been exercised under Node.js (binding tests, benchmark
  worker pool), Deno and the local
  Cloudflare Workers runtime (`wrangler dev`, see the
  [its page](https://libmorpheus.humanites.fr/wasm/cloudflare-workers)); a
  browser smoke test (fetching a stemlib manifest into MEMFS) and a hosted
  Workers deployment belong in the release qualification.
