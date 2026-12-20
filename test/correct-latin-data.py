#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Latin data of this repository, corrected as the packages correct them.

Usage: correct-latin-data.py SOURCE_DIR OUTPUT_DIR
"""
from pathlib import Path
import shutil
import sys

source, output = map(Path, sys.argv[1:])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source / 'bindings/python/src'))
from libmorpheus._acquisition import _correct_dataset  # noqa: E402
from libmorpheus._manifest import DATASETS  # noqa: E402

definition = DATASETS['perseids']
published = source / definition.data_prefix
files = {path.relative_to(published).as_posix(): path.read_bytes()
         for path in sorted((published / 'Latin').rglob('*')) if path.is_file()}
corrected, receipt = _correct_dataset(files, {}, definition.name, definition.corrections)
shutil.rmtree(output, ignore_errors=True)
for path, content in corrected.items():
    (output / path).parent.mkdir(parents=True, exist_ok=True)
    (output / path).write_bytes(content)
print(f"{receipt['count']} files corrected")
