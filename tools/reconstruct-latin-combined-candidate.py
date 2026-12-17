#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Combine the separately qualified Latin trials into one private candidate.

Each trial so far was staged and measured on the unchanged full source
candidate. This tool applies the same bounded recipes in a fixed order, each
on the output of the previous one, and records every stage's counts and
SHA-256. The order lets later recipes see earlier repairs: the attribution
replay and the deletions come first, the labiovelar, anchor, sigmatic and
residual attachment replacements next, then the same attachment repairs on
the headers whose itype fields combitype joins, then the earlier -jicio
repair, so that every replacement precedes the prefix alternates, which copy
the repaired records; the backlinked and quoted presents close the chain.
The -jicio stage is a re-run of a repair the qualified input candidate
already carries (its 18 records come from reconstruct-latin-qualified-candidate.py):
it changes nothing on that input and stands here only so that a future input
on which it does act is repaired before its records are copied. No recipe is
changed; lexical values stay private.

Extensions are kept apart. A stage repairs or recovers what the historical
filters produced; an extension creates blocks they never emitted. prepare()
and its fingerprint are the combination and do not change; extend() applies
the extensions to its output and yields a second candidate with its own
fingerprint, so that the combination stays the measure of what the
historical importers yield from the source.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sibling(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


STAGES = (
    ('editor-attributions', 'recover-latin-editor-attributions'),
    ('itype-tag-leak', 'repair-latin-itype-tag-leak'),
    ('velar-short-suffix', 'repair-latin-velar-short-suffix'),
    ('anchor-duplication', 'repair-latin-anchor-duplication'),
    ('sigmatic-suffix', 'repair-latin-sigmatic-suffix'),
    ('residual-attachments', 'repair-latin-residual-attachments'),
    ('joined-itypes', 'repair-latin-joined-itypes'),
    ('jicio-parts', 'repair-latin-jicio-parts'),
    ('prefix-alternates', 'recover-latin-prefix-alternates'),
    ('backlinked-presents', 'recover-latin-backlinked-present-classes'),
    ('quoted-presents', 'recover-latin-backlinked-present-classes'),
)


EXTENSIONS = (
    ('vowel-initial-parts', 'extend-latin-vowel-initial-parts'),
    ('residual-grammars', 'extend-latin-residual-grammars'),
    ('cited-witness-records', 'extend-latin-cited-witness-records'),
)


def run_stage(name, tool, candidate, headers, lexica, filters, target):
    module = sibling(tool)
    output = target / (name + '.stems')
    if name == 'editor-attributions':
        report = module.prepare(candidate, headers, lexica, filters, target / name)
        output = target / name / 'after.stems'
    elif name == 'backlinked-presents':
        report = module.prepare(candidate, headers, lexica, output, None, 'backlink')
    elif name == 'quoted-presents':
        report = module.prepare(candidate, headers, lexica, output, None, 'quotation')
    else:
        report = module.prepare(candidate, headers, lexica, output)
    return output, report


def prepare(candidate, headers, lexica, filters, output):
    first = sibling('repair-latin-first-conjugation')
    target = first.private_target(candidate, headers, lexica, output)
    target.mkdir(mode=0o700)
    stages = []
    current = candidate
    for name, tool in STAGES:
        current, report = run_stage(name, tool, current, headers, lexica, filters, target)
        stages.append({'stage': name, 'tool': tool + '.py', 'counts': report['counts'],
                       'input_sha256': hashlib.sha256(candidate.read_bytes()).hexdigest() if not stages else stages[-1]['output_sha256'],
                       'output_sha256': report['output_sha256']})
    final = target / 'combined.stems'
    first.write_private(final, current.read_bytes())
    return {'schema': 1,
            'scope': 'the nine separately qualified trials, the joined-itype extension of the attachment repairs and the earlier -jicio repair (a re-run that changes nothing on the qualified input) applied in sequence on one private candidate, every replacement before the prefix alternates; per-stage counts and hashes; no production promotion',
            'source_revision': stages and sibling('recover-latin-initial-sense').review.REVISION,
            'input_sha256': hashlib.sha256(candidate.read_bytes()).hexdigest(),
            'stages': stages, 'output_sha256': hashlib.sha256(final.read_bytes()).hexdigest()}


def extend(combined, headers, lexica, filters, output, engine=None):
    """Apply the extensions to a combined candidate; the combination itself is not touched.

    engine names the library, the baseline and the native tools, for an
    extension whose proof reads the engine (NEEDS_ENGINE)."""
    first = sibling('repair-latin-first-conjugation')
    target = first.private_target(combined, headers, lexica, output)
    target.mkdir(mode=0o700)
    stages = []
    current = combined
    for name, tool in EXTENSIONS:
        module = sibling(tool)
        if getattr(module, 'NEEDS_ENGINE', False):
            if engine is None:
                raise ValueError('extension %s needs the engine' % name)
            report = module.prepare(current, headers, lexica, filters, target / name, engine=engine)
        else:
            report = module.prepare(current, headers, lexica, filters, target / name)
        stages.append({'stage': name, 'tool': tool + '.py', 'counts': report['counts'],
                       'input_sha256': hashlib.sha256(current.read_bytes()).hexdigest(),
                       'output_sha256': report['output_sha256']})
        current = target / name / 'after.stems'
    final = target / 'extended.stems'
    first.write_private(final, current.read_bytes())
    return {'schema': 1,
            'scope': 'extensions applied in sequence on the combined candidate: blocks the historical filters never emitted, created from header shapes named in advance, then witness records the article of their lemma attests; the combination and its fingerprint are unchanged',
            'input_sha256': hashlib.sha256(combined.read_bytes()).hexdigest(),
            'stages': stages, 'output_sha256': hashlib.sha256(final.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('candidate', 'headers', 'lexica', 'filters', 'private-output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--extension-output', type=Path,
                        help='also apply the extensions to the combined candidate, under this private directory')
    for name in ('library', 'baseline', 'tools'):
        parser.add_argument('--' + name, type=Path, help='engine for the extensions whose proof reads it')
    args = parser.parse_args()
    previous = os.umask(0o077)
    try:
        report = prepare(args.candidate, args.headers, args.lexica, args.filters, args.private_output)
        if args.extension_output is not None:
            report = {'combination': report,
                      'extension': extend(args.private_output / 'combined.stems', args.headers, args.lexica, args.filters,
                                          args.extension_output,
                                          {'library': args.library, 'baseline': args.baseline, 'tools': args.tools}
                                          if args.library else None)}
    finally:
        os.umask(previous)
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
