---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Platforms"
description: "The systems, processors, and versions on which the native library and each package run, and what to do elsewhere."
---

# Platforms

The native library is published for three platforms, on which the Python and Node.js packages run. WebAssembly covers the others, in JavaScript.

| | C | Python | Node.js | WebAssembly |
| --- | :---: | :---: | :---: | :---: |
| Linux x86-64, glibc | yes | yes | yes | yes |
| Linux aarch64, glibc | yes | yes | yes | yes |
| macOS on Apple Silicon, from 11.0 | yes | yes | yes | yes |
| macOS on Intel | – | – | – | yes |
| Alpine and other musl systems | from source | with a library built from source | – | yes |
| Windows | – | [to be tried](#windows), in WSL | [to be tried](#windows), in WSL | yes |
| Browsers, edge runtimes | – | – | – | yes |

A dash means that nothing is published or tested.

| Package | Runs with |
| --- | --- |
| `libmorpheus` on PyPI | Python 3.11 and later. Tested with 3.11, 3.14, and 3.15. |
| `@libmorpheus/node` | Node.js 20 and later |
| `@libmorpheus/wasm` | Node.js 20 and later, Deno, Bun, and browsers |
| `@libmorpheus/data` | Node.js 20 and later, Deno 2, and Bun |

On Alpine, the library is built and tested at each release, but not published. [Building from source](/c/building) applies there. The commands that acquire the library refuse a platform for which there is none, rather than install one that would not load.

The files compiled for Linux x86-64 need the GNU C library (glibc): 2.14 or later for the shared library, and 2.34 or later for the addon of the Node.js package and for `cruncher`, so that Debian 12, Ubuntu 22.04, and later systems run everything.

## Windows

There is no native library for Windows. The one for Linux should work in the [Windows Subsystem for Linux](https://learn.microsoft.com/windows/wsl/) (WSL 2), with a recent distribution such as Ubuntu 22.04 or later, and the Python and Node.js packages with it. **No one has reported trying it yet.** If you have Windows, [this call](https://github.com/defense-humanites/libmorpheus/issues/131) gives a test of ten minutes, and a report that it fails is as useful as one that it works. Until then, the WebAssembly package is the one that is known to run on Windows, in Node.js and in browsers.

## The processor

The engine needs a little-endian processor, of 64 bits for the native library. [The platform notes](https://github.com/defense-humanites/libmorpheus/blob/main/docs/portability.md) of the repository say how each is tested.
