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

## The Worker

```js [wasm] no-run
// src/worker.mjs
import factory from "@libmorpheus/wasm/module";
import wasmModule from "@libmorpheus/wasm/morpheus.wasm";
import { createMorpheus, MorpheusLanguage } from "@libmorpheus/wasm";
import { entries } from "./stemlib.mjs"; // [[path, ArrayBuffer], …]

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
    return Response.json(latin.analyze(form, { strictCase: false }));
  },
};
```

`src/stemlib.mjs` imports the files one by one. Make it from the manifest:

```js [wasm] no-run
// make-stemlib.mjs, after: npx @libmorpheus/data --dataset perseids
//   --languages lat --subset runtime --manifest --output src/data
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

- **One initialization for each isolate.** `ready` keeps the context for the requests that follow. The first request pays for it: some 30 ms for Latin, on a computer.
- **Size.** A Worker with Latin takes some 3 MiB, and with both languages and the index some 25 MiB, before compression.
- **Memory.** Keep one instance, and no context for each request: an isolate has 128 MB for everything.
- **CPU time.** An analysis takes a millisecond or less, and the initialization more than the free plan grants to a request.

Cloudflare's [limits](https://developers.cloudflare.com/workers/platform/limits/) change: check them before you choose. [Licensing](/reference/licensing#the-stem-data) applies to the data that you bundle.
