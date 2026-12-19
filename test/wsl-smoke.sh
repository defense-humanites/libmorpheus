#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later

# Installs the published Python and Node.js packages in a new directory, in
# WSL 2, and analyzes a Greek word with each (issue 131).
#
# Usage: wsl-smoke.sh DIRECTORY

set -euo pipefail

directory="${1:?usage: wsl-smoke.sh DIRECTORY}"
expected='lu/w aorist indicative'

release="$(uname -r)"
case "$release" in
  *WSL2*) ;;
  *) echo "Not WSL 2: $release" >&2; exit 1 ;;
esac

. /etc/os-release
echo "$PRETTY_NAME, $release, $(uname -m), $(python3 --version)"

check() {
  echo "$1: $2"
  if test "$2" != "$expected"; then
    echo "$1: expected $expected" >&2
    exit 1
  fi
}

mkdir "$directory"
cd "$directory"
df -T . | tail -n 1

python3 -m venv .venv
.venv/bin/pip install --quiet --no-cache-dir libmorpheus
.venv/bin/pip show libmorpheus | sed -n '/^Version/p'
.venv/bin/libmorpheus-setup --dataset alpheios
cat > first.py <<'PY'
import json
from pathlib import Path

from libmorpheus import Language, Library

native = Path("morpheus-native")
receipt = json.loads((native / "MORPHEUS-NATIVE.json").read_text())

library = Library(native / receipt["libraryPath"])
greek = library.context("morpheus-data", Language.GREEK)

for analysis in greek.analyze("e)/lusa"):
    print(analysis.lemma, analysis.tense, analysis.mood)
PY
check Python "$(.venv/bin/python first.py)"

# Ubuntu 24.04 has Node.js 18, and the package requires 20.
node="$HOME/node"
if ! test -x "$node/bin/node"; then
  downloads="$(mktemp -d)"
  (
    cd "$downloads"
    site=https://nodejs.org/dist/latest-v22.x
    curl -fsSO "$site/SHASUMS256.txt"
    grep ' node-v22[0-9.]*-linux-x64\.tar\.xz$' SHASUMS256.txt > archive.txt
    archive="$(awk '{ print $2 }' archive.txt)"
    curl -fsSO "$site/$archive"
    sha256sum -c archive.txt
    mkdir -p "$node"
    tar xJf "$archive" -C "$node" --strip-components=1
  )
  rm -r "$downloads"
fi
export PATH="$node/bin:$PATH"

mkdir node
cd node
npm init --yes > /dev/null
npm install --no-audit --no-fund @libmorpheus/node
npm ls
npx --no-install libmorpheus-native --output morpheus-native
cat > first.mjs <<'JS'
import { MorpheusLanguage, MorpheusLibrary } from "@libmorpheus/node";
import { nativeLibraryPath } from "@libmorpheus/node/native";

const library = new MorpheusLibrary(nativeLibraryPath("morpheus-native"));
const greek = library.createContext("../morpheus-data", MorpheusLanguage.Greek);

for (const analysis of await greek.analyze("e)/lusa")) {
  console.log(analysis.lemma, analysis.tense, analysis.mood);
}
await greek.close();
library.close();
JS
check Node.js "$(node first.mjs)"
