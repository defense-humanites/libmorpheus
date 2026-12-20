#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Synthetic checks for the comparison of scansions; no text of the two projects appears."""
from collections import Counter
import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/compare-scansion.py'
spec = importlib.util.spec_from_file_location('c', SCRIPT); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)

HEAD = 'work,book_n,line_n,word_n,word,lemma,sedes,metrical_shape,scanned,num_scansions,line_text\n'
CSV = HEAD + '''W,1,1,1,ζᾶ,x,1,\u2013\u2013\u2013\u2013\u2013\u2013,manual,1,"Ζᾶ, θ’ ἅς\u2014ζα."
W,1,1,2,ζα,x,7,\u2013\u2013\u2013\u2013\u2013\u2013,manual,1,"Ζᾶ, θ’ ἅς\u2014ζα."
W,1,2,1,ζα,x,,,auto,2,ζα
W,1,3,1,ζα,x,1,\u2013\u23d1,auto,1,ζα
'''


class Compare(unittest.TestCase):
    def test_sedes_reader(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'w.csv'
            file.write_text(CSV, encoding='utf-8')
            dropped = Counter()
            self.assertEqual(list(c.sedes_verses([file], dropped)),
                             [(['*za=', "q'", 'a(/s', 'za'], '-' * 12, 'manual')])
            self.assertEqual(dropped, {'without one scansion': 1, 'no hexameter': 1})

    def test_letters(self):
        self.assertEqual(c.letters_of(['*za=', "q'", 'a(/s']), c.letters_of(["za/q'", '*(as']))

    def test_opinions(self):
        for library, sedes, hypotactic, who in (('-ux', '-uy', '-uz', 'all_agree'), ('--x', '-ux', '-ux', 'library_alone'),
                                                ('-ux', '-ux', '--x', 'hypotactic_alone'), ('-ux', '--x', '-ux', 'sedes_alone'),
                                                ('', '--x', '-ux', 'all_differ')):
            self.assertEqual(c.opinion(library, sedes, hypotactic), who)

    def test_feet(self):
        self.assertRegex(''.join(c.FEET[foot] for foot in 'DSDSDT'), c.measure.POSSIBLE['hexameter'])
        self.assertRegex(''.join(c.FEET[foot] for foot in 'DS-DD-'), c.measure.POSSIBLE['pentameter'])

    def test_capital_u(self):
        self.assertEqual(c.Macronizer.prepared('Vt uia Vlixi'), 'Ut uia Ulixi.')


if __name__ == '__main__':
    unittest.main()
