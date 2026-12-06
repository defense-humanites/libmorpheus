#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Create the blocks of eight named header shapes the historical lexer refuses.

This is an extension, not a repair. ``latvb`` reads a written principal part
only when it begins with a consonant or stands in its literal table, so a
header whose grammar string begins with a vowel yields no block at all: the
lexer echoes the header and moves on. Every earlier recipe repaired a block
the historical filters produced; this one creates blocks they never emitted.
It is therefore kept out of the combined chain and applied after it, on
shapes named here in advance, and each created block is proven from its own
header:

- the header joins its TEI article and carries exactly one grammar string,
  one of the eight below;
- the unchanged filters, fed the unchanged header, emit no record, and their
  echo of it occurs exactly once in the candidate, which has no block for the
  lemma;
- the block is what the unchanged filters emit for the same header with its
  grammar string rewritten to the equivalent they read.

Four shapes need no more than that rewriting: a breve the regular first
conjugation does not write, an infinitive field it does not expect, the
infinitive field before the parts of an ``-icio`` compound, and ``and`` for
the ``or`` between two perfects. The ``-icio`` block then receives the parts
of the earlier ``-jicio`` repair (prefix, then ``je_c`` and ``ject``), and its
``-jic-`` spelling when the header's own prefix alternate writes it.

The four other shapes are vowel-initial parts on a consonant root. The
filters supply the present from the bare infinitive; the perfect and supine
stems follow the lexer's suffix reading and an anchor on the vowel: the part
replaces the root from the last occurrence of its first vowel, else from the
root's first vowel, else it is appended. That anchor is written for these
four strings and claims nothing about other vowel-initial grammars.

Alternates of the created blocks are left to the alternate recipes; lexical
values stay private.

transform() and prepare() take the table of named grammars and the handlers
of their shapes as arguments, so that a later extension can name other
grammars under the same proof (extend-latin-residual-grammars.py); their
defaults are the eight strings and the two handlers of this one.
"""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import re

spec = importlib.util.spec_from_file_location('attributions', Path(__file__).with_name('recover-latin-editor-attributions.py'))
attributions = importlib.util.module_from_spec(spec)
spec.loader.exec_module(attributions)
first = attributions.first; recovery = attributions.recovery; probe = attributions.probe
FILTERS = attributions.FILTERS
NOTATION = str.maketrans('', '', '_^-')
VOWELS = 'aeiouy'
# Grammar string of the header -> (shape, the equivalent the historical filters read).
NAMED = {
    'i^di, i^tum, 3': ('vowel_anchor', 'e^re'),
    'eptus, 3': ('vowel_anchor', 'e^re'),
    'i_tum, 3': ('vowel_anchor', 'e^re'),
    'ole_vi, e_tum, 3': ('vowel_anchor', 'e^re'),
    'a^vi, a_tum, 1': ('first_conjugation', 'a_vi, a_tum, 1'),
    'a_vi, a_tum, a_re, 1': ('first_conjugation', 'a_vi, a_tum, 1'),
    'e^re, je_ci, jectum, 3': ('icio_compound', 'je_ci, jectum, 3'),
    'i_vi, and ii, i_tum, 4': ('and_alternative', 'i_vi, or i^i, i_tum, 4'),
}
RECORD = re.compile(rb'(:vs:|:de:|:vb:|:wd:)')


def written_parts(grammar):
    """Perfect and supine suffixes of a grammar string, read as ``do_vstems()`` reads them."""
    tokens = [t for t in re.split(r'[,\s]+', grammar) if t]
    head = tokens[0]
    if head.endswith('i'):
        supine = tokens[1][:-2] if len(tokens) > 1 and not tokens[1].isdigit() else ''
        return head[:-1], supine
    if head[-2:-1] == 'u':
        return '', head[:-2]
    return '', ''


def anchored(stem, part):
    """Attach a vowel-initial part to a stem: from the vowel's last occurrence in the root, else the root's first vowel, else appended."""
    start = stem.rfind('-') + 1; root = stem[start:]
    positions = [i for i, letter in enumerate(root) if letter == part[0]]
    if positions:
        cut = positions[-1]
    else:
        cut = next((i for i, letter in enumerate(root) if letter in VOWELS), len(root))
    return stem[:start + cut] + part


def filter_output(row, filters, target, name):
    """Everything the unchanged historical filters write for one header."""
    data = recovery.render(row).encode('utf-8')
    for stage in FILTERS:
        data = probe.run_private([str(filters / stage)], target, name + '-' + stage, data)
    return data


def block(data):
    """Lemma and record lines of one filter output, or (None, []) when the lexer emitted no block."""
    lines = data.splitlines(keepends=True)
    lemmas = [i for i, line in enumerate(lines) if line.startswith(b':le:')]
    records = [i for i, line in enumerate(lines) if RECORD.match(line)]
    if not lemmas and not records:
        return None, [], lines
    if len(lemmas) != 1 or not records or records != list(range(lemmas[0] + 1, lemmas[0] + 1 + len(records))):
        raise ValueError('isolated replay did not yield exactly one contiguous lemma block')
    return lines[lemmas[0]][4:].strip(), records, lines


def vowel_anchor(lines, records, grammar):
    """Add the perfect and supine stems of a vowel-initial grammar to the present the filters emitted."""
    if len(records) != 1:
        return None
    match = re.fullmatch(rb':vs:([^\s]+)\tconj3(?:_io)?\n', lines[records[0]])
    if not match:
        return None
    stem = match[1].decode('ascii'); perfect, supine = written_parts(grammar)
    added = []
    if perfect:
        added.append((':vs:%s perfstem\n' % anchored(stem, perfect)).encode('ascii'))
    if supine:
        added.append((':vs:%s pp4\n' % anchored(stem, supine)).encode('ascii'))
    if not added:
        return None
    return lines[:records[0] + 1] + added + lines[records[0] + 1:], len(added)


def icio_compound(lines, records, row):
    """Give an -icio block the parts of the -jicio repair, and its -jic- spelling when the header writes it."""
    head = re.sub(r'#[1-9]$', '', row['headword'])
    match = re.fullmatch(r'([A-Za-z_^]+(?:-[A-Za-z_^]+)*-?)i[_^]?ci[_^]?o', head)
    if not match or len(records) != 3:
        return None
    prefix = match[1]; present = re.sub(r'i[_^]?o$', '', head)
    expected = [(':vs:%s\tconj3_io\n' % present).encode(), (':vs:%sje_c perfstem\n' % present).encode(),
                (':vs:%sject pp4\n' % present).encode()]
    if [lines[i] for i in records] != expected:
        return None
    output = list(lines)
    output[records[1]] = (':vs:%sje_c perfstem\n' % prefix).encode()
    output[records[2]] = (':vs:%sject pp4\n' % prefix).encode()
    alternates = [f['projection'] for f in row['fields'][1:] if f['name'] == 'orth']
    spelled = [a[:-1] for a in alternates if a.endswith('-') and a[:-1].translate(NOTATION) == prefix.translate(NOTATION) + 'jic']
    added = 0
    if len(alternates) == 1 and len(spelled) == 1:
        output.insert(records[0] + 1, (':vs:%s\tconj3_io orth\n' % spelled[0]).encode()); added = 1
    return output, added


def rewritten_header(row, readable):
    """The header with its first grammar field rewritten and its other grammar fields dropped."""
    fields = []; done = False
    for field in row['fields']:
        if field['name'] != 'itype':
            fields.append(field)
        elif not done:
            fields.append(dict(field, projection=readable)); done = True
    return dict(row, fields=fields)


# Shape -> what completes or checks the replayed block; a shape without a handler keeps the block as replayed.
HANDLERS = {'vowel_anchor': lambda lines, records, row, grammars: vowel_anchor(lines, records, grammars[0]),
            'icio_compound': lambda lines, records, row, grammars: icio_compound(lines, records, row)}


def transform(candidate, rows, filters, target, named=None, handlers=None):
    """Create the blocks of the named grammars: a string for a single grammar field, a tuple for several."""
    named = NAMED if named is None else named
    handlers = HANDLERS if handlers is None else handlers
    counts = Counter(); replacements = []
    lemmas = Counter(line[4:].strip() for line in candidate.splitlines() if line.startswith(b':le:'))
    for index, row in enumerate(rows):
        if row.get('projection_error') is not None:
            continue
        grammars = [f['projection'] for f in row['fields'] if f['name'] == 'itype']
        entry = named.get(grammars[0] if len(grammars) == 1 else tuple(grammars)) if grammars else None
        if entry is None:
            continue
        shape, readable, *ending = entry
        counts['named_shape_headers'] += 1
        if ending and not re.search(ending[0], row['headword']):
            counts['withheld_headword_ending'] += 1; continue
        lemma = row['headword'].translate(NOTATION).encode('ascii')
        if lemmas[lemma]:
            counts['withheld_candidate_block_exists'] += 1; continue
        echo = filter_output(row, filters, target, 'header%d-unchanged' % index)
        if block(echo)[0] is not None:
            counts['withheld_lexer_reads_the_header'] += 1; continue
        held = candidate.count(echo)
        if held != 1:
            counts['withheld_header_echo_not_unique' if held else 'withheld_header_not_in_candidate'] += 1; continue
        replayed_lemma, records, lines = block(filter_output(rewritten_header(row, readable), filters, target,
                                                             'header%d-rewritten' % index))
        if replayed_lemma != lemma:
            counts['withheld_replay_yields_no_block_for_the_lemma'] += 1; continue
        result = handlers[shape](lines, records, row, grammars) if shape in handlers else (lines, 0)
        if result is None:
            counts['withheld_unexpected_replayed_block'] += 1; continue
        lines, extra = result
        replacements.append((echo, b''.join(lines)))
        counts['created_lemma_blocks'] += 1; counts['created_' + shape] += 1
        counts['added_records'] += len(records) + extra
    if len({echo for echo, _ in replacements}) != len(replacements):
        raise ValueError('two headers share one echo')
    data = candidate
    for echo, replacement in replacements:
        data = data.replace(echo, replacement)
    return data, dict(sorted(counts.items()))


SCOPE = 'extension, not repair: blocks created for headers of eight named grammar strings the historical lexer refuses; single-header replay of the unchanged filters on the equivalent they read; vowel anchor on four named strings; alternates of the created blocks not expanded'


def prepare(candidate, headers, lexica, filters, output, expected=None, named=None, handlers=None, scope=SCOPE):
    named = NAMED if named is None else named
    target = first.private_target(candidate, headers, lexica, output)
    rows, source, revision = first.source_rows(headers, lexica)
    if any(not (filters / stage).is_file() for stage in FILTERS):
        raise ValueError('historical filter binaries missing')
    target.mkdir(mode=0o700)
    (target / 'replay').mkdir(mode=0o700)
    data, counts = transform(candidate.read_bytes(), rows, filters, target / 'replay', named, handlers)
    if expected is not None and counts.get('created_lemma_blocks', 0) != expected:
        raise ValueError('unexpected created block count')
    report = {'schema': 1, 'scope': scope,
              'source_revision': revision, 'counts': counts, 'filters': FILTERS, 'named_shapes': len(named),
              'input_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (candidate, headers, source)},
              'filter_sha256': {stage: hashlib.sha256((filters / stage).read_bytes()).hexdigest() for stage in FILTERS},
              'output_sha256': hashlib.sha256(data).hexdigest()}
    first.write_private(target / 'after.stems', data)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('candidate', 'headers', 'lexica', 'filters', 'private-output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--expected', type=int)
    args = parser.parse_args()
    print(json.dumps(prepare(args.candidate, args.headers, args.lexica, args.filters, args.private_output, args.expected), sort_keys=True))


if __name__ == '__main__':
    main()
