---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "cruncher and the compatibility API"
description: "The historical program of Morpheus, kept as a client of the library, its options, and the functions that give its text output."
---

# cruncher and the compatibility API

`cruncher` was the program of Morpheus, which read forms and printed their analyses. It is kept for the scripts that use it, and for comparison with other versions of Morpheus. A new program should use the structured results.

::: warning Deprecated since 0.11.0
`cruncher`, `<morpheus/compat.h>`, and `analyzeCompat()` in WebAssembly stay in all the versions of ABI 2. They will not be in ABI 3, which has no date. [Coming from another Morpheus](#coming-from-another-morpheus) tells how to replace them.
:::

## cruncher

It reads one form on each line of its standard input. The environment variable `MORPHLIB` gives the stem library:

```sh
export MORPHLIB="$PWD/morpheus-data"
echo 'a)/nqrwpos' | morpheus-native/bin/cruncher -S
```

```text
a)/nqrwpos
<NL>N a)/nqrwpos  masc nom sg			os_ou</NL>
```

The forms without analysis, and the counts, go to the standard error.

| Option | Effect |
| --- | --- |
| `-L`, `-I` | Latin, Italian |
| `-S` | Does not require the capitalization given |
| `-n` | Ignores the accents |
| `-V` | Verbs only |
| `-l` | Lemmas only |
| `-d` | Database format, with a line for each part of the form |
| `-e` | Traits as numeric indices |
| `-k` | Keeps the Beta Code |
| `-P` | Leaves the `<NL>` format, for that of one of these options: `-i`, all the parts with their traits; `-p`, the same, shorter; `-x`, one line for each analysis. Alone, it prints the format of the first versions, in Beta Code only with `-k` |
| `-o NAME` | Writes to `NAME`, and the rest to `NAME.failed` and `NAME.stats` |
| `-T` | Leaves out the times |
| `-a`, `-b`, `-c`, `-m`, `-s` | Accepted, without effect on their own |

With a name, `cruncher text` reads `text.words`, and writes `text.morph`, `text.failed`, and `text.stats`. A line that begins with `#` is copied as it is, and only the first word of the others is read.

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

The output of `cruncher` is that of the Perseids version, from which the library comes, but for the defects corrected since. To replace a process that runs `cruncher`, call the library: the analyses come from the same engine, and nothing is left to parse. A line such as this one:

```text
<NL>V ba/llw  aor ind act 1st sg	homeric ionic	unaugmented	aor2</NL>
```

corresponds to these fields:

| In the text | In the record |
| --- | --- |
| `V`, `N`, `P` | `part_of_speech`. In the text, `N` covers all that is declined, and `P` is a participle, which the record gives as a verb whose `mood` is the participle. |
| `ba/llw` | `lemma`. The text puts the `workword` before it when it is not the form given: `lu_/omen,lu/w`. |
| `aor ind act 1st sg` | `tense`, `mood`, `voice`, `person`, `number` |
| `masc/neut`, `nom/voc` | Several values in one mask, `gender` or `grammatical_case` |
| `homeric ionic`, after the first tab | `dialect` |
| `unaugmented`, after the second | `morph_flags` |
| `aor2`, after the third | The classes of the stem and of the endings: no field |

The record has the preverb, the augment, the stem, the suffix, and the ending of the form, but not the traits of each of them, which `-d`, `-i`, and `-p` write.

Two habits of `cruncher` are for you to take up:

- **The made-up compounds.** `cruncher` leaves out the analyses whose lemma has a hyphen, when the form has others. The library returns them: leave them out too, as [Lemmatize a text](/guide/recipes/lemmatize-a-text#several-lemmas-for-a-word) does.
- **The capitals.** Without `-S`, `cruncher` requires the capitalization given, as the library does with `MORPHEUS_OPTION_STRICT_CASE`. With `-S`, it does as the library without options.
