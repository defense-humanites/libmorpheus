// SPDX-License-Identifier: AGPL-3.0-or-later

import createGenerPreparer from "./gener-preparer.mjs";
import process from "node:process";
import { buildGenerIndex } from "./gener-index.js";
import * as greek from "./gener-manifest.js";
import * as latin from "./gener-latin-manifest.js";
const corpora = {
    grc: { name: "greek", directory: "Greek", ...greek },
    lat: { name: "latin", directory: "Latin", ...latin }
};
function parentPath(path) {
    const separator = path.lastIndexOf("/");
    return separator <= 0 ? "/" : path.slice(0, separator);
}
function populateSupportStemlib(fileSystem, directory, files) {
    fileSystem.mkdirTree(`/morphlib/${directory}`);
    for (const [path, content] of files){
        if (!path.startsWith(`${directory}/`)) continue;
        const destination = `/morphlib/${path}`;
        fileSystem.mkdirTree(parentPath(destination));
        fileSystem.writeFile(destination, content);
    }
}
/**
 * The generation index of `language` ("grc" or "lat"), from the stem sources
 * among `files` and the tables that expand them among `supportFiles`, two
 * maps of stemlib-relative paths.
 */
export async function prepareGenerIndex(language, files, supportFiles, digest) {
    const corpus = corpora[language];
    if (corpus === undefined) throw new TypeError(`no generation index for ${language}`);
    const errors = [];
    const module = await createGenerPreparer({
        noInitialRun: true,
        print: ()=>undefined,
        printErr: (message)=>errors.push(String(message))
    });
    const fileSystem = module.FS;
    populateSupportStemlib(fileSystem, corpus.directory, supportFiles);
    fileSystem.mkdirTree("/input");
    const inputs = [];
    for (const relative of corpus.GENER_CORPUS_FILES){
        const content = files.get(`${corpus.directory}/${relative}`);
        if (content === undefined) {
            throw new Error(`generation source is missing: ${corpus.directory}/${relative}`);
        }
        const input = `/input/${relative}`;
        fileSystem.mkdirTree(parentPath(input));
        fileSystem.writeFile(input, content);
        inputs.push(input);
    }
    fileSystem.writeFile("/exceptions.tsv", corpus.GENER_CORPUS_EXCEPTIONS);
    fileSystem.writeFile("/patches.tsv", corpus.GENER_CORPUS_PATCHES);
    const previousExitCode = process.exitCode;
    let status;
    try {
        status = module.callMain([
            "--language",
            corpus.name,
            "--exceptions",
            "/exceptions.tsv",
            "--patches",
            "/patches.tsv",
            "/prepared.txt",
            ...inputs
        ]);
    } finally{
        process.exitCode = previousExitCode;
    }
    if (status !== 0) {
        const detail = errors.slice(-8).join("\n");
        throw new Error(`experimental generation source preparation failed (${status})` + (detail === "" ? "" : `:\n${detail}`));
    }
    const prepared = fileSystem.readFile("/prepared.txt");
    if (await digest(prepared) !== corpus.GENER_PREPARED_SHA256) {
        throw new Error("experimental generation source digest mismatch");
    }
    const source = new TextDecoder("utf-8", {
        fatal: true
    }).decode(prepared);
    const index = buildGenerIndex([
        source
    ], language);
    if (await digest(index) !== corpus.GENER_INDEX_SHA256) {
        throw new Error("experimental generation index digest mismatch");
    }
    return index;
}
