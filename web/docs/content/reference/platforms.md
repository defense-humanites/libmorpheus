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
| Windows | [in WSL 2](#windows) | [in WSL 2](#windows) | [in WSL 2](#windows) | yes |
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

::: warning Linux x86-64: a processor with AVX2
The library published for Linux x86-64, up to 0.9.0, stops with an “Illegal instruction” on a processor without AVX2: those of Intel before 2013, some later Pentium and Celeron, and some virtual machines. `grep -c avx2 /proc/cpuinfo` prints 0 there. [Build it from source](/c/building) on the machine, or take the WebAssembly package, until [the next release](https://github.com/defense-humanites/libmorpheus/issues/242).
:::

## Windows

There is no native library for Windows. The one for Linux works in the [Windows Subsystem for Linux](https://learn.microsoft.com/windows/wsl/) (WSL 2), and the Python and Node.js packages with it. Follow [Getting started](/guide/getting-started) in a Linux terminal, with two precautions:

- **Take Ubuntu 24.04** or later. Ubuntu 22.04 has Python 3.10, and the Python package requires 3.11.
- **Keep the data on the side of Linux**, in your home directory. Under `/mnt/c`, where WSL shows the files of Windows, the same steps took five times longer.

The packages are tested there on Windows Server 2025, x86-64. [Say how it went](https://github.com/defense-humanites/libmorpheus/issues/131) if you use Windows 11 or an ARM computer.

Without WSL, the WebAssembly package runs on Windows, in Node.js and in browsers.

## The processor

The engine needs a little-endian processor, of 64 bits for the native library. [The platform notes](https://github.com/defense-humanites/libmorpheus/blob/main/docs/portability.md) of the repository say how each is tested.
