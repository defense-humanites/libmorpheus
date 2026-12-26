<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# Morpheus stem libraries

The documentation site tells [which dataset to take, and how to acquire
it](https://libmorpheus.humanites.fr/guide/stem-data). This short inventory identifies
the main stem libraries currently available online and where `libmorpheus` makes them
available locally. It records dataset scope, not compatibility or linguistic quality. The
[production audit](stemlib-production-audit.md) traces their inputs, generated
outputs, existing build chain and reproducibility blockers.

| Source | Languages | Location in this repository | Notes |
| --- | --- | --- | --- |
| [PerseusDL/morpheus](https://github.com/PerseusDL/morpheus) | Ancient Greek, Latin, Italian | Not vendored | Historical upstream dataset; consult the origin repository directly. |
| [alpheios-project/morpheus](https://github.com/alpheios-project/morpheus) | Ancient Greek | [`vendor/alpheios-morpheus`](https://github.com/defense-humanites/libmorpheus/tree/main/vendor/alpheios-morpheus) | Pinned submodule used as the Greek-only reference dataset and by the default container images. |
| [perseids-tools/morpheus](https://github.com/perseids-tools/morpheus) | Ancient Greek, Latin | [`stemlib/`](https://github.com/defense-humanites/libmorpheus/tree/main/stemlib) | Bundled baseline used by the Greek and Latin legacy fixture suite. |

The [runtime-data guide](runtime-data.md) gives the pinned revisions, and the
preparation of the generation index.
