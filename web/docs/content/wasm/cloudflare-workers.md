---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Cloudflare Workers"
description: "Bundle the module and the stem library with a Worker, initialize once for each isolate, and stay within the limits of the platform."
---

# Cloudflare Workers

A Worker cannot compile WebAssembly from bytes, nor import a module from an address: it bundles the module, and the data with it. This page gives the configuration, which was tried with `wrangler dev`, on the local runtime, and not yet on the hosted platform.

## The configuration

```toml
# wrangler.toml
name = "morpheus"
main = "src/worker.mjs"
compatibility_date = "2026-10-01"

[[rules]]
type = "Data"
globs = ["**/data/**"]
fallthrough = true
```

The rule makes each file below `src/data/`, where the stem library goes, a module whose value is an `ArrayBuffer`. It names the directory rather than the files: some have no extension, or an unusual one.

## The data

Acquire the Latin stem library in `src/data/`, then write the module that imports its files, with the script [below](#the-module-of-the-data):

```sh
npx @libmorpheus/data --dataset perseids --languages lat \
  --subset runtime --manifest --output src/data
node make-stemlib.mjs
```

## The Worker

```js [wasm] no-run
// src/worker.mjs
import factory from "@libmorpheus/wasm/module";
import wasmModule from "@libmorpheus/wasm/morpheus.wasm";
import {
  createMorpheus,
  MorpheusLanguage,
  MorpheusStatus,
} from "@libmorpheus/wasm";
import { entries } from "./stemlib.mjs"; // [[path, ArrayBuffer], …]

// What is wrong in the request, and not in the service
const { InvalidArgument, InputTooLong } = MorpheusStatus;

let ready;

async function open() {
  const morpheus = await createMorpheus({ factory, wasmModule });
  const stemlib = morpheus.writeStemlib(
    entries.map(([path, data]) => [path, new Uint8Array(data)]),
  );
  return morpheus.open({ stemlib, language: MorpheusLanguage.Latin });
}

export default {
  async fetch(request) {
    ready ??= open();
    const latin = await ready;
    const form = new URL(request.url).searchParams.get("form") ?? "";
    try {
      const analyses = latin.analyze(form);
      // JSON writes a Uint8Array as an object: give the flags as an array
      return Response.json(
        analyses.map((a) => ({ ...a, morphFlags: [...a.morphFlags] })),
      );
    } catch (error) {
      const refused = [InvalidArgument, InputTooLong]
        .includes(error.status);
      return Response.json(
        { error: error.message },
        { status: refused ? 400 : 500 },
      );
    }
  },
};
```

Then try it on your computer, with `npx wrangler dev`, at `http://localhost:8787/?form=rosarum`.

## The module of the data

`src/stemlib.mjs` imports the files one by one. This script makes it from the manifest:

```js [wasm] no-run
// make-stemlib.mjs
import { readFile, writeFile } from "node:fs/promises";

const { files } = JSON.parse(
  await readFile("src/data/stemlib-manifest.json", "utf8"),
);
const imports = files.map(({ path }, i) =>
  `import f${i} from ${JSON.stringify(`./data/${path}`)};`
);
const entries = files.map(({ path }, i) =>
  `  [${JSON.stringify(path)}, f${i}],`
);
await writeFile(
  "src/stemlib.mjs",
  [...imports, "export const entries = [", ...entries, "];\n"].join("\n"),
);
```

## Limits

- **One initialization for each isolate.** `ready` keeps the context for the requests that follow. The first request pays for it: about 30 ms for Latin, on a computer.
- **Size.** A Worker with Latin takes about 3 MiB, and with both languages and the index about 25 MiB, before compression.
- **Memory.** Keep one instance, and no context for each request: an isolate has 128 MB for everything.
- **CPU time.** An analysis takes a millisecond or less, and the initialization more than the free plan grants to a request.

Cloudflare's [limits](https://developers.cloudflare.com/workers/platform/limits/) change: check them before you choose. [Licensing](/reference/licensing#the-stem-data) applies to the data that you bundle.
