#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the SHA-256 of the archives of a native release into the bindings.

    python3 tools/pin-native-archives.py DIRECTORY [--check]

DIRECTORY holds the three archives of the native release that the bindings
declare, downloaded from its GitHub release after its workflow has passed. The
digests are computed from the archives themselves, and each must agree with the
.sha256 file beside it, if there is one. --check changes nothing and fails when
a binding names another digest.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NODE = ROOT / "bindings/js/node/internal/native-manifest.js"
PYTHON = ROOT / "bindings/python/src/libmorpheus/_manifest.py"
PYTHON_VERSION = ROOT / "bindings/python/src/libmorpheus/_version.py"
SUFFIXES = ("Linux-x86_64-glibc", "Linux-aarch64-glibc", "macOS-arm64")
VERSION = re.compile(r'MORPHEUS_NATIVE_VERSION = "([0-9.]+)"')


def declared_version() -> str:
    versions = {VERSION.search(path.read_text("utf-8")).group(1) for path in (NODE, PYTHON_VERSION)}
    if len(versions) != 1:
        raise SystemExit(f"the bindings declare different native releases: {sorted(versions)}")
    return versions.pop()


def digest_of(archive: Path) -> str:
    if not archive.is_file():
        raise SystemExit(f"missing {archive}")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    sidecar = archive.with_name(f"{archive.name}.sha256")
    if sidecar.exists() and sidecar.read_text("ascii").split() != [digest, archive.name]:
        raise SystemExit(f"{sidecar.name} does not agree with its archive")
    return digest


def pin(source: str, suffix: str, digest: str) -> str:
    """The digest is the first one after the name of its archive."""
    pattern = re.compile(rf"({re.escape(suffix)}\b[^{{}}]*?\")([0-9a-f]{{64}})(\")", re.DOTALL)
    pinned, count = pattern.subn(rf"\g<1>{digest}\g<3>", source, count=1)
    if not count:
        raise SystemExit(f"no digest to replace for {suffix}")
    return pinned


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--check", action="store_true")
    arguments = parser.parse_args()
    version = declared_version()
    digests = {
        suffix: digest_of(arguments.directory / f"libmorpheus-{version}-{suffix}.tar.gz")
        for suffix in SUFFIXES
    }
    stale = []
    for path in (NODE, PYTHON):
        before = after = path.read_text("utf-8")
        for suffix, digest in digests.items():
            after = pin(after, suffix, digest)
        if after != before:
            stale.append(path)
            if not arguments.check:
                path.write_text(after, "utf-8")
    for suffix, digest in digests.items():
        print(f"{digest}  {suffix}")
    if arguments.check and stale:
        raise SystemExit("stale digests in " + ", ".join(str(path.relative_to(ROOT)) for path in stale))
    return 0


if __name__ == "__main__":
    sys.exit(main())
