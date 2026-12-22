---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Browsers"
description: "Serve the module and the data as static files, load them in a web worker, and analyze forms without a server."
---

# Browsers

A page can analyze forms by itself, without a server, once it has loaded the module and the data of a language. Serve both as static files, and run them in a web worker, so that the page never waits.

::: warning Before you publish the data
To serve a stem library is to redistribute it. Read [Licensing](/reference/licensing#the-stem-data) first.
:::

## The files to serve

```sh
mkdir -p public
npx @libmorpheus/data --dataset perseids --languages lat \
  --subset runtime --manifest --output ./public/latin
cp node_modules/@libmorpheus/wasm/dist/morpheus.* ./public/
```

For Greek, take `--dataset alpheios` without `--languages`, and open the context with `MorpheusLanguage.Greek`. Serve `morpheus.wasm` with the type `application/wasm`, so that the browser compiles it while it arrives.

The programs below are for a bundler, which finds the package by its name. Keep the two files of the module in `public`, and `moduleUrl`, which gives their address: a bundler may rename `morpheus.wasm`, and the module would not find it. With Vite, the worker must be an ES module, so `vite.config.js` needs:

```js no-run
export default { worker: { format: "es" } };
```

**Without a bundler**, copy the whole package instead, with `cp -r node_modules/@libmorpheus/wasm ./public/wasm`. Import it in the worker from `"/wasm/index.mjs"`, and leave out `moduleUrl`.

## The worker

```js [wasm] no-run
// worker.js
import { createMorpheus, MorpheusLanguage } from "@libmorpheus/wasm";

const ready = (async () => {
  const morpheus = await createMorpheus({
    moduleUrl: new URL("/morpheus.mjs", location.href),
  });
  const manifest = await fetch("/latin/stemlib-manifest.json");
  const { files } = await manifest.json();
  const stemlib = await morpheus.fetchStemlib(
    "/latin/",
    files.map(({ path }) => path),
  );
  return morpheus.open({ stemlib, language: MorpheusLanguage.Latin });
})();

addEventListener("message", async ({ data: { id, form } }) => {
  try {
    const latin = await ready;
    postMessage({ id, analyses: latin.analyze(form) });
  } catch (error) {
    postMessage({ id, error: error.message });
  }
});
```

## The page

```js [wasm] no-run
const worker = new Worker(new URL("./worker.js", import.meta.url), {
  type: "module",
});
const pending = new Map();
let last = 0;

worker.addEventListener("message", ({ data }) => {
  const { resolve, reject } = pending.get(data.id);
  pending.delete(data.id);
  if (data.error === undefined) resolve(data.analyses);
  else reject(new Error(data.error));
});

function analyze(form) {
  const { promise, resolve, reject } = Promise.withResolvers();
  pending.set(++last, { resolve, reject });
  worker.postMessage({ id: last, form });
  return promise;
}

analyze("rosarum").then(
  (analyses) => console.log(analyses),
  (error) => console.error(error),
);
```

The worker sends its errors back, so that the page never waits for an answer that will not come: a form that is empty or too long, or a file of the data that did not load.

## What the reader downloads

Latin is 3 MiB of data, Greek 7 MiB, and the generation indexes 6 and 16 MiB more. Compressed with gzip, Latin is about 0.6 MB, Greek 1.5 MB, and their indexes 1.3 and 3.1 MB. Each file is a request, 121 of them for Latin and 161 for Greek: `fetchStemlib()` makes a few at a time, which its option `concurrency` sets, and HTTP/2 or later carries them on one connection. Serve them compressed, at an address that changes with their version, and let the browser keep them: `Cache-Control: max-age=31536000, immutable`. Load the data when the reader first needs them, not with the page.

The module uses neither threads nor shared memory, and so needs none of the headers that isolate a page.
