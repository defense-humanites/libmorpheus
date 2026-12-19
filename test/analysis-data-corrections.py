#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The corrections of the analysis data, read by the engine.

Usage: analysis-data-corrections.py LIBRARY SOURCE_DIR GENER_INDEX WORK_DIR

The Python package corrects the pinned Alpheios data as it does at
acquisition, and the engine reads them: each corrected class must give the
analyses that it lacked, and the paradigm that generation skipped.
"""
from pathlib import Path
import shutil
import sys

library_path, source, gener_index, work = sys.argv[1], *map(Path, sys.argv[2:])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source / 'bindings/python/src'))
import libmorpheus as m  # noqa: E402
from libmorpheus._acquisition import _correct_dataset  # noqa: E402
from libmorpheus._manifest import DATASETS  # noqa: E402

# One lemma for each class, with a few of its forms, and one left as it was.
WORDS = {
    'as_a': ('*perpe/nnas', ('*perpe/nnas', '*perpe/nna')),
    'aCs_a': ('*barabba=s', ('*barabba=s', '*barabba=n')),
    'hs_h': ('*basila/khs', ('*basila/khs', '*basila/khn')),
    'i_iou': ('xrusa/fion', ('xrusa/fin',)),
    'wCs_w': ('o)rfw/s', ('o)rfw=|',)),
    'wn_nos_irr': ('*)apo/llwn', ('*)apo/llwnos', '*)apo/llwni', '*)apo/llwna', '*)/apollon')),
}
UNCHANGED = ('*kai=sar', '*kai/saros')

definition = DATASETS['alpheios']
repository = source / 'vendor/alpheios-morpheus'
published = repository / definition.data_prefix
files = {path.relative_to(published).as_posix(): path.read_bytes() for path in sorted(published.rglob('*')) if path.is_file()}
sources = {path: (repository / definition.corrections.source_prefix / path).read_bytes() for path in definition.corrections.sources}
corrected, receipt = _correct_dataset(files, sources, definition.name, definition.corrections)
assert receipt['count'] == len(definition.corrections.files), receipt

shutil.rmtree(work, ignore_errors=True)
for name, tree in (('published', files), ('corrected', corrected)):
    for path, content in {**tree, 'gener.index': gener_index.read_bytes()}.items():
        (work / name / path).parent.mkdir(parents=True, exist_ok=True)
        (work / name / path).write_bytes(content)

failures = []


def check(condition, message):
    if not condition:
        failures.append(message)


with m.Library(library_path) as library:
    with library.context(work / 'published', m.Language.GREEK) as before, library.context(work / 'corrected', m.Language.GREEK) as after:
        def lemmas(context, form):
            return {analysis.lemma for analysis in context.analyze(form)}

        for name, (lemma, forms) in WORDS.items():
            for form in forms:
                check(lemma not in lemmas(before, form), f'{name}: {form} already had the lemma {lemma}')
                check(lemma in lemmas(after, form), f'{name}: {form} gives {sorted(lemmas(after, form))}, not {lemma}')
            old, new = before.generate(lemma), after.generate(lemma)
            gained = {generation.surface for generation in new} - {generation.surface for generation in old}
            check(gained, f'{name}: {lemma} gains no generated form')
            check(new.skipped_records < old.skipped_records, f'{name}: {lemma} still skips {new.skipped_records} records')
            for form in sorted(gained):
                check(lemma in lemmas(after, form), f'{name}: generated {form} does not analyze back to {lemma}')
        lemma, form = UNCHANGED
        check(lemmas(after, form) == lemmas(before, form) and lemma in lemmas(after, form), f'{form} changes')
        check(after.generate(lemma) == before.generate(lemma), f'the paradigm of {lemma} changes')

if failures:
    sys.exit('\n'.join(failures))
print(f'{len(WORDS)} classes analyzed and generated')
