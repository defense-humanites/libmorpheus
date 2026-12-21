// SPDX-License-Identifier: AGPL-3.0-or-later

import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { access, mkdir, mkdtemp, readFile, rm, stat } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { gzipSync } from "node:zlib";

import { acquireMorpheusNativeWithDependencies } from "../internal/native-internal.js";
import { MORPHEUS_NATIVE_VERSION, selectMorpheusNativeTarget } from "../internal/native-manifest.js";
import { parseMorpheusNativeArgs } from "../native.js";

function writeString(buffer, offset, length, value) {
  buffer.write(value, offset, Math.min(length, Buffer.byteLength(value)), "ascii");
}

function tarEntry(path, content = Buffer.alloc(0), type = "0", linkPath = "") {
  const header = Buffer.alloc(512);
  writeString(header, 0, 100, path);
  writeString(header, 100, 8, "0000777\0");
  writeString(header, 108, 8, "0000000\0");
  writeString(header, 116, 8, "0000000\0");
  writeString(header, 124, 12, `${content.length.toString(8).padStart(11, "0")}\0`);
  writeString(header, 136, 12, "00000000000\0");
  header.fill(0x20, 148, 156);
  writeString(header, 156, 1, type);
  writeString(header, 157, 100, linkPath);
  writeString(header, 257, 6, "ustar\0");
  writeString(header, 263, 2, "00");
  const checksum = header.reduce((sum, byte) => sum + byte, 0);
  writeString(header, 148, 8, `${checksum.toString(8).padStart(6, "0")}\0 `);
  const padding = Buffer.alloc((512 - content.length % 512) % 512);
  return Buffer.concat([header, content, padding]);
}

function nativeArchive() {
  const root = `libmorpheus-${MORPHEUS_NATIVE_VERSION}-Linux-x86_64-glibc/`;
  return Buffer.concat([
    tarEntry(root, Buffer.alloc(0), "5"),
    tarEntry(`${root}lib/`, Buffer.alloc(0), "5"),
    tarEntry(`${root}lib/libmorpheus.so.${MORPHEUS_NATIVE_VERSION}`, Buffer.from("native fixture")),
    tarEntry(`${root}lib/libmorpheus.so`, Buffer.alloc(0), "2", `libmorpheus.so.${MORPHEUS_NATIVE_VERSION}`),
    Buffer.alloc(1024),
  ]);
}

function dependencies(compressed, archiveSha256) {
  return {
    platform: "linux",
    arch: "x64",
    glibcVersion: "2.39",
    archiveSha256,
    fetch: async () => new Response(compressed),
  };
}

test("native acquisition verifies, extracts, materializes links, and records provenance", async () => {
  await mkdir(tmpdir(), { recursive: true });
  const parent = await mkdtemp(join(tmpdir(), "libmorpheus-node-native-"));
  const output = join(parent, "runtime");
  try {
    const compressed = gzipSync(nativeArchive());
    const digest = createHash("sha256").update(compressed).digest("hex");
    const receipt = await acquireMorpheusNativeWithDependencies(
      { output },
      dependencies(compressed, digest),
    );
    assert.equal(receipt.archiveSha256, digest);
    assert.equal(receipt.abiVersion, 2);
    assert.equal(await readFile(join(output, "lib/libmorpheus.so"), "utf8"), "native fixture");
    for (const name of ["libmorpheus.so", `libmorpheus.so.${MORPHEUS_NATIVE_VERSION}`]) {
      assert.equal((await stat(join(output, "lib", name))).mode & 0o022, 0);
    }
    assert.deepEqual(
      JSON.parse(await readFile(join(output, "MORPHEUS-NATIVE.json"), "utf8")),
      receipt,
    );
  } finally {
    await rm(parent, { recursive: true, force: true });
  }
});

test("native acquisition refuses any archive but the one the package names", async () => {
  await mkdir(tmpdir(), { recursive: true });
  const parent = await mkdtemp(join(tmpdir(), "libmorpheus-node-native-"));
  const output = join(parent, "runtime");
  try {
    const compressed = gzipSync(nativeArchive());
    const requests = [];
    const host = dependencies(compressed);
    await assert.rejects(
      acquireMorpheusNativeWithDependencies({ output }, {
        ...host,
        fetch: (url) => { requests.push(url); return host.fetch(url); },
      }),
      /checksum mismatch/,
    );
    // The checksum beside the archive proves nothing: it is not asked for.
    assert.equal(requests.length, 1);
    await assert.rejects(access(output), { code: "ENOENT" });
  } finally {
    await rm(parent, { recursive: true, force: true });
  }
});

test("the package names the digest of each archive", () => {
  const digests = [["linux", "x64"], ["linux", "arm64"], ["darwin", "arm64"]]
    .map(([platform, arch]) => selectMorpheusNativeTarget(platform, arch, "2.39").sha256);
  for (const digest of digests) assert.match(digest, /^[0-9a-f]{64}$/);
  assert.equal(new Set(digests).size, 3);
});

test("native CLI parsing requires an explicit output", () => {
  assert.deepEqual(parseMorpheusNativeArgs(["--output", "runtime"]), {
    output: "runtime",
    help: false,
  });
  assert.throws(() => parseMorpheusNativeArgs([]), /--output is required/);
});
