<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# WebAssembly binding 0.5.0 release decision

Version 0.5.0 of the WebAssembly binding compiles libmorpheus 0.8.0, C ABI 2,
with Emscripten 4.0.15. It supersedes 0.4.0 for the corrected analyses of
0.8.0. This document records the intended contract and, in its last section,
the publication.

## Why a new version

The module shares the runtime of native 0.8.0
([release-0.8.0.md](release-0.8.0.md)), whose corrections reach WebAssembly
users unchanged. Those that matter most here:

- a word followed by a question mark, or a Greek one after a quotation mark
  or a bracket, has its analyses;
- a Greek form has the late and poetic marks of each dialect apart;
- Latin inscription capitals such as EVACVATVR are read;
- `quick` leaves out the verbs without augment too;
- `generate()` throws when a data file cannot be read, instead of returning a
  part of the paradigm.

Two corrections of 0.8.0 change nothing here: the module already read letters
in the same way in every locale, and it has a file system of its own.

The facade does not change. The minor version follows the project's rule
within 0.x: results change for callers that give no option.

## Contracts

Distribution and licensing contracts are unchanged from
[0.4.0](release-wasm-0.4.0.md): one npm and JSR package, the Emscripten
loader and module built in the pinned `emsdk` container and reproduced byte
for byte by the publication workflow, the facade, its types, and no
linguistic data. Generation returns the same records as 0.4.0, over the same
index: the one that `@libmorpheus/data` 0.3.0 and 0.3.1 prepare, or the new
one of 0.4.0.

## Qualification and publication

As for 0.4.0, with these steps:

1. Tagged Linux CI and the WebAssembly qualification pass on the exact commit.
2. The workflow rebuilds the module in the pinned container, and the rebuild
   must reproduce the qualified one.
3. It tests the facade from an `npm pack` tarball.
4. It publishes to npm through OIDC with provenance, and to JSR.
5. It creates a pre-release with `morpheus.mjs`, `morpheus.wasm` and
   `SHA256SUMS`, from `docs/release-notes/wasm-v0.5.0.md`.

The `v0.8.0` tag must exist first, on the same commit or on an ancestor with
an unchanged runtime.

## Publication record

- Tag: `wasm-v0.5.0`, created by the maintainer on 2026-12-19 on
  `bf76e2fa193591975d6e0d9d61b000078168a0e4`, the commit of
  [`v0.8.0`](release-0.8.0.md), once it was published.
- Tagged qualification: [Linux CI](https://github.com/defense-humanites/libmorpheus/actions/runs/50544158200)
  and [WebAssembly](https://github.com/defense-humanites/libmorpheus/actions/runs/50544158143),
  both passed at their first attempt.
- Publication workflow: [passed at the first attempt](https://github.com/defense-humanites/libmorpheus/actions/runs/50544158275).
  - The rebuilt module reproduced the qualified artifact byte for byte.
  - npm accepted the version: `latest` is now `0.5.0`, with tarball
    integrity
    `sha512-mfi7d8OpIQfexpExOLDPBlbedZlf9WboHVwgP7twduHMqPvnPM4KpJYvQr1Bsko3DHlO7VMgxiai2GFA2KeYOw==`.
  - JSR accepted the version.
  - The [`wasm-v0.5.0` pre-release](https://github.com/defense-humanites/libmorpheus/releases/tag/wasm-v0.5.0)
    carries the module files.
- Module digests (`SHA256SUMS`):
  `f8b3fa3f59b02f56326cbe7a63c83f1a8a6172381392162635c14de5aeed286e`
  (`morpheus.mjs`),
  `802ac0e3229030c212207107341e6d149bf5664484fbfbaabacbb2a7bfc5dd75`
  (`morpheus.wasm`). The npm package holds the same two files.
- npm check: `@libmorpheus/wasm@0.5.0` installed from npm reports
  WebAssembly 0.5.0 and native 0.8.0. Over the corrected data of both languages:
  - `lo/gos?`, `nostra?` and `"*)axilleu/s` have their analyses;
  - Ἀπόλλων, *obsidis*, *itur* and *entis* are read, and ἐξέδειρε is `e)kde/rw`;
  - EVACVATVR gives *evacuo*, and NOSSETQVE *nosco*;
  - λίθου gives only λίθος with `quick`.

  Over the index `8ba328ca…`, δίδωμι generates 3,317 records, and καταβάλλω
  5,825, as native 0.8.0 does.
- JSR end-to-end check: to be done by the maintainer, from
  `@libmorpheus/wasm@0.5.0` as JSR serves it, and recorded here.
