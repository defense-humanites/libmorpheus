<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Acquiring runtime data

The native archives and the binding packages intentionally contain no
linguistic data. Applications select a compiled stem library at runtime;
experimental Greek generation additionally requires a validated `gener.index`
at that stemlib's root.

The native runtime is likewise separate from the binding packages. Binding and
runtime versions are independent; each binding declares the exact native
release and ABI its acquisition commands install. Package installation runs no
script, so the Node.js and Python bindings provide an explicit combined setup
command that installs the declared GitHub Release archive and the selected data
without a native toolchain:

```sh
npx libmorpheus-setup --dataset perseids     # Node.js binding
libmorpheus-setup --dataset perseids         # Python binding
```

Use `--dataset alpheios` for the Greek-only reference dataset. For experimental
generation, the Node.js command also takes `--with-gener`, with either dataset
from 0.8.0, and the Python one installs a prepared index with `--gener-index`.
The commands verify the release
and dataset, write both receipts, and remove the new native directory if data
acquisition fails. The two outputs must be absent and non-overlapping. Separate
`libmorpheus-native` and `libmorpheus-data` commands remain available for
independent acquisition.

The native installer accepts only the archives whose SHA-256 the binding package
carries, and extracts only safe archive entries. Bindings up to 0.7.0 compared the
archive with the `.sha256` file published beside it, which whoever replaced one
could replace too. Its receipt records both the binding version and the
installed native version, and names the shared library to load. It supports
Linux x86-64 glibc, Linux aarch64 glibc, and macOS arm64.

Deployments that need the data without any native binding — the WebAssembly
binding under Node.js, Deno or Bun, browsers, Cloudflare Workers — use the
standalone acquisition package, which contains no data itself:

```sh
npx @libmorpheus/data --dataset perseids --subset runtime --manifest --output ./stemlib
```

`--subset runtime` writes only the files the runtime reads (not `stemsrc/lemlist`,
the list of the Greek headwords, which data 0.5.0 still included), and `--manifest` adds a
`stemlib-manifest.json` with every file's path, size and SHA-256, and the names
of the corrections applied, for
`fetchStemlib()`, bundlers and `writeStemlib()` callers. The command is the
Node.js binding's `libmorpheus-data`, published on its own with those two
additions; `bindings/js/data/README.md` documents it. The Python package
provides the same command with the same options, pins, receipts and runtime
subset (`libmorpheus-data`, `python -m libmorpheus.data`, `acquire_data()`),
except that it installs a prepared `gener.index` through `--gener-index`
after checking its digest instead of preparing one; `bindings/python/README.md`
documents it.

## Choose a dataset

| Use                     | Dataset path in a recursive `libmorpheus` checkout | Languages               | `gener.index`                    |
| ----------------------- | -------------------------------------------------- | ----------------------- | -------------------------------- |
| Analysis                | `stemlib/`                                         | Ancient Greek and Latin | Not required                     |
| Reference analysis      | `vendor/alpheios-morpheus/dist/stemlib`            | Ancient Greek           | Not required                     |
| Experimental generation | Prepared directories described below               | Ancient Greek and Latin | Included after local preparation |

Either dataset can be acquired without Git or a C toolchain. For Greek and
Latin analysis:

```sh
npx @libmorpheus/data --dataset perseids --output ./morpheus-data
```

Use `--dataset alpheios` for the Greek-only reference dataset. The command
downloads a pinned archive directly from the original GitHub repository, checks
the complete selected tree and license, and refuses an existing output
directory. Pass the resulting absolute `morpheus-data` path to the context.

A few errors of the data are corrected before they are written, and the
receipt names the [corrections](analysis-data-corrections.md). `--no-corrections`
writes the data exactly as published, as they are in the submodule.

A recursive checkout of the matching release remains useful for native
development and for the current generation-index preparation workflow:

```sh
git clone --depth 1 --branch v0.6.0 --recurse-submodules \
  --shallow-submodules \
  https://github.com/defense-humanites/libmorpheus.git libmorpheus-data
```

## Prepare Greek generation data

The data package can add `--with-gener` to the Alpheios acquisition command:

```sh
npx @libmorpheus/data --dataset alpheios --with-gener --output ./morpheus-greek-data
```

This route needs no C toolchain. It downloads the pinned Alpheios data directly
for the output and the pinned Perseids data as in-memory support for historical
derivation rules. The bundled internal WebAssembly preparer expands the source
corpus; an internal JavaScript builder emits the index. Both intermediate and
final digests must match the native reference before the command succeeds. It
refuses an existing output directory rather than overwriting data.

Native developers can produce the same bytes from a recursive release checkout
with CMake, Ninja, and a C compiler:

```sh
sh libmorpheus-data/tools/prepare-runtime-data.sh "$PWD/morpheus-greek-data"
```

This route copies the data of the submodule, without the corrections. Use the
resulting absolute `morpheus-greek-data` path for both analysis and
experimental generation. The expected SHA-256 of its `gener.index` from this
source tree, which adds the default principal parts of
[gener-derivations.md](gener-derivations.md#default-principal-parts) and keeps
the [compound-only stems](gener-derivations.md#compound-only-records) apart,
is:

```text
daaeecf5eddb7dd09812db54d0e740c1ddd639ebed75fa8a8f72e2933edca18d
```

`@libmorpheus/data` 0.6.0 is the first to prepare it. Native 0.9.0 to 0.10.0, and
`@libmorpheus/data` 0.5.0, prepare
`b3e0f8130a0e9a11c46039417a312e9cb4f56a2a4fe612995d57f908a03b7f23`, without the
latest [data patches](gener-data-patches.md#current-patches). Native 0.8.0 and
`@libmorpheus/data` 0.4.0 prepare
`25ec6c82622f9ae36bd73f308068102b7f9a98a9e7693b558872db1578f49f05`,
where the compounds of ἵημι lack the stems that they alone have. Native
releases 0.6.0 and 0.7.0, and `@libmorpheus/data` 0.3.0 and 0.3.1,
prepare `8ba328ca8429c657aeb53a47a92045ac4bd64cdeab726af01e8afbcfd67d8fc2`,
without the five
[corrected records](gener-data-patches.md#current-patches). Native 0.5.0
and `@libmorpheus/data` 0.2.0 prepare
`a2f9767708a488fb6e5e6672a8bf4d1701ca259bab1fb733a12299e2bd2aa331`, which
drops the compound-only stems. Native releases up to 0.4.6 and
`@libmorpheus/data` 0.1.0 prepare the historical index,
`5aa76d8c86c54af5121a3cce506ecaa57d14c6667ac0f091efd164ddfa9822d6`.

## Prepare Latin generation data

With the Perseids dataset, `--with-gener` prepares the Latin index, from the same
download:

```sh
npx @libmorpheus/data --dataset perseids --languages lat --with-gener \
  --output ./morpheus-latin-data
```

It writes `Latin/gener.index`, whose SHA-256 is:

```text
d3c6a63f932c2a508e1f159f73b3e0f3fb9b95f2b8c04debc5af6c901714b4ec
```

`morpheus-latin-data` serves both analysis and experimental generation. Native
releases before 0.9.0 do not read this index. The Python command installs it with
`--gener-index`, with the same dataset. See
[Latin generation](gener-latin.md).

The native preparer and index builder remain internal build-time programs. The
data package exposes only the acquisition operation; its WebAssembly preparer
and JavaScript index builder remain internal modules, not part of the C API.

## Distribution boundary

The prepared directory contains Alpheios linguistic data and an index derived
from it. `libmorpheus` does not place either one in native archives, binding
packages, or downloadable release assets. Review the
[provenance and licensing evidence](provenance.md) before redistributing a
prepared directory. The local preparation workflow does not change the MPL/AGPL
code boundary described in the [licensing guide](licensing.md).

The machine-checked [stemlib redistribution gate](stemlib-redistribution.md)
records the exact datasets and notices used by this project. Its current
`review-required` state prevents these internal archives from becoming release,
package, container, or retained CI payloads without a separate decision.

See the [stem-library inventory](stem-libraries.md) for upstream repositories
and the language coverage of the three principal datasets.
