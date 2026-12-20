#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The rules of derivation that the preparer expands are those of analysis.

Generation expands the tables of stemlib/Greek/derivs/ascii, and analysis
searches an index compiled from later ones, derivs/indices/derivind of the
Alpheios data. src/gener/derivation.c (rule_of_analysis) knows how the two
differ; this test fails when the list is no longer complete.

Usage: gener-derivation-rules.py SOURCE_DIR
"""
from pathlib import Path
import re
import sys

source = Path(sys.argv[1])
greek = source / 'stemlib/Greek'
index = source / 'vendor/alpheios-morpheus/dist/stemlib/Greek/derivs/indices/derivind'
# The verb classes: the preparer expands the principal parts of a verb.
VERBS = re.compile(r'(.*_pr|.*_fut|w_stem|aor.*|perf.*|fut_perf|ath_primary)$')


def unmarked(suffix):
    return re.sub('[_^]', '', suffix)


def lines(path):
    return [line.split() for line in path.read_text(encoding='latin-1').splitlines() if line.split() and line[0] != '#']


regular = {fields[0] for fields in lines(greek / 'rule_files/derivtypes.table') if 'reg_deriv' in fields}
assert len(regular) > 10, regular
tables = set()
for path in (greek / 'derivs/ascii').glob('*.asc'):
    for suffix, stem_class, *fields in lines(path):
        if fields:
            derivation, *keys = fields
            tables.add((derivation, unmarked(suffix), stem_class, *sorted(keys)))
analysis = set()
for key, *entries in lines(index):
    for entry in entries:
        suffix, stem_class, *fields = entry.split(':')
        if fields:
            derivation, *keys = fields
            analysis.add((derivation, unmarked(suffix or key), stem_class, *sorted(keys)))
tables, analysis = ({rule for rule in rules if rule[0] in regular and VERBS.match(rule[2])} for rules in (tables, analysis))

assert tables - analysis == {
    ('azw', '*', 'aw_fut'),
    ('ellw', 'ell', 'aor2'),
    ('izw', '|c', 'aor1', 'doric'),
    ('izw', '|c', 'reg_fut', 'doric'),
    ('ptw', 'b', 'aor2_pass'),
    ('ss', 'g', 'aor_pass'),
}, sorted(tables - analysis)
# The Doric -ic- of verbs in -i/zw has a rule without dialect too.
assert analysis - tables == {
    ('izw', 'ic', 'aor1', 'doric'),
    ('izw', 'ic', 'reg_fut', 'doric'),
    ('ss', 'g', 'aor2_pass'),
}, sorted(analysis - tables)
print(f'{len(tables & analysis)} rules are the same')
