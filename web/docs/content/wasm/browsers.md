---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Browsers"
description: "Serve the module and the data as static files, load them in a web worker, and analyze forms without a server."
---

# Browsers

A page can analyze forms by itself, without a server, once it has loaded the module and the data of a language. Serve the data as static files, and run the module in a web worker, so that the page never waits.

::: warning Before you publish the data
To serve a stem library is to redistribute it. Read [Licensing](/reference/licensing#the-stem-data) first.
:::

## The files to serve

```sh
mkdir -p public
npx @libmorpheus/data --dataset perseids --languages lat \
  --subset runtime --manifest --output ./public/latin
```

For Greek, take `--dataset alpheios` without `--languages`, and open the context with `MorpheusLanguage.Greek`. Serve `morpheus.wasm` with the type `application/wasm`, so that the browser compiles it while it arrives.

The programs below find the package by its name, as a bundler does. **Without a bundler**, copy the whole package among the files to serve, with `cp -r node_modules/@libmorpheus/wasm ./public/wasm`, and import it in the worker from `"/wasm/index.mjs"`.

## With a bundler

The bundler puts the module among its own files, under a name of its choice, and `createMorpheus()` finds it there. Most need a setting:

- **Vite**, before version 8, builds a worker as an ES module only when `vite.config.js` says so:

  ```js no-run
  export default { worker: { format: "es" } };
  ```

- **webpack**: the loader of the module imports `module`, which only Node.js has. In the configuration:

  ```js no-run
  resolve: { fallback: { module: false } }
  ```

- **Rollup**: add the plugins `@rollup/plugin-node-resolve`, with `browser: true`, and `@web/rollup-plugin-import-meta-assets`. Rollup does not build workers: give yours as an entry of its own, and its address to the page as a text, `new Worker("/worker.js", { type: "module" })`.
- **esbuild**: give it the page and the worker as two entries, and build with `--bundle --format=esm --external:module`. It does not follow the address of the module either: copy the two files of `node_modules/@libmorpheus/wasm/dist` among the files to serve, and call `createMorpheus({ moduleUrl: new URL("/morpheus.mjs", location.href) })`.

## The worker

```js [wasm] no-run
// worker.js
import { createMorpheus, MorpheusLanguage } from "@libmorpheus/wasm";

const ready = (async () => {
  const morpheus = await createMorpheus();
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

Latin is 3 MiB of data, Greek 6 MiB, and the generation indexes 6 and 16 MiB more. Compressed with gzip, Latin is about 0.6 MB, Greek 1.3 MB, and their indexes 1.3 and 3.1 MB. Each file is a request, 119 of them for Latin and 157 for Greek: `fetchStemlib()` makes a few at a time, which its option `concurrency` sets, and HTTP/2 or later carries them on one connection. Serve them compressed, at an address that changes with their version, and let the browser keep them: `Cache-Control: max-age=31536000, immutable`. Load the data when the reader first needs them, not with the page.

The module uses neither threads nor shared memory, and so needs none of the headers that isolate a page.
