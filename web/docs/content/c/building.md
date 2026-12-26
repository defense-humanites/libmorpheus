---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Building from source"
description: "Build, test, and install the library from its sources, prepare the generation data from a checkout, and the options of the build."
---

# Building from source

Build from the sources for a platform without an archive, such as Alpine Linux, or to change the code. An application that only analyzes needs none of this.

## Requirements

CMake 3.25 or later, Ninja, and a C17 compiler. The analyzer needs nothing else.

## Build and test

The Alpheios stem library is a submodule, which the tests use: clone with it.

```sh
git clone --recurse-submodules \
  https://github.com/defense-humanites/libmorpheus.git
cd libmorpheus
cmake --preset dev
cmake --build --preset dev
ctest --preset dev
```

This writes `build/dev/libmorpheus.so`, or `libmorpheus.dylib` on macOS, and `build/dev/cruncher`.

| Preset | For |
| --- | --- |
| `dev` | Development, with the tests. |
| `release` | An optimized library. Add `-DBUILD_TESTING=ON` for its tests. |
| `sanitizers` | The tests under the address and undefined behavior sanitizers. |
| `thread-sanitizer` | The tests under the thread sanitizer. |

## Install

```sh
cmake --preset release
cmake --build --preset release
cmake --install build/release --prefix /chosen/prefix
```

The installation is what a release archive holds: [Install and link](/c/install-and-link) goes on from there. It has no data.

## The data of a checkout

A recursive checkout has both stem libraries, which a context can open as they are: `stemlib/`, the one of Perseids, and `vendor/alpheios-morpheus/dist/stemlib`, the one of Alpheios. To add the generation index to the latter, in a new directory:

```sh
sh tools/prepare-runtime-data.sh "$PWD/morpheus-data"
```

::: warning Without the corrections
These are the data of the publishers, with or without the index, but for a few corrections in four Latin source files. They serve to develop and to test the library. An application takes those that the [data tool](/packages/data) writes, with their [corrections](/guide/stem-data#corrections): without them, Ἀπόλλων is read only under ἀπολάω, and ἐξέδειρε under `e)k-de/rw`.
:::

## Build the other parts

- **The Node.js addon**: configure with `-DMORPHEUS_BUILD_NODE_BINDING=ON`, and build `libmorpheus_node`. `MORPHEUS_NODE_ADDON` gives the package the path of the result.
- **The WebAssembly module**: configure with `emcmake cmake`, from Emscripten 4.0.15, and build `morpheus_wasm`.
- **The stem libraries** can be made again from their sources, for those who work on the data.

[The build guide](https://github.com/defense-humanites/libmorpheus/blob/main/docs/building.md) of the repository covers these in full, with the container image and the suites of tests.
