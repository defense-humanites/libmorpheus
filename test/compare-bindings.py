#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Checks of the comparison of the bindings: its rows, its refusal and its tables, without a measure."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('m', ROOT / 'bench/compare-bindings.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


def row(engine, speed, results=30, lemma=None, contexts=1):
    return {'engine': engine, 'lemma': lemma, 'contexts': contexts, 'operations': 20, 'results': results,
            'operationsPerSecond': speed}


class Comparison(unittest.TestCase):
    def test_engines(self):
        for engine, name in (('node', 'node'), ('generation-small-warm', 'node'), ('python', 'python'),
                             ('python-generation-maximal-warm', 'python'), ('wasm-memfs', 'wasm-memfs'),
                             ('wasm-nodefs-generation-small-warm', 'wasm-nodefs'),
                             ('cruncher-persistent', 'cruncher-persistent')):
            self.assertEqual(m.engine_of({'engine': engine}), name)

    def test_a_row_is_the_median_of_its_rounds(self):
        result, = m.medians('w', [{'measurements': [row('node', speed)]} for speed in (10, 40, 20)])
        self.assertEqual((result['operationsPerSecond'], result['minOperationsPerSecond'],
                          result['maxOperationsPerSecond']), (20, 10, 40))

    def test_engines_that_do_not_do_the_same_work_are_refused(self):
        rows = [row('node', 1), row('python', 1), row('cruncher-persistent', 1, results=None)]
        m.require_same_work(m.medians('w', [{'measurements': rows}]))
        with self.assertRaises(SystemExit):
            m.require_same_work(m.medians('w', [{'measurements': [*rows, row('wasm-memfs', 1, results=31)]}]))

    def test_the_documentation_gives_the_retained_reports(self):
        documentation = (ROOT / 'docs/benchmarks.md').read_text(encoding='utf-8')
        page = (ROOT / 'web/docs/content/guide/performance.md').read_text(encoding='utf-8')
        reports = {name: json.loads((ROOT / f'bench/comparisons/bindings-0.10.0-{name}.json').read_text())
                   for name in ('macos-arm64', 'linux-x86_64')}
        for report in reports.values():
            m.require_same_work(report['measurements'])
            self.assertIn(m.tables(report), documentation)
            self.assertIn(rows(report, 'Thucydides'), page)
        self.assertIn(rows(reports['macos-arm64'], 'Generation of `i(/hmi`'), page)


def rows(report, title):
    """The rows of one table, without those of cruncher, which the page does not have."""
    table, = (table for table in m.tables(report).split('\n\n') if table.startswith(f'| {title}'))
    return '\n'.join(line for line in table.splitlines()[2:] if 'cruncher' not in line)


if __name__ == '__main__':
    unittest.main()
