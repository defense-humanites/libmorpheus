---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Contexts and threads"
description: "How long to keep a context, how many to open, and how to analyze in parallel in Python, Node.js, WebAssembly, and C."
---

# Contexts and threads

A context holds the state of the engine for one language: open it once, keep it, and give each thread its own. This page says why, and how each language does it.

## Keep a context

A context opens in a few milliseconds, then reads its tables as the analyses need them. The first analyses are thus slower than the next, and the first generation reads the whole index. Open one context for each language when the program starts, and close it when it ends.

::: for python
Close the contexts before the library, which refuses to close while one is open. Both are context managers, for `with`. The results are Python objects, which outlive them.
:::

::: for node
Close the contexts before the library, which refuses to close while one is open. `context.close()` waits for the calls under way, and returns a promise. The results are JavaScript objects, which outlive it.
:::

::: for wasm
`context.close()` frees a context, and `morpheus.closeAll()` all those of the module. The results are JavaScript objects, which outlive them.
:::

::: for c
A result outlives its context, and is freed on its own: [Memory and ownership](/c/memory-and-ownership) gives the rules.
:::

## One request at a time

A context runs one request at a time, since each changes its state.

::: for python node
The calls on one context wait for one another.
:::

::: for c
It is for you to keep two threads from using the same context.
:::

To work in parallel, open several contexts, which share nothing:

```python
from concurrent.futures import ThreadPoolExecutor

from libmorpheus import Language

forms = ["a)/nqrwpos", "lu/omen", "e)/lusa", "a)pe/dwke"]
contexts = [
    library.context("morpheus-data", Language.GREEK) for _ in range(2)
]


def analyze(position, form):
    return form, len(contexts[position % 2].analyze(form))


with ThreadPoolExecutor(max_workers=2) as pool:
    for form, count in pool.map(analyze, range(len(forms)), forms):
        print(form, count)
for context in contexts:
    context.close()
# → a)/nqrwpos 1
# → lu/omen 4
# → e)/lusa 1
# → a)pe/dwke 1
```

```js [node]
import { MorpheusLanguage } from "@libmorpheus/node";

const forms = ["a)/nqrwpos", "lu/omen", "e)/lusa", "a)pe/dwke"];
const contexts = [0, 1].map(() =>
  library.createContext("morpheus-data", MorpheusLanguage.Greek)
);

const results = await Promise.all(
  forms.map((form, index) => contexts[index % 2].analyze(form)),
);
results.forEach((analyses, index) => {
  console.log(forms[index], analyses.length);
});
await Promise.all(contexts.map((context) => context.close()));
// → a)/nqrwpos 1
// → lu/omen 4
// → e)/lusa 1
// → a)pe/dwke 1
```

```js [wasm] no-run
// main.js: compile the module once, and give it to each worker
import { readFile } from "node:fs/promises";
import { Worker } from "node:worker_threads";

const wasm = import.meta.resolve("@libmorpheus/wasm/morpheus.wasm");
const wasmModule = await WebAssembly.compile(
  await readFile(new URL(wasm)),
);
const workers = [0, 1].map(() =>
  new Worker(new URL("./worker.js", import.meta.url), {
    workerData: { wasmModule },
  })
);

// worker.js: an instance of its own, with its own contexts
import { createMorpheus, MorpheusLanguage } from "@libmorpheus/wasm";
import { workerData } from "node:worker_threads";

const morpheus = await createMorpheus({
  wasmModule: workerData.wasmModule,
});
```

```c
#include <morpheus/morpheus.h>
#include <pthread.h>
#include <stdio.h>
#include <string.h>

/* Each thread opens a context of its own, and shares none. */
static void *analyze(void *argument) {
  const char *form = argument, *path = "morpheus-data";
  morpheus_context *greek = NULL;
  morpheus_result *result = NULL;
  size_t count = 0;
  if (morpheus_open_path(MORPHEUS_ABI_VERSION, (const uint8_t *)path,
                         strlen(path), MORPHEUS_LANGUAGE_GREEK, &greek)
        == MORPHEUS_OK &&
      morpheus_analyze(greek, (const uint8_t *)form, strlen(form), 0,
                       &result) == MORPHEUS_OK)
    count = morpheus_result_count(result);
  morpheus_result_free(result);
  morpheus_close(greek);
  return (void *)count;
}

int main(void) {
  char *forms[] = {"a)/nqrwpos", "lu/omen"};
  pthread_t threads[2];
  for (int i = 0; i < 2; i++)
    pthread_create(&threads[i], NULL, analyze, forms[i]);
  for (int i = 0; i < 2; i++) {
    void *count;
    pthread_join(threads[i], &count);
    printf("%s %zu\n", forms[i], (size_t)count);
  }
  return 0;
}
// → a)/nqrwpos 1
// → lu/omen 4
```

## How many contexts

::: for python
The calls release the interpreter's lock while the engine works, so that threads analyze in parallel. Making the Python objects takes the lock again, which limits generation more than analysis, since its results are many.
:::

::: for node
The calls run in the thread pool of Node.js, which has four threads unless `UV_THREADPOOL_SIZE` says otherwise, and which file access and DNS share. More contexts than threads gain nothing.
:::

::: for wasm
The module has one thread. A call does not return until it is done, and blocks the page or the server meanwhile, for a millisecond or so. To use several cores, run one instance in each worker, with its own copy of the data in memory, and share the compiled module between them, as above.
:::

::: for c
Distinct contexts share no state that changes, so that they need no lock. Never use one context from two threads at once, nor close it while another thread uses it.
:::

Start with as many contexts as the machine has cores to give, and measure: [Performance](/guide/performance) shows what four of them bring.
