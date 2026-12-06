#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Create the blocks of nine named grammars whose class the header imposes but does not write as the lexer reads it.

This is a second extension, not a repair, and it follows the first one
(``extend-latin-vowel-initial-parts.py``) in method and in place: applied
after the combined chain, on grammars named here in advance, one block per
header, each proven from that header alone. The historical filters decide
the conjugation from a digit at the end of the grammar string, or from one
of a few literal strings; a header that writes neither yields no block. The
nine grammars below leave the class in no doubt all the same:

- an infinitive is written (``a_ri, a_tus``, which is the ``conj1`` literal
  less its digit; ``are`` without its macron; ``la_bi`` under a headword in
  ``-labor``);
- the perfect of a first-conjugation deponent is written (``a_tus sum``,
  the ``conj1`` literal less its digit, under a headword in ``-or``);
- a participle is written whose class the headword's ending fixes
  (``se^cu_tus`` under ``-sequor`` and ``e_lo^cu_tus`` under ``-loquor``,
  for the ``cu_tus, 3`` the ``conj1`` filter itself completes; ``i^tus``
  under ``-eor``, for the ``i^tus, 2`` of the lexer's table);
- the regular parts and their digit stand in separate fields with an
  infinitive between them (``a_vi, a_tum`` / ``ari`` / ``1``), or after an
  editorial note (``others except Halm`` / ``spexi, spectum, 3``).

The proof is the first extension's, unchanged: the header joins its TEI
article and carries exactly the named grammar fields; the unchanged filters,
fed the unchanged header, emit no record, and their echo of it occurs exactly
once in the candidate, which has no block for the lemma; the block is what
the unchanged filters emit for the same header with its grammar rewritten to
the equivalent they read. Each grammar also names the records that
equivalent must yield, and a written participle must close the supine stem
the filters emit from where the present stem meets it; anything else is
withheld and counted.

Out of scope, by decision: a perfect alone (``a_vi``), where source and
witness disagree on the class; an irregular compound's bare infinitive
(``ecferre``); parts split between a perfect and a supine field (``i^lu^i``
then ``ultum, 4``). Headers the candidate source does not hold as verbal
headers have no echo to replace and are withheld. Lexical values stay
private.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import re

spec = importlib.util.spec_from_file_location('vowel_initial', Path(__file__).with_name('extend-latin-vowel-initial-parts.py'))
vowel_initial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vowel_initial)
NOTATION = vowel_initial.NOTATION
# Shape -> the records the readable equivalent must yield, in order.
RECORDS = {
    'first_deponent': (rb':de:\S+\tare_vb dep\n',),
    'first_active': (rb':de:\S+\tare_vb\n',),
    'third_present': (rb':vs:\S+\tconj3\n',),
    'third_supine': (rb':vs:(\S+)\tconj3\n', rb':vs:(\S+) pp4\n'),
    'second_supine': (rb':vs:(\S+)\tconj2\n', rb':vs:(\S+) pp4\n'),
    'third_io_parts': (rb':vs:\S+\tconj3_io\n', rb':vs:\S+ perfstem\n', rb':vs:\S+ pp4\n'),
}
# Grammar fields of the header -> (shape, the equivalent the historical filters read[, the headword ending required]).
NAMED = {
    'a_ri, a_tus': ('first_deponent', 'a_ri', r'or$'),
    'a_tus sum': ('first_deponent', 'a_ri', r'or$'),
    'are': ('first_active', 'a_re', r'o$'),
    'la_bi': ('third_present', 'e^re', r'la_bor$'),
    'se^cu_tus': ('third_supine', 'cu_tus, 3', r'se\^quor$'),
    'e_lo^cu_tus': ('third_supine', 'cu_tus, 3', r'lo\^quor$'),
    'i^tus': ('second_supine', 'i^tus, 2', r'e\^or$'),
    ('a_vi, a_tum', 'ari', '1'): ('first_active', 'a_vi, a_tum, 1', r'o(?:#[1-9])?$'),
    ('others except Halm', 'spexi, spectum, 3'): ('third_io_parts', 'spexi, spectum, 3', r'spi\^ci\^o$'),
}
SCOPE = 'extension, not repair: blocks created for headers of nine named grammars whose class the header imposes without the digit or literal the historical lexer reads; single-header replay of the unchanged filters on the equivalent they read; expected records named per grammar; a perfect alone, an irregular bare infinitive and split perfect and supine fields excluded; alternates of the created blocks not expanded'


def closes_the_supine(present, supine, participle):
    """The written participle, less its ending, closes the supine stem from where the present stem meets it.

    Notation aside, the supine stem is a beginning of the present stem
    followed by the participle, and what the participle replaces in the
    present stem is nothing or begins with the participle's own letter."""
    present, supine, participle = (text.translate(NOTATION) for text in (present, supine, participle))
    if not participle.endswith('us') or not supine.endswith(participle[:-2]):
        return False
    kept = supine[:len(supine) - len(participle) + 2]
    return present.startswith(kept) and present[len(kept):][:1] in ('', participle[0])


def expected_records(shape):
    """A handler keeping the replayed block only when its records are those the shape names."""
    patterns = RECORDS[shape]

    def check(lines, records, row, grammars):
        if len(records) != len(patterns):
            return None
        matches = [re.fullmatch(pattern, lines[index]) for pattern, index in zip(patterns, records)]
        if not all(matches):
            return None
        if shape.endswith('_supine') and not closes_the_supine(matches[0][1].decode('ascii'), matches[1][1].decode('ascii'),
                                                               grammars[0]):
            return None
        return lines, 0
    return check


HANDLERS = {shape: expected_records(shape) for shape in RECORDS}


def transform(candidate, rows, filters, target):
    return vowel_initial.transform(candidate, rows, filters, target, NAMED, HANDLERS)


def prepare(candidate, headers, lexica, filters, output, expected=None):
    return vowel_initial.prepare(candidate, headers, lexica, filters, output, expected, NAMED, HANDLERS, SCOPE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('candidate', 'headers', 'lexica', 'filters', 'private-output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--expected', type=int)
    args = parser.parse_args()
    print(json.dumps(prepare(args.candidate, args.headers, args.lexica, args.filters, args.private_output, args.expected), sort_keys=True))


if __name__ == '__main__':
    main()
