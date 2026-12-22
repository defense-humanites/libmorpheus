// SPDX-License-Identifier: AGPL-3.0-or-later
//
// Finds the platform run whose packages a release tag can publish as they are,
// so that a release is built and tested once, before its tag, and does not
// wait for a hosted runner after it.
//
// The run must have passed as a whole, on an ancestor of the tag, and still
// have its six packages. Between its commit and the tag, only the paths below
// may differ: they are neither compiled, nor packaged by that run, nor tested
// by it alone. Any other difference, known or not, means a new build.
//
// Called from actions/github-script:
//   const find = require('./.github/scripts/qualified-run.cjs')
//   const run = await find({ github, context, core, sha })

const ARTIFACTS = [
  'libmorpheus-native-linux-aarch64-glibc',
  'libmorpheus-native-linux-x86_64',
  'libmorpheus-native-macos-arm64',
  'libmorpheus-node-darwin-arm64',
  'libmorpheus-node-linux-arm64-gnu',
  'libmorpheus-node-linux-x64-gnu',
]

const EXEMPT = [
  // Records and descriptions, none of them installed or packaged
  /^CHANGELOG\.md$/,
  /^bench\/release-evidence\/benchmark-[^/]+\.json(\.sha256)?$/,
  /^docs\/(benchmarks|releasing)\.md$/,
  /^docs\/release-(node-|python-|wasm-|data-)?[0-9.]+\.md$/,
  /^docs\/release-notes\/[^/]+\.md$/,
  /^web\//,
  // Linux CI, which runs on the tag itself
  /^\.github\/workflows\/test\.yml$/,
  /^test\/(release|node-package|python-package)-metadata\.cmake$/,
  /^bindings\/python\//,
  // What a version changes in the Node.js binding. The platform packages take
  // their package.json from the tag, and Linux CI tests the main one there
  /^bindings\/js\/node\/(README\.md|index\.d\.ts|native\.d\.ts|package\.json)$/,
  /^bindings\/js\/node\/internal\/(native-manifest|version)\.js$/,
  /^bindings\/js\/node\/npm\/[^/]+\/package\.json$/,
]

// GitHub lists 300 files of a comparison at most, without saying that it cut
const FILES_LISTED = 300

const exempt = (path) => EXEMPT.some((pattern) => pattern.test(path))

module.exports = async function findQualifiedRun({ github, context, core, sha }) {
  const { owner, repo } = context.repo
  const runs = await github.rest.actions.listWorkflowRuns({
    owner,
    repo,
    workflow_id: 'platform.yml',
    status: 'success',
    per_page: 50,
  })
  for (const run of runs.data.workflow_runs) {
    if (run.conclusion !== 'success' ||
        !['push', 'workflow_dispatch'].includes(run.event) ||
        run.head_repository?.full_name !== `${owner}/${repo}`) continue

    const listed = await github.rest.actions.listWorkflowRunArtifacts({
      owner,
      repo,
      run_id: run.id,
      per_page: 100,
    })
    const kept = listed.data.artifacts
      .filter((artifact) => !artifact.expired)
      .map((artifact) => artifact.name)
    if (!ARTIFACTS.every((name) => kept.includes(name))) continue

    const comparison = await github.rest.repos.compareCommitsWithBasehead({
      owner,
      repo,
      basehead: `${run.head_sha}...${sha}`,
      per_page: 100,
    })
    const { status, files = [] } = comparison.data
    if (status !== 'identical' && status !== 'ahead') continue
    if (files.length >= FILES_LISTED) {
      core.info(`${run.html_url}: too many files changed since.`)
      continue
    }
    const changed = files
      .flatMap((file) => [file.filename, file.previous_filename])
      .filter((path) => path !== undefined && !exempt(path))
    if (changed.length !== 0) {
      core.info(`${run.html_url}: changed since: ${changed.join(', ')}`)
      continue
    }

    core.info(`Packages of ${run.html_url}, built from ${run.head_sha}.`)
    await core.summary
      .addRaw('The packages were built and tested by ')
      .addLink(`run ${run.id}`, run.html_url)
      .addRaw(` from ${run.head_sha}. Nothing that they contain changed until ${sha}.`)
      .write()
    return { id: run.id, sha: run.head_sha, url: run.html_url }
  }
  core.info('No earlier run has the packages of this commit: build them.')
  return undefined
}

module.exports.ARTIFACTS = ARTIFACTS
module.exports.exempt = exempt
