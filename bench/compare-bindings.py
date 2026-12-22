#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Compare the speed of the Node.js, Python and WebAssembly packages of one version.

compare.mjs measures the three of them in one run. This script gives it the published
packages of the version that this tree declares, runs it several times, on the 24 words
of the test corpus and on the 22,581 distinct forms of Thucydides, checks that the
packages return as many analyses, and keeps the medians:

  python3 bench/compare-bindings.py --output bindings.json

It needs Node.js 20 or later with npm, and Python 3.11 or later: the one that runs it is
the one that is measured. What it downloads, the packages, the native library, the data
of Alpheios and the text, is checked and kept in --cache. docs/benchmarks.md says how to
read the report.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
GENERATED = ("lo/gos", "i(/hmi")
ENGINES = {"node": "Node.js", "python": "Python", "wasm-memfs": "WebAssembly, data in memory",
           "wasm-nodefs": "WebAssembly, mounted directory", "cruncher-persistent": "`cruncher`"}


def releases_module():
    """compare-releases.py, which has the texts and their words."""
    spec = importlib.util.spec_from_file_location("compare_releases", ROOT / "bench/compare-releases.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def declared():
    """The versions that this tree declares, which its bindings measure."""
    return {name: json.loads((ROOT / f"bindings/js/{name}/package.json").read_text(encoding="utf-8"))["version"]
            for name in ("node", "wasm", "data")}


def acquired(cache, versions):
    """The published packages, with the native library and the data that they acquire."""
    directory = cache / "bindings-{node}-{wasm}-{data}".format(**versions)
    native, data = directory / "native", directory / "data"
    if not (native.is_dir() and data.is_dir()):
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "package.json").write_text('{"private": true}\n', encoding="utf-8")
        subprocess.run(["npm", "install", "--no-fund", "--no-audit", "--save-exact",
                        *(f"@libmorpheus/{name}@{version}" for name, version in versions.items())],
                       cwd=directory, stdout=sys.stderr, check=True)
        subprocess.run([directory / "node_modules/.bin/libmorpheus-setup", "--dataset", "alpheios", "--with-gener",
                        "--native-output", native, "--data-output", data],
                       cwd=directory, stdout=sys.stderr, check=True)
    packages = directory / "node_modules/@libmorpheus"
    addon, = packages.glob("node-*/libmorpheus_node.node")
    library = releases_module().library_of(native)
    return {"MORPHEUS_LIBRARY": library, "MORPHEUS_NODE_ADDON": addon, "MORPHEUS_STEMLIB": data,
            "MORPHEUS_CRUNCHER": native / "bin/cruncher", "MORPHEUS_PYTHON": sys.executable,
            "MORPHEUS_WASM_MODULE": packages / "wasm/dist/morpheus.mjs"}


def run(environment, fixture, iterations, contexts, generation):
    command = ["node", ROOT / "bench/compare.mjs", "--json", "--fixture", fixture, "--iterations", str(iterations),
               "--warmup", "1", "--contexts", ",".join(map(str, contexts)), "--cold-samples", "0"]
    if generation:
        command += ["--generation-small", GENERATED[0], "--generation-maximal", GENERATED[1]]
    environment = {**os.environ, **{name: str(value) for name, value in environment.items()},
                   "UV_THREADPOOL_SIZE": str(max(4, *contexts))}
    child = subprocess.run(command, cwd=ROOT, env=environment, stdout=subprocess.PIPE, check=True)
    return json.loads(child.stdout)


def engine_of(row):
    """node for generation-small-warm, python for python-generation-small-warm, and so on."""
    prefix = row["engine"].split("generation-")[0].rstrip("-")
    return prefix or "node"


def medians(workload, reports):
    """One row for each engine, lemma and number of contexts, over the rounds."""
    samples = {}
    for report in reports:
        for row in report["measurements"]:
            samples.setdefault((engine_of(row), row["lemma"], row["contexts"]), []).append(row)
    rows = []
    for (engine, lemma, contexts), group in samples.items():
        speeds = [row["operationsPerSecond"] for row in group]
        rows.append({"workload": workload, "engine": engine, "lemma": lemma, "contexts": contexts,
                     "operations": group[0]["operations"], "results": group[0]["results"],
                     "operationsPerSecond": statistics.median(speeds),
                     "minOperationsPerSecond": min(speeds), "maxOperationsPerSecond": max(speeds),
                     "samples": speeds})
    return rows


def require_same_work(rows):
    """Refuse a comparison in which one engine returns more records than another."""
    counts = {}
    for row in rows:
        if row["results"] is not None:
            counts.setdefault((row["workload"], row["lemma"]), {}).setdefault(
                row["results"] / row["operations"], set()).add(row["engine"])
    for (workload, lemma), engines in counts.items():
        if len(engines) > 1:
            raise SystemExit(f"{workload} {lemma or ''}: the engines do not return as many records: {engines}")


def tables(report):
    """The report in Markdown: words a second, then milliseconds for a paradigm."""
    contexts = report["contexts"]
    header = " | ".join(f"{count} context{'s' if count > 1 else ''}" for count in contexts)
    blocks = []
    for workload in report["workloads"]:
        for lemma in (None, *GENERATED):
            rows = {}
            for row in report["measurements"]:
                if row["workload"] == workload["name"] and row["lemma"] == lemma:
                    rows.setdefault(row["engine"], {})[row["contexts"]] = row["operationsPerSecond"]
            if not rows:
                continue
            title = f"{workload['title']}, words a second" if lemma is None else f"Generation of `{lemma}`, ms"
            lines = [f"| {title} | {header} |", "| --- |" + " ---: |" * len(contexts)]
            for engine, name in ENGINES.items():
                if engine in rows:
                    cells = ["" if count not in rows[engine] else f"{rows[engine][count]:,.0f}" if lemma is None
                             else f"{1000 / rows[engine][count]:.2f}" for count in contexts]
                    lines.append(f"| {name} | " + " | ".join(cells) + " |")
            blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def main():
    cores = os.cpu_count() or 1
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--contexts", default=",".join(str(count) for count in (1, 2, 4) if count <= cores),
                        help="numbers of contexts (default: 1,2,4, up to the number of processors)")
    parser.add_argument("--rounds", type=int, default=5, help="runs of the benchmark (default: 5)")
    parser.add_argument("--cache", type=Path, default=Path.home() / ".cache/libmorpheus-bench")
    parser.add_argument("--output", type=Path, help="JSON report to write")
    arguments = parser.parse_args()
    contexts = [int(count) for count in arguments.contexts.split(",")]
    cache, versions = arguments.cache.resolve(), declared()

    releases = releases_module()
    path, sha256 = releases.THUCYDIDES
    forms = releases.words_of(releases.cached(cache / Path(path).name, f"{releases.TEXTS}/{path}", sha256),
                              distinct=True)
    forms_fixture = cache / "thucydides-forms.json"
    forms_fixture.write_text(json.dumps([{"input": form} for form in forms]), encoding="utf-8")
    environment = acquired(cache, versions)

    # name, title, fixture, iterations, generation too
    workloads = (("test-corpus", "24 words of the test corpus", ROOT / "test/fixture.json", 100, True),
                 ("thucydides-forms", "Thucydides, each distinct form once", forms_fixture, 1, False))
    reports = {name: [] for name, *_ in workloads}
    for round_number in range(arguments.rounds):
        print(f"round {round_number + 1} of {arguments.rounds}", file=sys.stderr)
        for name, _, fixture, iterations, generation in workloads:
            reports[name].append(run(environment, fixture, iterations, contexts, generation))

    measurements = [row for name in reports for row in medians(name, reports[name])]
    require_same_work(measurements)
    sample = reports["test-corpus"][0]
    report = {
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "platform": {"os": platform.system(), "arch": platform.machine(), "release": platform.release(),
                     "processor": releases.processor(), "processors": cores},
        "packages": versions,
        "runtime": sample["runtime"],
        "python": sample["python"],
        "librarySha256": hashlib.sha256(environment["MORPHEUS_LIBRARY"].read_bytes()).hexdigest(),
        "wasmModuleSha256": sample["wasmModuleSha256"],
        "stemlibGreekSha256": releases.tree_digest(environment["MORPHEUS_STEMLIB"] / "Greek"),
        "workloads": [{"name": name, "title": title, "corpusSha256": reports[name][0]["corpusSha256"]}
                      for name, title, *_ in workloads],
        "contexts": contexts,
        "rounds": arguments.rounds,
        "measurements": measurements,
    }
    if arguments.output:
        arguments.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(tables(report))


if __name__ == "__main__":
    main()
