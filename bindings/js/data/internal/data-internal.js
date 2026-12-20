// SPDX-License-Identifier: AGPL-3.0-or-later

import { createHash } from "node:crypto";
import { lstat, mkdir, rm, writeFile } from "node:fs/promises";
import { dirname, join, resolve } from "node:path";
import { promisify } from "node:util";
import { gunzip } from "node:zlib";

import { RULES } from "./analysis-corrections.js";
import { parseTarArchive } from "./archive.js";
import { MORPHEUS_DATA_SCHEMA_VERSION, MORPHEUS_DATASETS } from "./data-manifest.js";
import { prepareGenerIndex } from "./gener-runtime.js";
import { GENERATION_INDICES, isLanguageFile, isRuntimeFile, LANGUAGE_DIRECTORIES, selectLanguages } from "./runtime-subset.js";
import { MORPHEUS_DATA_VERSION } from "./version.js";

const gunzipAsync = promisify(gunzip);
const MAX_COMPRESSED_SIZE = 64 * 1024 * 1024;
const MAX_UNCOMPRESSED_SIZE = 256 * 1024 * 1024;

/** Name of the provenance receipt written at the root of the output. */
export const RECEIPT_FILE = "MORPHEUS-DATA.json";
/** Name of the file manifest written at the root of the output on request. */
export const MANIFEST_FILE = "stemlib-manifest.json";
/** Schema of the file manifest. */
export const MORPHEUS_MANIFEST_SCHEMA_VERSION = 1;

export function sha256(bytes) {
  return createHash("sha256").update(bytes).digest("hex");
}

function safeRelativePath(path) {
  if (path === "" || path.startsWith("/") || path.includes("\\") || path.includes("\0")) {
    throw new Error(`unsafe archive path: ${path}`);
  }
  const components = path.split("/");
  if (components.some((component) => component === "" || component === "." || component === "..")) {
    throw new Error(`unsafe archive path: ${path}`);
  }
  return components.join("/");
}

function treeDigest(lines) {
  lines.sort((left, right) => {
    const leftPath = left.slice(66);
    const rightPath = right.slice(66);
    return leftPath < rightPath ? -1 : leftPath === rightPath ? 0 : 1;
  });
  return sha256(new TextEncoder().encode(`${lines.join("\n")}\n`));
}

function extractArchiveDataset(archive, definition) {
  const dataRoot = `${definition.archiveRoot}${definition.dataPrefix}`;
  const licensePath = `${definition.archiveRoot}${definition.licensePath}`;
  const sourceRoot = `${definition.archiveRoot}${definition.corrections?.sourcePrefix}`;
  const sources = new Map();
  const paths = new Set();
  const files = new Map();
  const digestLines = [];
  let license;
  for (const entry of parseTarArchive(archive)) {
    if (entry.path === licensePath) {
      if (entry.type !== "0") throw new Error("upstream license is not a file");
      license = entry.content;
      continue;
    }
    if (definition.corrections !== undefined && entry.path.startsWith(sourceRoot)) {
      const path = entry.path.slice(sourceRoot.length);
      if (Object.hasOwn(definition.corrections.sources, path)) sources.set(path, entry.content);
    }
    if (!entry.path.startsWith(dataRoot)) continue;
    const relative = entry.path.slice(dataRoot.length).replace(/\/$/, "");
    if (relative === "") continue;
    const path = safeRelativePath(relative);
    if (entry.type === "5") continue;
    if (entry.type !== "0") throw new Error(`unsupported dataset archive entry: ${entry.path}`);
    if (paths.has(path)) throw new Error(`duplicate dataset path: ${path}`);
    paths.add(path);
    files.set(path, entry.content);
    digestLines.push(`${sha256(entry.content)}  ${path}`);
  }
  if (paths.size !== definition.fileCount) {
    throw new Error(`${definition.name} archive contains ${paths.size} dataset files; expected ${definition.fileCount}`);
  }
  const actualTree = treeDigest(digestLines);
  if (actualTree !== definition.treeSha256) {
    throw new Error(`${definition.name} dataset digest mismatch: ${actualTree}`);
  }
  if (license === undefined || sha256(license) !== definition.licenseSha256) {
    throw new Error(`${definition.name} upstream license digest mismatch`);
  }
  return { files, sources, license };
}

function verifyPins(files, pins, description) {
  for (const path of new Set([...Object.keys(pins), ...files.keys()])) {
    const actual = files.has(path) ? sha256(files.get(path)) : "missing";
    if (actual !== pins[path]) {
      throw new Error(`${description} digest mismatch for ${path}: ${actual} (--no-corrections writes the data as published)`);
    }
  }
}

/**
 * The verified `files` with the corrections of the dataset, and what the
 * receipt says of them. Both what the corrections read and what they write
 * must have the pinned digests.
 */
function correctDataset({ files, sources }, { name, corrections }) {
  verifyPins(sources, corrections.sources, `${name} correction source`);
  const prefix = corrections.targetPrefix;
  const relative = new Map(
    [...files].filter(([path]) => path.startsWith(prefix)).map(([path, content]) => [path.slice(prefix.length), content]),
  );
  const corrected = new Map();
  for (const rule of corrections.names) {
    for (const [path, content] of RULES[rule](new Map([...relative, ...corrected]), sources)) corrected.set(path, content);
  }
  verifyPins(corrected, corrections.files, `${name} corrected file`);
  const written = [...corrected].map(([path, content]) => [`${prefix}${path}`, content]);
  return {
    files: new Map([...files, ...written]),
    receipt: {
      names: corrections.names,
      count: written.length,
      treeSha256: treeDigest(written.map(([path, content]) => `${sha256(content)}  ${path}`)),
    },
  };
}

async function readLimited(response, limit, description) {
  if (!response.ok || response.body === null) {
    throw new Error(`${description} download failed: HTTP ${response.status}`);
  }
  const chunks = [];
  let size = 0;
  for await (const chunk of response.body) {
    size += chunk.length;
    if (size > limit) throw new Error(`${description} exceeds size limit`);
    chunks.push(chunk);
  }
  return Buffer.concat(chunks, size);
}

async function downloadArchive(definition, fetcher) {
  const response = await fetcher(definition.archiveUrl, { redirect: "error" });
  const compressed = await readLimited(response, MAX_COMPRESSED_SIZE, `${definition.name} dataset`);
  return gunzipAsync(compressed, { maxOutputLength: MAX_UNCOMPRESSED_SIZE });
}

async function pathExists(path) {
  try {
    await lstat(path);
    return true;
  } catch (error) {
    if (error?.code === "ENOENT") return false;
    throw error;
  }
}

/**
 * The files to write for `options` out of the verified `files`: the whole
 * tree, or the runtime subset of the selected languages. Returns a Map in
 * the dataset's path order.
 */
export function selectFiles(files, subset, languages) {
  if (subset !== "full" && subset !== "runtime") throw new TypeError(`unsupported subset: ${subset}`);
  const isSelected = subset === "full" ? isLanguageFile : isRuntimeFile;
  const selected = new Map();
  for (const [path, content] of files) {
    if (isSelected(path, languages)) selected.set(path, content);
  }
  return selected;
}

async function writeFiles(files, directory) {
  for (const [path, content] of files) {
    const destination = join(directory, ...path.split("/"));
    await mkdir(dirname(destination), { recursive: true });
    await writeFile(destination, content, { flag: "wx" });
  }
}

function manifestOf(files, receipt) {
  const entries = [...files]
    .sort(([left], [right]) => (left < right ? -1 : left === right ? 0 : 1))
    .map(([path, content]) => ({ path, size: content.length, sha256: sha256(content) }));
  return {
    schema: MORPHEUS_MANIFEST_SCHEMA_VERSION,
    dataset: receipt.dataset,
    revision: receipt.source.revision,
    corrections: receipt.corrections?.names ?? null,
    subset: receipt.subset.name,
    languages: receipt.languages,
    files: entries,
  };
}

export async function acquireMorpheusDataWithDependencies(options, dependencies) {
  const definition = dependencies.datasets[options.dataset];
  if (definition === undefined) throw new TypeError(`unsupported Morpheus dataset: ${options.dataset}`);
  if (options.withGener && !definition.generation) {
    throw new TypeError(`dataset ${definition.name} does not support experimental generation`);
  }
  const subset = options.subset ?? "full";
  if (subset !== "full" && subset !== "runtime") throw new TypeError(`unsupported subset: ${subset}`);
  const languages = selectLanguages(options.languages, definition.languages);
  const generationLanguage = options.withGener ? definition.generationLanguage : null;
  if (options.withGener && !languages.includes(generationLanguage)) {
    throw new TypeError(
      `--with-gener requires ${LANGUAGE_DIRECTORIES[generationLanguage]} among the selected languages of ${definition.name}`,
    );
  }
  const output = resolve(options.output);
  if (await pathExists(output)) throw new Error(`output path already exists: ${output}`);
  await mkdir(output);
  try {
    const dataset = extractArchiveDataset(await downloadArchive(definition, dependencies.fetch), definition);
    // A correction of a language that is left out would have no file to change.
    const corrected = options.corrections !== false
      && languages.some((language) => `${LANGUAGE_DIRECTORIES[language]}/` === definition.corrections?.targetPrefix);
    const correction = corrected ? correctDataset(dataset, definition) : { files: dataset.files, receipt: null };
    const written = selectFiles(correction.files, subset, languages);
    let indexSha256 = null;
    let supportSource = null;
    if (options.withGener) {
      // The corpora are pinned on the data as published, whatever was
      // corrected above. Alpheios does not publish the tables that expand its
      // Greek derivations; those of Perseids, which has its own, are read.
      let supportFiles = dataset.files;
      const supportDefinition = dependencies.datasets.perseids;
      if (definition !== supportDefinition) {
        if (supportDefinition === undefined) {
          throw new Error("Perseids support dataset is unavailable");
        }
        supportFiles = extractArchiveDataset(
          await downloadArchive(supportDefinition, dependencies.fetch),
          supportDefinition,
        ).files;
        supportSource = {
          repository: supportDefinition.repository,
          revision: supportDefinition.revision,
          archiveUrl: supportDefinition.archiveUrl,
        };
      }
      const index = await prepareGenerIndex(generationLanguage, dataset.files, supportFiles, sha256);
      indexSha256 = sha256(index);
      written.set(GENERATION_INDICES[generationLanguage], index);
    }
    await writeFiles(written, output);
    await writeFile(join(output, "UPSTREAM-LICENSE"), dataset.license, { flag: "wx" });
    const subsetLines = [...written].map(([path, content]) => `${sha256(content)}  ${path}`);
    const receipt = {
      schema: MORPHEUS_DATA_SCHEMA_VERSION,
      packageVersion: MORPHEUS_DATA_VERSION,
      dataset: definition.name,
      languages,
      source: {
        repository: definition.repository,
        revision: definition.revision,
        archiveUrl: definition.archiveUrl,
      },
      files: { count: definition.fileCount, treeSha256: definition.treeSha256 },
      corrections: correction.receipt,
      subset: { name: subset, count: written.size, treeSha256: treeDigest(subsetLines) },
      generation: {
        experimental: true,
        available: options.withGener === true,
        language: generationLanguage,
        indexSha256,
        supportSource,
      },
      manifest: options.manifest ? MANIFEST_FILE : null,
    };
    if (options.manifest) {
      await writeFile(
        join(output, MANIFEST_FILE),
        `${JSON.stringify(manifestOf(written, receipt), null, 2)}\n`,
        { flag: "wx" },
      );
    }
    await writeFile(join(output, RECEIPT_FILE), `${JSON.stringify(receipt, null, 2)}\n`, { flag: "wx" });
    return receipt;
  } catch (error) {
    try {
      await rm(output, { recursive: true, force: true });
    } catch (cleanupError) {
      throw new AggregateError([error, cleanupError], `data acquisition and cleanup both failed for ${output}`);
    }
    throw error;
  }
}

export function acquireMorpheusData(options) {
  return acquireMorpheusDataWithDependencies(options, { datasets: MORPHEUS_DATASETS, fetch });
}
