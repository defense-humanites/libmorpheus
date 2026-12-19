<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# License inventory

This inventory records the conservative file-level boundary used by the current
repository. It does not change the license of any expression inherited from
Perseids or any data obtained from Alpheios.

## Independently written files: AGPL-3.0-or-later

The following groups were introduced after the imported Perseids baseline and
have no counterpart at the same path in either audited upstream tree:

- the normalized public ABI in `include/morpheus/morpheus.h` and `src/api/`;
- `test/scan-verses.tsv`, whose Greek verses have the weights of Hypotactic, by
  David Chamberlain (CC BY 4.0), as the file says; its Latin verses were scanned by
  hand, and nothing comes from Pedecerto (CC BY-NC-ND 4.0);
- the scansion engine in `src/scan/` (`prosody`, `meter` and `verse`), written
  anew against the public API; `src/scan/scando.c`, at the path of an inherited
  program, is MPL-2.0;
- the independently written JavaScript bindings and their local documentation
  under `bindings/js/`, except the explicitly MPL-marked generation preparer
  components;
- the CMake build, package metadata, benchmark tooling, and platform-release
  workflow identified by AGPL SPDX notices;
- the C and CMake tests introduced by the modernization work;
- the deterministic generation-index builder under `tools/`;
- the project changelog and the documents under `docs/`.

`CMakePresets.json` cannot contain comments, so its license is recorded in the
adjacent `CMakePresets.json.license` file.
The same sidecar convention applies to the machine-readable
`tools/stemlib-redistribution-policy.json` contract, to the lexical research
reference `tools/latin-final-present-reference.json`, and to the qualification
receipts under `docs/qualification/` (JSON aggregates of counts, categories
and SHA-256 fingerprints, each with an adjacent `.license` file).

The classification is based on the preserved Git history: the imported Perseids
baseline is commit `ab6898ffed335fc6169fa02c9940657a9b5a78e0`, and the
independently written support files first appear in later project commits.
Absence from an upstream path is not used on its own to relicense code that
reorganizes or translates historical implementation details.

## Inherited or derived files: MPL-2.0

The following remain MPL-2.0 even where the current path was created locally:

- all inherited implementation files and later modifications to them;
- internal headers that extract declarations or state from the inherited engine;
- the legacy-value bridge and compatibility formatter;
- the offline generation-source preparer and its internal derivation engine,
  whose continuation and morphology semantics are adapted from the inherited
  generator;
- the internal generation service under `src/gener/`, whose construction of
  historical `gk_word` values and generator ownership rules adapt the inherited
  engine;
- the internal generation normalizer under `src/bridge/`, which translates
  inherited generator records and preserves their historical distinctions;
- `tools/stemlib_constraints.py`, which is a byte-compatible translation of
  the inherited Greek nominal constraint script;
- inherited workflow, container, README, and repository configuration files;
- `test/fixture.json`, `test/alpheios-fixture.json`, `test/gener-fixture.tsv`,
  the generation-index and generation-source fixtures, and the pinned Alpheios
  data submodule;
- `tools/gener-corpus-manifest.tsv`, which records the ordered paths and
  checksums of derived corpus inputs;
- `tools/gener-corpus-exceptions.tsv`, which records qualified anomalies in
  those inherited inputs;
- `tools/gener-corpus-patches.tsv`, which records reviewed corrections of
  seven of those inputs' lines and so holds the corrected lines themselves;
- the stemlib binary and semantic exception manifests, which record inherited
  serialization differences and the remaining duplicate registry choice;
- `tools/gener-derivation-manifest.tsv` and the generation-derivation fixtures,
  which record and exercise inherited rule data and behavior.

The same MPL treatment applies to the data package's copies of the generation
corpus manifest and compiled preparer under `bindings/js/data/internal/`. The
compiled preparer also contains the permissively licensed Emscripten runtime;
its accompanying license text is included in the package.

The WebAssembly binding package (`bindings/js/wasm/`, published as
`@libmorpheus/wasm`) is the one package that ships the compiled runtime. Its
`dist/morpheus.mjs` and `dist/morpheus.wasm` combine the AGPL-3.0-or-later and
MPL-2.0 runtime sources with the Emscripten runtime support code and are
stamped `AGPL-3.0-or-later AND MPL-2.0 AND MIT`; the package carries the MPL
and Emscripten license texts under `LICENSES/` next to the AGPL `LICENSE`.
Like every other package, it contains no stem-library data.

The root `LICENSE` remains the default for every unmarked file. Explicit MPL
notices on boundary files prevent their accidental inclusion in the AGPL set.
The root `LICENSE-AGPL-3.0-or-later` mirrors the canonical text under
`LICENSES/` solely for repository-level discovery and does not alter that
default or any file classification.

## Project marks: all rights reserved

`docs/assets/libmorpheus-logo-clair.svg` and
`docs/assets/libmorpheus-logo-sombre.svg` combine a drawing of the poppy
capsule's stigmatic disc seen from above with the name set in Instrument Serif
(SIL Open Font License 1.1), converted to outlines.
They are recorded by adjacent `.license` sidecars under
`LicenseRef-libmorpheus-marks`, whose text is in
`LICENSES/LicenseRef-libmorpheus-marks.txt`, and are excluded from both code
licenses.
