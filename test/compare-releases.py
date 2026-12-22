#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Checks of the comparison of releases: its words, its downloads and its table, without the network."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('m', ROOT / 'bench/compare-releases.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

TEXT = '''<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><div type="edition">
<div type="textpart" subtype="Book" n="1"><head>Αʹ</head><l>μῆνιν ἄειδε</l><l>θεὰ, μῆνιν<note>καί</note> p. 5</l></div>
<div type="textpart" subtype="Book" n="2"><p>ἄλγε’ ἔ<lb/>θηκε</p></div></div></body></text></TEI>'''.encode()


class Comparison(unittest.TestCase):
    def test_words_of_a_book_without_the_notes_of_the_editor(self):
        self.assertEqual(m.words_of(TEXT, '1'), ['mh=nin', 'a)/eide', 'qea\\', 'mh=nin'])
        self.assertEqual(m.words_of(TEXT, '1', distinct=True), ['mh=nin', 'a)/eide', 'qea\\'])
        self.assertEqual(m.words_of(TEXT)[-3:], ["a)/lge'", 'e)/', 'qhke'])

    def test_a_file_with_another_digest_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, 'text.xml')
            path.write_bytes(TEXT)
            self.assertEqual(m.cached(path, 'unused:', hashlib.sha256(TEXT).hexdigest()), TEXT)
            with self.assertRaises(SystemExit):
                m.cached(path, 'unused:', '0' * 64)

    def test_a_prefix_is_taken_as_it_is(self):
        self.assertEqual(m.installed(f'0.1.0={ROOT}', Path('/nowhere')), ('0.1.0', ROOT))

    def test_a_row_is_the_median_of_its_rounds(self):
        row = m.summary([{'seconds': s, 'analyses': 7, 'unanalyzed': 0} for s in (4, 1, 2)], 100)
        self.assertEqual((row['seconds'], row['minSeconds'], row['maxSeconds'], row['wordsPerSecond'], row['analyses']),
                         (2, 1, 4, 50, 7))

    def test_the_documentation_gives_the_retained_report(self):
        report = json.loads((ROOT / 'bench/comparisons/comparison-0.1.0-0.10.0-linux-x86_64.json').read_text())
        rows = m.table(report).splitlines()[2:]
        self.assertEqual(len(rows), 9)
        documentation = (ROOT / 'docs/benchmarks.md').read_text(encoding='utf-8')
        for row in rows:
            self.assertIn(row, documentation)


if __name__ == '__main__':
    unittest.main()
