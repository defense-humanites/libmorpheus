---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Licensing"
description: "The licenses of the code, AGPL-3.0 and MPL-2.0, what they cover, and why the stem data are separate, with what to check before you redistribute them."
---

# Licensing

The code has two licenses, according to its origin, and the stem data have terms of their own. This page is a summary, not legal advice: the texts and the notices of the repository prevail.

## The code

| Part | License |
| --- | --- |
| The engine inherited from Morpheus, what translates its representations, `compat.h`, and `cruncher` | [MPL-2.0](https://github.com/defense-humanites/libmorpheus/blob/main/LICENSES/MPL-2.0.txt) |
| The public interface, `morpheus.h`, the Python, Node.js, and WebAssembly packages, and the data tool | [AGPL-3.0-or-later](https://github.com/defense-humanites/libmorpheus/blob/main/LICENSES/AGPL-3.0-or-later.txt) |

Each file names its own in its first lines, as an SPDX identifier. The WebAssembly module combines both, with the runtime of Emscripten, under the MIT license. The data tool also contains a module compiled from the engine, under the MPL-2.0, which prepares the generation index.

The AGPL is a copyleft license, which also covers use over a network: read it before you put the library in an application whose sources you do not publish. [The licensing guide](https://github.com/defense-humanites/libmorpheus/blob/main/docs/licensing.md) gives the exact boundary between the two.

## The stem data

No package contains a stem library, because the right to redistribute them is not established. They derive from dictionaries, from Perseus, and from the work of several projects since, whose notices disagree or are silent on the data:

- the Alpheios repository reproduces a CC BY-SA notice, without itself assigning a license to Morpheus, and has an older MPL-1.1 notice about the source code;
- the Perseids repository has the MPL-2.0, without a notice on the data.

To acquire a dataset for yourself, from its publisher, raises no such question. **Before you redistribute one**, on a web page, in a container image, or in an application, look at these notices, keep the license and the receipt that the tool writes beside the data, and ask the projects when in doubt. [The review of the repository](https://github.com/defense-humanites/libmorpheus/blob/main/docs/stemlib-redistribution.md) gathers what is known.

## The name and the logo

The libmorpheus logo and its symbol are not under these licenses. They may be reproduced, unmodified, to refer to the project.

## This site

The site is under the AGPL-3.0-or-later. Its typefaces, Inter, Instrument Serif, Noto Serif, and Noto Sans Mono, are under the [SIL Open Font License 1.1](https://openfontlicense.org/).
