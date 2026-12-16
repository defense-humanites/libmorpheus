---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Servers: Node.js, Deno, Bun"
description: "Keep one WebAssembly instance with its data in memory, answer requests, and use several cores with workers."
---

# Servers: Node.js, Deno, Bun

A server creates one instance when it starts, puts the data in its memory, opens a context for each language, and keeps them. This page shows it, with a program that runs in the three.

## A service

Acquire the data first, with their manifest:

```sh
npx @libmorpheus/data --dataset alpheios --subset runtime --manifest \
  --output ./morpheus-data
```

```sh
deno run -A jsr:@libmorpheus/data --dataset alpheios --subset runtime \
  --manifest --output ./morpheus-data
```

```js [wasm] no-run
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";
import { createMorpheus, MorpheusLanguage } from "@libmorpheus/wasm";

const root = new URL("./morpheus-data/", import.meta.url);
const read = (path) => readFile(new URL(path, root));
const { files } = JSON.parse(await read("stemlib-manifest.json"));

const morpheus = await createMorpheus();
const entries = await Promise.all(
  files.map(async ({ path }) => [path, await read(path)]),
);
const stemlib = morpheus.writeStemlib(entries);
const greek = morpheus.open({ stemlib, language: MorpheusLanguage.Greek });

createServer((request, response) => {
  const { searchParams } = new URL(request.url, "http://localhost");
  response.setHeader("Content-Type", "application/json");
  try {
    const analyses = greek.analyze(searchParams.get("form") ?? "", {
      strictCase: false,
    });
    response.end(JSON.stringify(analyses));
  } catch (error) {
    response.statusCode = 400;
    response.end(JSON.stringify({ error: error.message }));
  }
}).listen(8000);
```

A call is synchronous: two requests cannot meet inside a context, and no queue is needed.

`morphFlags` is a `Uint8Array`, which JSON writes as an object. Turn it into an array, `[...analysis.morphFlags]`, or into [the names of the flags](/reference/morphology-flags), before you send it.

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

In the worker, `createMorpheus({ wasmModule: workerData.wasmModule })` neither reads nor compiles it again. An instance takes some 25 MiB with the Greek data and the index.

## Deno

The package is on JSR, and its data tool too. The service needs the permission to read its data, and to listen: `deno run --allow-read --allow-net server.js`. From JSR, the module is downloaded and compiled when the program starts, without anything to set.
