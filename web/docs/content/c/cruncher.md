---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "cruncher and the compatibility API"
description: "The historical program of Morpheus, kept as a client of the library, its options, and the functions that give its text output."
---

# cruncher and the compatibility API

`cruncher` was the program of Morpheus, which read forms and printed their analyses. It is kept for the scripts that use it, and for comparison with other versions of Morpheus. A new program should use the structured results.

## cruncher

It reads one form on each line of its standard input. The environment variable `MORPHLIB` gives the stem library:

```sh
export LD_LIBRARY_PATH="$PWD/morpheus-native/lib"
export MORPHLIB="$PWD/morpheus-data"
echo 'a)/nqrwpos' | morpheus-native/bin/cruncher -S
```

```text
a)/nqrwpos
<NL>N a)/nqrwpos  masc nom sg			os_ou</NL>
```

The forms without analysis, and the counts, go to the standard error. In a release archive for Linux, the program does not find the library beside it by itself, hence `LD_LIBRARY_PATH`.

| Option | Effect |
| --- | --- |
| `-L` | Latin |
| `-S` | Does not require the capitalization given |
| `-n` | Ignores the accents |
| `-V` | Verbs only |
| `-l` | Lemmas only |
| `-d` | Database format, with a line for each part of the form |
| `-e` | Traits as numeric indices |
| `-k` | Keeps the Beta Code |

## The compatibility API

`<morpheus/compat.h>` gives the same text from a program. The flags keep the values that `cruncher` gave them.

```c
#include <morpheus/compat.h>
#include <stdio.h>

int main(void) {
  morpheus_context *greek = NULL;
  morpheus_compat_output *output = NULL;
  if (morpheus_open_path(MORPHEUS_ABI_VERSION,
                         (const uint8_t *)"morpheus-data", 13,
                         MORPHEUS_LANGUAGE_GREEK, &greek) == MORPHEUS_OK &&
      morpheus_compat_analyze(greek, (const uint8_t *)"lu/omen", 7,
                              MORPHEUS_COMPAT_PERSEUS_FORMAT, &output)
        == MORPHEUS_OK)
    printf("%zu analyses, %zu lemma\n",
           morpheus_compat_output_analysis_count(output),
           morpheus_compat_output_lemma_count(output));
  morpheus_compat_output_free(output);
  morpheus_close(greek);
  return 0;
}
// → 4 analyses, 1 lemma
```

In WebAssembly, `analyzeCompat()` gives it, with the flags of `MorpheusCompatFlag`:

```js [wasm]
const output = greek.analyzeCompat("e)/lusa");
console.log(output.text.trim());
console.log(output.analysisCount);
// → e)/lusa
// → <NL>V e)/lu_sa,lu/w  aor ind act 1st sg			aor1,reg_conj</NL>
// → 1
```

The compatibility API writes the messages of the engine on the standard error, as `cruncher` did. The header is under the MPL-2.0, as the engine is.

## Coming from another Morpheus

The output of `cruncher` is that of the Perseids version, from which the library comes, but for the defects corrected since. To replace a process that runs `cruncher`, call the library: the analyses are the same, and nothing is left to parse. The text has two things that the records do not: the class of the stem (`aor1`, `reg_conj`) and that of the endings (`os_ou`).
