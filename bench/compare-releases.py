#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Compare the speed of analysis of several native releases on whole Greek texts.

compare.mjs measures one build on the 24 words of the test corpus, through the
Node.js binding of its tree. This script measures the published libraries
themselves, on Homer and Thucydides, with the same words, the same stem library and
the same calls: the functions of the C interface that it uses have not changed since
0.1.0, so that it drives every release without a binding of its time.

  python3 bench/compare-releases.py --stemlib STEMLIB --releases 0.1.0,0.10.0 \\
    --output comparison.json

STEMLIB is the directory that holds Greek/. A release is a version, whose archive for
this Linux machine is downloaded from GitHub and checked, or VERSION=DIRECTORY, an
installation prefix (elsewhere, or for a build). The texts are downloaded from the
Perseus Digital Library at a pinned revision (CC BY-SA 4.0), and checked. Both are
kept in --cache. Needs Python 3.11 or later, and nothing else.

Each measure has its own process, and the releases alternate, so that a slower moment
of the machine touches them all. docs/benchmarks.md says how to read the report.
"""

from __future__ import annotations

import argparse
import ctypes
import datetime
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import statistics
import subprocess
import sys
import tarfile
import threading
import time
import unicodedata
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

DOWNLOADS = "https://github.com/defense-humanites/libmorpheus/releases/download"
TEXTS_REVISION = "7d430e754771db61a4ae6dc3e79965bf937623e9"
TEXTS = f"https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/{TEXTS_REVISION}/data"
ILIAD = ("tlg0012/tlg001/tlg0012.tlg001.perseus-grc2.xml",
         "16c9c6cf77748fc6a1cf7fa97fce788d1c71a61642271de02aaca7dadaa8f2bd")
THUCYDIDES = ("tlg0003/tlg001/tlg0003.tlg001.perseus-grc2.xml",
              "dc2251d50d9c3dfa26c00e2fd186b3641b665ae7f3c2520922124c0e86cad9e0")
# name, title, file, book (None for the whole), each form once
WORKLOADS = (
    ("iliad-1", "Iliad 1, running text", ILIAD, "1", False),
    ("thucydides-1", "Thucydides 1, running text", THUCYDIDES, "1", False),
    ("thucydides-forms", "Thucydides, each distinct form once", THUCYDIDES, None, True),
)
WARMUP_WORDS = 300

TEI = "{http://www.tei-c.org/ns/1.0}"
# What the editor adds to the text, or takes out of it
LEFT_OUT = {TEI + name for name in ("note", "bibl", "head", "speaker", "del")}
BLOCKS = {TEI + name for name in ("l", "p", "div", "lb", "milestone")}
WORD = re.compile(r"\w+[’᾽᾿']?")
GREEK = re.compile("[\u0370-\u03ff\u1f00-\u1fff]")


# --- The words --------------------------------------------------------------

def beta_code():
    """The conversion of the measure of scansion, which its tests cover."""
    path = Path(__file__).resolve().parents[1] / "tools/measure-scansion.py"
    spec = importlib.util.spec_from_file_location("measure_scansion", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.beta


def text_of(element):
    """The text of a TEI element, with a space where a line or a paragraph ends."""
    if not isinstance(element.tag, str) or element.tag in LEFT_OUT:
        return ""
    parts = [element.text or ""]
    for child in element:
        parts += [text_of(child), " " if child.tag in BLOCKS else "", child.tail or ""]
    return "".join(parts)


def words_of(document, book=None, distinct=False):
    """The Greek words of a TEI document, or of one of its books, in Beta Code."""
    body = ET.fromstring(document).find(f".//{TEI}body")
    if book is not None:
        body = next(division for division in body.iter(TEI + "div")
                    if (division.get("subtype") or "").lower() == "book" and division.get("n") == book)
    beta = beta_code()
    text = unicodedata.normalize("NFC", text_of(body))
    words = [beta(word) for word in WORD.findall(text) if GREEK.search(word)]
    return list(dict.fromkeys(words)) if distinct else words


# --- What is downloaded -----------------------------------------------------

def fetch(url):
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.read()


def cached(path, url, sha256):
    """The file at path, downloaded once, and refused if its digest is another."""
    data = path.read_bytes() if path.exists() else fetch(url)
    if hashlib.sha256(data).hexdigest() != sha256:
        raise SystemExit(f"{path if path.exists() else url}: unexpected SHA-256")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return data


def installed(release, cache):
    """(version, prefix) of VERSION=DIRECTORY, or of a published archive."""
    version, _, directory = release.partition("=")
    if directory:
        return version, Path(directory).resolve()
    prefix = cache / f"libmorpheus-{version}"
    if not prefix.exists():
        if platform.system() != "Linux":
            raise SystemExit(f"{version}: give VERSION=DIRECTORY outside Linux")
        base = f"libmorpheus-{version}-Linux-{platform.machine()}"
        for name in (f"{base}-glibc.tar.gz", f"{base}.tar.gz"):  # the second until 0.4
            url = f"{DOWNLOADS}/v{version}/{name}"
            try:
                digest = fetch(url + ".sha256").split()[0].decode("ascii")
            except urllib.error.HTTPError as error:
                if error.code != 404:
                    raise
                continue
            cached(cache / name, url, digest)
            break
        else:
            raise SystemExit(f"{version}: no archive for this machine; give VERSION=DIRECTORY")
        with tarfile.open(cache / name) as archive:
            root = archive.getnames()[0].split("/")[0]
            archive.extractall(cache / f"{prefix.name}.tmp", filter="data")
        (cache / f"{prefix.name}.tmp" / root).rename(prefix)
        (cache / f"{prefix.name}.tmp").rmdir()
    return version, prefix


def library_of(prefix):
    for name in ("libmorpheus.so", "libmorpheus.dylib"):
        if (prefix / "lib" / name).exists():
            return prefix / "lib" / name
    raise SystemExit(f"{prefix}: no lib/libmorpheus")


# --- One measure, in its own process ----------------------------------------

def measure_library(library_path, stemlib, words, count):
    """Analyze the words through the C interface, one thread for each context."""
    library = ctypes.CDLL(str(library_path))
    pointer, size = ctypes.c_void_p, ctypes.c_size_t
    library.morpheus_abi_version.restype = ctypes.c_uint32
    library.morpheus_open_path.argtypes = [
        ctypes.c_uint32, ctypes.c_char_p, size, ctypes.c_uint32, ctypes.POINTER(pointer)]
    library.morpheus_analyze.argtypes = [
        pointer, ctypes.c_char_p, size, ctypes.c_uint64, ctypes.POINTER(pointer)]
    library.morpheus_result_count.argtypes, library.morpheus_result_count.restype = [pointer], size
    library.morpheus_result_free.argtypes, library.morpheus_result_free.restype = [pointer], None
    library.morpheus_close.argtypes, library.morpheus_close.restype = [pointer], None

    path, contexts = os.fsencode(stemlib), []
    for _ in range(count):
        context = pointer()
        status = library.morpheus_open_path(
            library.morpheus_abi_version(), path, len(path), 0, ctypes.byref(context))
        if status:
            raise SystemExit(f"{library_path}: morpheus_open_path() returned {status}")
        contexts.append(context)

    encoded = [word.encode("ascii") for word in words]
    analyses, unanalyzed, failures = [0] * count, [0] * count, []

    def analyze(index, forms):
        context, result, found, empty = contexts[index], pointer(), 0, 0
        for form in forms:
            status = library.morpheus_analyze(context, form, len(form), 0, ctypes.byref(result))
            if status:
                failures.append((form.decode(), status))
                return
            number = library.morpheus_result_count(result)
            library.morpheus_result_free(result)
            found += number
            empty += not number
        analyses[index], unanalyzed[index] = found, empty

    for index in range(count):
        analyze(index, encoded[:WARMUP_WORDS])
    threads = [threading.Thread(target=analyze, args=(index, encoded[index::count]))
               for index in range(count)]
    start = time.perf_counter()
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    seconds = time.perf_counter() - start
    for context in contexts:
        library.morpheus_close(context)
    if failures:
        raise SystemExit(f"{library_path}: status {failures[0][1]} for {failures[0][0]}")
    return {"seconds": seconds, "analyses": sum(analyses), "unanalyzed": sum(unanalyzed)}


def measure_cruncher(prefix, stemlib, words):
    """Give the words to cruncher; its start and its first lookups are counted."""
    environment = dict(os.environ, MORPHLIB=str(stemlib))
    # The archives before 0.7.0 do not find their library by themselves.
    for variable in ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH"):
        environment[variable] = str(prefix / "lib")
    start = time.perf_counter()
    subprocess.run([prefix / "bin/cruncher", "-T"], input="\n".join(words) + "\n", text=True,
                   env=environment, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    return {"seconds": time.perf_counter() - start}


def in_own_process(library_path, stemlib, words, count):
    request = {"library": str(library_path), "stemlib": str(stemlib), "words": words, "contexts": count}
    child = subprocess.run([sys.executable, __file__, "--measure"], input=json.dumps(request),
                           text=True, stdout=subprocess.PIPE, check=True)
    return json.loads(child.stdout)


# --- The report -------------------------------------------------------------

def summary(samples, words):
    """Median, extremes and counts of the rounds of one row."""
    seconds = [sample["seconds"] for sample in samples]
    row = {"seconds": statistics.median(seconds), "minSeconds": min(seconds), "maxSeconds": max(seconds),
           "wordsPerSecond": words / statistics.median(seconds), "samples": seconds}
    for count in ("analyses", "unanalyzed"):
        if count in samples[0]:
            row[count] = samples[0][count]
    return row


def table(report):
    """The report in Markdown, each release compared with the first."""
    versions = [release["version"] for release in report["releases"]]
    lines = ["| Words a second | " + " | ".join(versions) + " | Last / first |",
             "| --- |" + " ---: |" * (len(versions) + 1)]
    rows = {}
    for row in report["measurements"]:
        rows.setdefault((row["workload"], row["engine"], row["contexts"]), {})[row["version"]] = row
    titles = {workload["name"]: workload["title"] for workload in report["workloads"]}
    for (workload, engine, contexts), row in rows.items():
        label = engine if engine == "cruncher" else f"{contexts} context{'s' if contexts > 1 else ''}"
        speeds = [row[version]["wordsPerSecond"] for version in versions]
        lines.append(f"| {titles[workload]}, {label} | " + " | ".join(f"{speed:,.0f}" for speed in speeds)
                     + f" | {speeds[-1] / speeds[0]:.1f} |")
    return "\n".join(lines)


def processor():
    try:
        return re.search(r"model name\s*:\s*(.+)", Path("/proc/cpuinfo").read_text()).group(1)
    except (OSError, AttributeError):
        return platform.processor() or platform.machine()


def tree_digest(directory):
    digest = hashlib.sha256()
    for path in sorted(path for path in directory.rglob("*") if path.is_file()):
        digest.update(f"{path.relative_to(directory).as_posix()}\0"
                      f"{hashlib.sha256(path.read_bytes()).hexdigest()}\n".encode())
    return digest.hexdigest()


def main():
    if sys.argv[1:] == ["--measure"]:
        request = json.load(sys.stdin)
        json.dump(measure_library(request["library"], request["stemlib"], request["words"],
                                  request["contexts"]), sys.stdout)
        return
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--stemlib", type=Path, required=True, help="directory that holds Greek/")
    parser.add_argument("--releases", required=True, help="VERSION or VERSION=DIRECTORY, separated by commas")
    parser.add_argument("--contexts", default="1,2", help="numbers of contexts (default: 1,2)")
    parser.add_argument("--rounds", type=int, default=5, help="measures of each row (default: 5)")
    parser.add_argument("--cache", type=Path, default=Path.home() / ".cache/libmorpheus-bench")
    parser.add_argument("--output", type=Path, help="JSON report to write")
    arguments = parser.parse_args()
    stemlib = arguments.stemlib.resolve()
    if not (stemlib / "Greek").is_dir():
        parser.error(f"{stemlib} has no Greek directory")
    counts = [int(count) for count in arguments.contexts.split(",")]

    cache = arguments.cache.resolve()
    releases = [installed(release, cache) for release in arguments.releases.split(",")]
    workloads = []
    for name, title, (path, sha256), book, distinct in WORKLOADS:
        document = cached(cache / Path(path).name, f"{TEXTS}/{path}", sha256)
        workloads.append((name, title, words_of(document, book, distinct)))

    samples = {}
    for round_number in range(arguments.rounds):
        print(f"round {round_number + 1} of {arguments.rounds}", file=sys.stderr)
        for name, _, words in workloads:
            for count in counts:
                for version, prefix in releases:
                    samples.setdefault((name, "library", count, version), []).append(
                        in_own_process(library_of(prefix), stemlib, words, count))
            for version, prefix in releases:
                samples.setdefault((name, "cruncher", 1, version), []).append(
                    measure_cruncher(prefix, stemlib, words))

    sizes = {name: len(words) for name, _, words in workloads}
    report = {
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "platform": {"os": platform.system(), "arch": platform.machine(), "release": platform.release(),
                     "processor": processor(), "processors": os.cpu_count()},
        "python": platform.python_version(),
        "releases": [{"version": version, "librarySha256": hashlib.sha256(
            library_of(prefix).read_bytes()).hexdigest()} for version, prefix in releases],
        "stemlibGreekSha256": tree_digest(stemlib / "Greek"),
        "texts": {"repository": "PerseusDL/canonical-greekLit", "revision": TEXTS_REVISION},
        "workloads": [{"name": name, "title": title, "words": len(words), "wordsSha256": hashlib.sha256(
            "\n".join(words).encode()).hexdigest()} for name, title, words in workloads],
        "rounds": arguments.rounds,
        "measurements": [{"workload": name, "engine": engine, "contexts": count, "version": version,
                          **summary(rows, sizes[name])}
                         for (name, engine, count, version), rows in samples.items()],
    }
    if arguments.output:
        arguments.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(table(report))


if __name__ == "__main__":
    main()
