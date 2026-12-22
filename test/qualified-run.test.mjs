// SPDX-License-Identifier: AGPL-3.0-or-later

import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { test } from "node:test";

const find = createRequire(import.meta.url)("../.github/scripts/qualified-run.cjs");

const TAG = "b".repeat(40);
const run = (id, changes = {}) => ({
  id,
  event: "workflow_dispatch",
  conclusion: "success",
  head_sha: String(id).repeat(40).slice(0, 40),
  head_repository: { full_name: "owner/repo" },
  html_url: `run-${id}`,
  created_at: `2026-12-${String(10 + id)}T00:00:00Z`,
  ...changes,
});

/** What the search returns, for runs, their artifacts, and their differences. */
async function search(runs, { files = {}, status = {}, artifacts = {} } = {}) {
  const compared = [];
  const asked = [];
  const id = (sha) => runs.find((entry) => entry.head_sha === sha).id;
  const found = await find({
    context: { repo: { owner: "owner", repo: "repo" } },
    core: { info: () => {} },
    sha: TAG,
    github: { rest: {
      actions: {
        listWorkflowRuns: async ({ event, ...options }) => {
          assert.deepEqual(options, {
            owner: "owner", repo: "repo", workflow_id: "platform.yml",
            status: "success", per_page: 100,
          });
          asked.push(event);
          return { data: { workflow_runs: runs.filter((entry) =>
            entry.event === event || !["push", "workflow_dispatch"].includes(entry.event)) } };
        },
        listWorkflowRunArtifacts: async ({ run_id }) => ({ data: {
          artifacts: artifacts[run_id] ??
            find.ARTIFACTS.map((name) => ({ name, expired: false })),
        } }),
      },
      repos: { compareCommitsWithBasehead: async ({ basehead }) => {
        const [base, head] = basehead.split("...");
        assert.equal(head, TAG);
        compared.push(id(base));
        return { data: {
          status: status[id(base)] ?? "ahead",
          files: files[id(base)] === null ? undefined
            : (files[id(base)] ?? []).map((file) =>
              typeof file === "string" ? { filename: file } : file),
        } };
      } },
    } },
  });
  assert.deepEqual(asked.sort(), ["push", "workflow_dispatch"]);
  return { id: found?.id, compared };
}

// What changed between the dispatch of 0.9.1 and its two tags
const NATIVE = [
  ".github/workflows/test.yml",
  "bench/release-evidence/benchmark-0.9.1.json",
  "bench/release-evidence/benchmark-0.9.1.json.sha256",
  "docs/benchmarks.md",
  "docs/release-0.9.1.md",
  "test/release-metadata.cmake",
];
const NODE = [
  ...NATIVE,
  "CHANGELOG.md",
  "bindings/js/node/README.md",
  "bindings/js/node/index.d.ts",
  "bindings/js/node/internal/native-manifest.js",
  "bindings/js/node/internal/version.js",
  "bindings/js/node/native.d.ts",
  "bindings/js/node/npm/darwin-arm64/package.json",
  "bindings/js/node/package.json",
  "bindings/python/src/libmorpheus/_manifest.py",
  "docs/release-node-0.7.1.md",
  "docs/release-notes/node-v0.7.1.md",
  "test/node-package-metadata.cmake",
  "test/python-package-metadata.cmake",
];

test("the packages of an earlier run serve the tags of its release", async () => {
  assert.equal((await search([run(1)])).id, 1);
  assert.equal((await search([run(1)], { files: { 1: NATIVE } })).id, 1);
  assert.equal((await search([run(1)], { files: { 1: NODE } })).id, 1);
  assert.equal((await search([run(1, { event: "push" })])).id, 1);
});

test("a change of what is built, tested or packaged means a new build", async () => {
  for (const path of [
    "CMakeLists.txt",
    "src/anal/checkstring.c",
    "include/morpheus/morpheus.h",
    "cmake/MorpheusConfig.cmake.in",
    ".github/workflows/platform.yml",
    ".github/scripts/qualified-run.cjs",
    "bindings/js/node/addon.c",
    "bindings/js/node/index.js",
    "bindings/js/node/internal/archive.js",
    "bindings/js/node/package-platform.mjs",
    "bindings/js/node/LICENSE",
    "bindings/js/data/index.js",
    "docs/licensing.md",
    "docs/provenance.md",
    "test/public-api.c",
    "stemlib",
    "vendor/alpheios-morpheus",
    "a-new-file",
    "bench/compare.mjs",
    "bench/release-evidence/README.md",
    "bindings/js/node/npm/darwin-arm64/new.js",
    "bindings/js/node/npm/new.json",
    "docs/release-notes/../../src/x.c",
  ]) {
    assert.equal((await search([run(1)], { files: { 1: [...NODE, path] } })).id,
      undefined, path);
  }
  const renamed = [{ filename: "CHANGELOG.md", previous_filename: "src/x.c" }];
  assert.equal((await search([run(1)], { files: { 1: renamed } })).id, undefined);
});

test("only a whole, passed run of this repository counts", async () => {
  for (const changes of [
    { conclusion: "cancelled" },
    { conclusion: "failure" },
    { event: "pull_request" },
    { event: "schedule" },
    { head_repository: { full_name: "fork/repo" } },
    { head_repository: null },
  ]) {
    assert.equal((await search([run(1, changes)])).id, undefined);
  }
  const kept = find.ARTIFACTS.map((name) => ({ name, expired: false }));
  for (const artifacts of [
    [],
    kept.slice(1),
    [...kept.slice(1), { ...kept[0], expired: true }],
  ]) {
    assert.equal((await search([run(1)], { artifacts: { 1: artifacts } })).id, undefined);
  }
});

test("the run is of an ancestor, and the comparison is whole", async () => {
  for (const status of ["behind", "diverged"]) {
    assert.equal((await search([run(1)], { status: { 1: status } })).id, undefined);
  }
  assert.equal((await search([run(1)], { status: { 1: "identical" } })).id, 1);
  const many = Array.from({ length: 300 }, (_, i) => `web/docs/content/${i}.md`);
  assert.equal((await search([run(1)], { files: { 1: many } })).id, undefined);
  assert.equal((await search([run(1)], { files: { 1: many.slice(1) } })).id, 1);
  assert.equal((await search([run(1)], { files: { 1: null } })).id, undefined);
});

test("the latest run that fits is taken", async () => {
  const { id, compared } = await search(
    [run(1), run(3), run(2, { event: "push" })], { files: { 3: ["src/x.c"] } });
  assert.equal(id, 2);
  assert.deepEqual(compared, [3, 2]);
});
