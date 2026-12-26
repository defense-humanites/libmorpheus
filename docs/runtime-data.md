<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Acquiring runtime data

The native archives and the binding packages intentionally contain no
linguistic data. The documentation site presents [the two datasets and the command
that acquires them](https://libmorpheus.humanites.fr/guide/stem-data), and [what this
command checks](https://libmorpheus.humanites.fr/packages/data). This page records the
revisions that it takes, and how the generation index is prepared.

## Pinned revisions

| Dataset | Repository | Revision | In a recursive checkout |
| --- | --- | --- | --- |
| `alpheios` | [alpheios-project/morpheus](https://github.com/alpheios-project/morpheus) | `4632415fe93c85e9fdca47a0c5a13f31385f0023` | `vendor/alpheios-morpheus/dist/stemlib` |
| `perseids` | [perseids-tools/morpheus](https://github.com/perseids-tools/morpheus) | `ab6898ffed335fc6169fa02c9940657a9b5a78e0` | `stemlib/` |

The commands correct a few errors of the data before they write them, and the
receipt names the [corrections](analysis-data-corrections.md). A checkout does not have
them: the submodule has the data of Alpheios as they were published, and `stemlib/` those
of the Perseids revision, but for four Latin source files corrected since, which the
library does not read.

The native installer of the Node.js and Python bindings accepts only the archives
whose SHA-256 the binding package carries, and extracts only safe archive entries.
Bindings up to 0.7.0 compared the archive with the `.sha256` file published beside it,
which whoever replaced one could replace too. Its receipt, `MORPHEUS-NATIVE.json`,
records both the binding version and the installed native version.

From `@libmorpheus/data` 0.7.0, the Greek data of `alpheios` need native 0.11.0. An earlier engine gives the
flags `apocope`, `dissimilation`, and `unaspirated-preverb` of 57 entries to the other readings of
the same word too ([`lost-labels`](analysis-data-corrections.md#lost-labels)).

## Prepare Greek generation data

```sh
npx @libmorpheus/data --dataset alpheios --with-gener --output ./morpheus-greek-data
```

This route needs no C toolchain. It downloads the pinned Alpheios data directly
for the output and the pinned Perseids data as in-memory support for historical
derivation rules. The bundled internal WebAssembly preparer expands the source
corpus; an internal JavaScript builder emits the index. Both intermediate and
final digests must match the native reference before the command succeeds. It
refuses an existing output directory rather than overwriting data.

Native developers can produce the same bytes from a recursive checkout with CMake,
Ninja, and a C compiler:

```sh
sh tools/prepare-runtime-data.sh "$PWD/morpheus-greek-data"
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
6fa62f92d39c96eae98e80e1470f42984250133800bb8309bc1ed342177fb342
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
prepared directory.

The machine-checked [stemlib redistribution gate](stemlib-redistribution.md)
records the exact datasets and notices used by this project. Its current
`review-required` state prevents these internal archives from becoming release,
package, container, or retained CI payloads without a separate decision.

See the [stem-library inventory](stem-libraries.md) for upstream repositories
and the language coverage of the three principal datasets.
