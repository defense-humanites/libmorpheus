---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Servers: Node.js, Deno, Bun"
description: "Keep one WebAssembly instance with its data in memory, answer requests, and use several cores with workers."
---

# Servers: Node.js, Deno, Bun

A server creates one instance when it starts, puts the data in its memory, opens a context for each language, and keeps them. This page shows it, with a program that runs in the three.

## A service

Acquire the data first, with their manifest, and without the sources that the library does not read:

```sh
npx @libmorpheus/data --dataset alpheios --subset runtime --manifest \
  --output ./greek-data
```

```sh
deno run -A jsr:@libmorpheus/data --dataset alpheios --subset runtime \
  --manifest --output ./greek-data
```

```js [wasm] no-run
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";
import {
  createMorpheus,
  MorpheusLanguage,
  MorpheusStatus,
} from "@libmorpheus/wasm";

const root = new URL("./greek-data/", import.meta.url);
const read = (path) => readFile(new URL(path, root));
const { files } = JSON.parse(await read("stemlib-manifest.json"));

const morpheus = await createMorpheus();
const entries = await Promise.all(
  files.map(async ({ path }) => [path, await read(path)]),
);
const stemlib = morpheus.writeStemlib(entries);
const greek = morpheus.open({ stemlib, language: MorpheusLanguage.Greek });

// What is wrong in the request, and not in the service
const { InvalidArgument, InputTooLong } = MorpheusStatus;

createServer((request, response) => {
  const query = new URLSearchParams(request.url.split("?")[1]);
  response.setHeader("Content-Type", "application/json");
  try {
    const analyses = greek.analyze(query.get("form") ?? "");
    // JSON writes a Uint8Array as an object: give the flags as an array
    response.end(JSON.stringify(
      analyses.map((a) => ({ ...a, morphFlags: [...a.morphFlags] })),
    ));
  } catch (error) {
    const refused = [InvalidArgument, InputTooLong].includes(error.status);
    response.statusCode = refused ? 400 : 500;
    response.end(JSON.stringify({ error: error.message }));
  }
}).listen(8000);
```

A form that is empty or too long is refused, with the code 400; anything else that fails is an error of the service, 500. A call is synchronous: two requests cannot meet inside a context, and no queue is needed. The service returns the codes of the analyses: [Values and codes](/reference/values) lists them, and [Morphology flags](/reference/morphology-flags) says how the flags are stored. In an address, encode the form with `encodeURIComponent()`: the `+` of a diaeresis would otherwise become a space.

## Several cores

One instance uses one core. For more, start a worker for each, with its own instance and its own copy of the data, and compile the module once:

```js [wasm] no-run
// main.js
import { readFile } from "node:fs/promises";
import { Worker } from "node:worker_threads";

const address = import.meta.resolve("@libmorpheus/wasm/morpheus.wasm");
const wasmModule = await WebAssembly.compile(
  await readFile(new URL(address)),
);
const workers = Array.from({ length: 4 }, () =>
  new Worker(new URL("./worker.js", import.meta.url), {
    workerData: { wasmModule },
  })
);
```

```js [wasm] no-run
// worker.js
import { readFile } from "node:fs/promises";
import { parentPort, workerData } from "node:worker_threads";
import { createMorpheus, MorpheusLanguage } from "@libmorpheus/wasm";

const root = new URL("./greek-data/", import.meta.url);
const read = (path) => readFile(new URL(path, root));
const { files } = JSON.parse(await read("stemlib-manifest.json"));

// The module given by main.js is neither read nor compiled again
const morpheus = await createMorpheus({
  wasmModule: workerData.wasmModule,
});
const stemlib = morpheus.writeStemlib(
  await Promise.all(
    files.map(async ({ path }) => [path, await read(path)]),
  ),
);
const greek = morpheus.open({ stemlib, language: MorpheusLanguage.Greek });

parentPort.on("message", ({ id, form }) => {
  try {
    parentPort.postMessage({ id, analyses: greek.analyze(form) });
  } catch (error) {
    // Left alone, it would end the worker, and the program with it
    parentPort.postMessage({ id, error: error.message });
  }
});
```

Give each worker its share of the forms, with `workers[i].postMessage({ id, form })`, and hear its answers with `workers[i].on("message", …)`: each has the `id` of its form, and its `analyses`, or an `error`. [Performance](/guide/performance#what-the-first-call-costs) gives the memory that each instance takes.

## Deno

The package is on JSR, and its data tool too. The service needs the permission to read its data, and to listen: `deno run --allow-read --allow-net server.js`. From JSR, the module is downloaded and compiled when the program starts, without anything to set.
