---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Install and link"
description: "Install the C library from a release archive, link a program with CMake or pkg-config, and write a first complete program."
---

# Install and link

The C library is what every package calls: a shared library with a small interface, `<morpheus/morpheus.h>`, which hides the rest. This section is for the programs that call it directly, in C, in C++, or in a language that has no package yet, for which [Writing a binding](/c/writing-a-binding) goes further.

If you followed [Getting started](/guide/getting-started), you have the library and the data: go to [the program](#a-complete-program).

## Release archives

Each native release has an archive for three platforms, with its SHA-256 digest beside it:

| Platform | Archive |
| --- | --- |
| Linux x86-64, glibc | `libmorpheus-0.11.0-Linux-x86_64-glibc.tar.gz` |
| Linux aarch64, glibc | `libmorpheus-0.11.0-Linux-aarch64-glibc.tar.gz` |
| macOS arm64, from 11.0 | `libmorpheus-0.11.0-macOS-arm64.tar.gz` |

Take them from the [releases](https://github.com/defense-humanites/libmorpheus/releases/tag/v0.11.0), and extract one into `morpheus-native`, the directory that the examples use:

```sh
release=https://github.com/defense-humanites/libmorpheus/releases/download
archive=libmorpheus-0.11.0-Linux-x86_64-glibc.tar.gz
curl -LO "$release/v0.11.0/$archive" -LO "$release/v0.11.0/$archive.sha256"
sha256sum --check "$archive.sha256"
mkdir morpheus-native
tar -xzf "$archive" --strip-components=1 -C morpheus-native
```

On macOS, `shasum -a 256 --check` takes the place of `sha256sum --check`. The directory can be moved anywhere, and holds:

```text
include/morpheus/       morpheus.h, and compat.h
lib/                    the shared library, its CMake and pkg-config files
bin/cruncher            the historical program
bin/scando              scansion, verse by verse
share/doc/libmorpheus/  the licenses
```

For another platform, or to change the code, [build from source](/c/building).

## The data

The library has no data. This command writes a [stem library](/guide/stem-data) for Greek to `morpheus-data`. It needs Node.js, Bun, or [Deno](/packages/data); the `libmorpheus-data` command of the [Python package](/packages/python) does nearly the same, without the generation index, and with [fewer corrections](/guide/stem-data#corrections) in its version 0.8.0:

```sh
npx @libmorpheus/data --dataset alpheios --with-gener \
  --output ./morpheus-data
```

## A complete program

Save this program as `forms.c`, beside `morpheus-native` and `morpheus-data`. It analyzes the forms given on its command line, or ἄνθρωπος, and shows the errors:

```c
#include <morpheus/morpheus.h>
#include <stdio.h>
#include <string.h>

static int report(const char *what, morpheus_status status) {
  fprintf(stderr, "%s: %s\n", what, morpheus_status_message(status));
  return 1;
}

int main(int argc, char **argv) {
  if (morpheus_abi_version() != MORPHEUS_ABI_VERSION)
    return report("library", MORPHEUS_ABI_MISMATCH);

  const morpheus_config config = {
    .abi_version = MORPHEUS_ABI_VERSION,
    .struct_size = sizeof config,
    .stemlib_path = "morpheus-data",
    .language = MORPHEUS_LANGUAGE_GREEK,
  };
  morpheus_context *greek = NULL;
  morpheus_status status = morpheus_open(&config, &greek);
  if (status != MORPHEUS_OK) return report(config.stemlib_path, status);

  char *example[] = {"a)/nqrwpos"};
  char **forms = argc > 1 ? argv + 1 : example;
  int count = argc > 1 ? argc - 1 : 1, failures = 0;
  for (int i = 0; i < count; i++) {
    morpheus_result *result = NULL;
    status = morpheus_analyze(greek, (const uint8_t *)forms[i],
                              strlen(forms[i]), 0, &result);
    if (status != MORPHEUS_OK) {
      failures += report(forms[i], status);
      continue;
    }
    for (size_t j = 0; j < morpheus_result_count(result); j++) {
      morpheus_analysis a;
      if (morpheus_result_get(result, j, &a) == MORPHEUS_OK)
        printf("%s: %s (%s-%s)\n", forms[i], a.lemma, a.stem, a.ending);
    }
    morpheus_result_free(result);
  }
  morpheus_close(greek);
  return failures > 0;
}
// → a)/nqrwpos: a)/nqrwpos (a)nqrwp-os)
```

It opens the context with `morpheus_open()`, which takes a structure. `morpheus_open_path()`, as in Getting started, does the same from a path and its length: take either.

## With CMake

```cmake
cmake_minimum_required(VERSION 3.25)
project(forms C)

find_package(Morpheus 0.9 CONFIG REQUIRED)
add_executable(forms forms.c)
target_link_libraries(forms PRIVATE Morpheus::morpheus)
```

```sh
cmake -B build -DCMAKE_PREFIX_PATH="$PWD/morpheus-native"
cmake --build build
./build/forms
```

## With pkg-config

```sh
export PKG_CONFIG_PATH="$PWD/morpheus-native/lib/pkgconfig"
cc forms.c -o forms $(pkg-config --cflags --libs libmorpheus) \
  -Wl,-rpath,"$PWD/morpheus-native/lib"
./forms 'lu/w' 'e)/lusa'
```

`-rpath` tells the program where the library is when it runs. Without it, the system must find it, through `LD_LIBRARY_PATH` on Linux or an installation in a standard directory.

## Where the program finds its data

The path of the stem library, `morpheus-data` here, is relative to the directory from which the program is run, and not to that of the program: from elsewhere, `morpheus_open()` gives `MORPHEUS_STEMLIB_ERROR`, “stemlib is unavailable or incomplete”. An application gives an absolute path, from its configuration. The library resolves the path once, as it opens: a program can change its directory afterwards.

## Going on

The next pages explain what the program relies on: [who frees what](/c/memory-and-ownership), and [the records](/c/records-and-abi). The [C API](/c/api) has every function. From C++, include the same header: its functions have C linkage.
