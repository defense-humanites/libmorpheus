---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Contexts and threads"
description: "How long to keep a context, how many to open, and how to analyze in parallel in Python, Node.js, WebAssembly, and C."
keywords: "multithreading, multiprocessing, concurrency, parallel, pool"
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

A context runs one request at a time, since each changes its state.:in[python node]{ The calls on one context wait for one another. To work in parallel, open several contexts, which share nothing:}:in[c]{ The library has no lock: you must keep two threads from using the same context. To work in parallel, open several contexts, which share nothing:}:in[wasm]{ The calls are synchronous, so that two can never meet. To work in parallel, run one instance of the module in each worker, with its own contexts: [Several cores](/wasm/servers#several-cores) has the programs.}

::: for python node c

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

```c
#include <morpheus/morpheus.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <string.h>

enum { FORMS = 4, THREADS = 2 };
static const char *forms[FORMS] = {
  "a)/nqrwpos", "lu/omen", "e)/lusa", "a)pe/dwke",
};
static size_t counts[FORMS];
static atomic_int next_form;

/* Each thread keeps a context of its own, and takes the forms in turn. */
static void *analyze(void *argument) {
  (void)argument;
  const char *path = "morpheus-data";
  morpheus_context *greek = NULL;
  if (morpheus_open_path(MORPHEUS_ABI_VERSION, (const uint8_t *)path,
                         strlen(path), MORPHEUS_LANGUAGE_GREEK, &greek)
      != MORPHEUS_OK)
    return NULL;
  for (int i; (i = atomic_fetch_add(&next_form, 1)) < FORMS;) {
    morpheus_result *result = NULL;
    if (morpheus_analyze(greek, (const uint8_t *)forms[i],
                         strlen(forms[i]), 0, &result) == MORPHEUS_OK)
      counts[i] = morpheus_result_count(result);
    morpheus_result_free(result);
  }
  morpheus_close(greek);
  return NULL;
}

int main(void) {
  pthread_t threads[THREADS];
  for (int t = 0; t < THREADS; t++)
    pthread_create(&threads[t], NULL, analyze, NULL);
  for (int t = 0; t < THREADS; t++) pthread_join(threads[t], NULL);
  for (int i = 0; i < FORMS; i++)
    printf("%s %zu\n", forms[i], counts[i]);
  return 0;
}
// → a)/nqrwpos 1
// → lu/omen 4
// → e)/lusa 1
// → a)pe/dwke 1
```
:::

::: for python
**With several processes**, as `multiprocessing` starts them, open a context in each. Where the processes are made by a `fork()`, they can also share one opened before it, if no other thread was using it at that moment.
:::

::: for c
**After a `fork()`**, each process can use a context opened before it, if no other thread was using it at that moment.
:::

## How many contexts

Start with as many :in[python node c]{contexts}:in[wasm]{instances} as the machine has cores to give, and measure: [Performance](/guide/performance) shows what four of them bring.:in[python]{ The calls release the interpreter's lock while the engine works, so that threads analyze in parallel. Making the Python objects takes the lock again, which limits generation more than analysis, since its results are many.}:in[node]{ The calls run in the thread pool of Node.js, which has four threads unless `UV_THREADPOOL_SIZE` says otherwise, and which file access and DNS share: more contexts than threads gain nothing.}:in[wasm]{ The module has one thread: a call does not return until it is done, and blocks the page or the server meanwhile, for a millisecond or so. Give each worker its own copy of the data in memory, and share the compiled module between them.}:in[c]{ Distinct contexts share no state that changes, so that they need no lock. Never close a context while another thread uses it.}
